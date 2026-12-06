def unread_notifications(request):
    if request.user.is_authenticated:
        qs = request.user.notifications.filter(is_read=False)
        return {
            'unread_notifications_count': qs.count(),
            'unread_notifications_list': qs[:5],
        }
    return {'unread_notifications_count': 0, 'unread_notifications_list': []}
