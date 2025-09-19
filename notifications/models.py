from django.db import models
from alerts.models import UserAlertStatus


class NotificationDelivery(models.Model):
    CHANNEL_CHOICES = [
        ('IN_APP', 'In-App'),
        ('EMAIL', 'Email'),
        ('SMS', 'SMS'),
        ('PUSH', 'Push Notification'),
    ]
    
    user_alert_status = models.ForeignKey(
        UserAlertStatus,
        on_delete=models.CASCADE,
        related_name='deliveries'
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES, default='IN_APP')
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True, null=True)
    
    def __str__(self):
        status = "✓" if self.success else "✗"
        return f"{status} {self.user_alert_status.user.username} - {self.user_alert_status.alert.title} ({self.channel})"
    
    class Meta:
        ordering = ['-timestamp']