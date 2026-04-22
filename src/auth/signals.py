from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from ipware import get_client_ip
from user_agents import parse
from .models import UserSession
from django.db import IntegrityError


@receiver(user_logged_in, weak=False)
def create_user_session(sender, request, user, **kwargs):
    if not request.session.session_key:
        request.session.create()

    ip, _ = get_client_ip(request)
    request_user_agent = request.META.get("HTTP_USER_AGENT", "")
    user_agent = parse(request_user_agent)

    device = f"{user_agent.os.family} {user_agent.os.version_string} / {user_agent.browser.family}"

    try:
        UserSession.objects.get_or_create(
            user=user,
            session_key=request.session.session_key,
            defaults={
                "ip_address": ip or "",
                "user_agent": user_agent,
                "device": device
            }
        )
    except IntegrityError:
        pass


@receiver(user_logged_out, weak=False)
def delete_user_session(sender, request, user, **kwargs):
    if request.session.session_key:
        UserSession.objects.filter(
            session_key=request.session.session_key
        ).delete()
