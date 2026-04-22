from typing import Callable, Optional

import time
import json
import logging
import traceback

from ipware import get_client_ip

from django.urls import resolve
from django.urls.exceptions import Resolver404

from django.http import HttpRequest, HttpResponse

from django.conf import settings


logger: logging.Logger = logging.getLogger('requests')


class LogEntry:
    safe_keys: list = [
        'Cookie',
        'X-Csrftoken',
        'csrfmiddlewaretoken',
        'password',
        'confirm_password',
        'new_password',
        'confirm_new_password'
    ]
    excluded_views_views: list = ['js_catalog', 'prometheus-django-metrics', 'tz_detect__set']

    def __init__(self) -> None:
        self.data: dict = {
            'app': None,
            'method': None,
            'status': None,
            'duration': None,
            'path': None,
            'user': None,
            'ip': None,
            'headers': None,
            'get': None,
            'post': None,
            'json': None,
            'error': None
        }

    def safe_data(self, data: dict, extract_value: bool = False) -> dict:
        for key in data.keys():
            if extract_value:
                data[key] = ''.join(data[key])

            if key in self.safe_keys:
                data[key] = '******'

            if (hasattr(settings, 'API_KEY_CUSTOM_HEADER') and
                    key.upper() == settings.API_KEY_CUSTOM_HEADER.replace('_', '-').replace('HTTP-', '')):

                api_key: str = data[key]
                api_key_parts: list = api_key.split('.')

                api_key_parts[-1] = '******'
                api_key = '.'.join(api_key_parts)

                data[key] = api_key

        return data

    def process_request(self, request: HttpRequest) -> None:
        try:
            self.data['app'] = resolve(request.path).namespace

        except Resolver404:
            pass

        try:
            json_data: dict = json.loads(request.body.decode('utf-8')) if request.body else {}

            if not isinstance(json_data, dict):
                json_data = {}

            self.data['json'] = self.safe_data(json_data)

        except json.decoder.JSONDecodeError:
            self.data['json'] = {}

        self.data['method'] = request.method
        self.data['path'] = request.path
        self.data['ip'] = get_client_ip(request)[0]
        self.data['headers'] = self.safe_data(dict(request.headers))
        self.data['get'] = self.safe_data(dict(request.GET), extract_value=True)
        self.data['post'] = self.safe_data(dict(request.POST), extract_value=True)

    def process_response(self, response: HttpResponse) -> None:
        self.data['status'] = response.status_code
        self.data['duration'] = getattr(response, 'duration', None)
        self.data['user'] = getattr(response, 'user', None)
        self.data['error'] = getattr(response, 'traceback', None)

    def record(self, logger: logging.Logger) -> None:
        try:
            view: str = resolve(self.data['path']).view_name

        except Resolver404:
            view: Optional[str] = None

        if view not in self.excluded_views_views:
            match str(self.data['status'])[0]:
                case '2':
                    logger.info('', extra=self.data)

                case '3':
                    logger.info('', extra=self.data)

                case '4':
                    logger.warning('', extra=self.data)

                case '5':
                    logger.error('', extra=self.data)


class LoggingMiddleWare:
    def __init__(self, get_response: Callable) -> None:
        self.get_response: Callable = get_response
        self.traceback: Optional[str] = None

    def __call__(self, request: HttpRequest) -> HttpResponse:
        log_entry: LogEntry = LogEntry()
        log_entry.process_request(request)

        start_time: float = time.time()
        response: HttpResponse = self.get_response(request)

        setattr(response, 'duration', round(time.time() - start_time, 3))
        setattr(response, 'user', str(request.user))

        if self.traceback is not None:
            response.traceback = self.traceback
            self.traceback = None

        log_entry.process_response(response)
        log_entry.record(logger)

        return response

    def process_exception(self, *args) -> None:
        self.traceback = traceback.format_exc()