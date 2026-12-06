from .models import Notification


def notify(user, message, link=''):
    """Create an in-app notification for a user."""
    if user is None:
        return None
    return Notification.objects.create(user=user, message=message, link=link)
