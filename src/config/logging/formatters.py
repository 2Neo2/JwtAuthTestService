import logging
import json_log_formatter

from django.utils import timezone


class JSONFormatter(json_log_formatter.JSONFormatter):
    def to_json(self, record: dict) -> str:
        return self.json_lib.dumps(record, ensure_ascii=False, default=str)

    def json_record(self, message: str, extra: dict, record: logging.LogRecord) -> dict:
        json: dict = {
            'time': timezone.now().strftime('%d.%m.%Y %H:%M:%S:%f'),
            'level': record.levelname,
            'logger': record.name
        }
        json.update(extra)

        if message != '':
            json.update({'message': message})

        return json
