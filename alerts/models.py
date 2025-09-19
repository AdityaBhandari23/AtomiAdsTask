from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class Alert(models.Model):
    SEVERITY_CHOICES = [
        ('INFO', 'Info'),
        ('WARNING', 'Warning'),
        ('CRITICAL', 'Critical'),
    ]
    
    title = models.CharField(max_length=200)
    message = models.TextField()
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    start_time = models.DateTimeField()
    expiry_time = models.DateTimeField(null=True, blank=True)
    reminders_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} ({self.severity})"
    
    @property
    def is_active(self):
        """Check if alert is currently active"""
        now = timezone.now()
        if self.expiry_time:
            return self.start_time <= now <= self.expiry_time
        return self.start_time <= now
    
    class Meta:
        ordering = ['-created_at']


class AlertTarget(models.Model):
    TARGET_TYPE_CHOICES = [
        ('ORG', 'Organization'),
        ('TEAM', 'Team'),
        ('USER', 'User'),
    ]
    
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='targets')
    target_type = models.CharField(max_length=10, choices=TARGET_TYPE_CHOICES)
    target_id = models.PositiveIntegerField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.alert.title} -> {self.target_type}:{self.target_id or 'ALL'}"
    
    class Meta:
        unique_together = ('alert', 'target_type', 'target_id')


class UserAlertStatus(models.Model):
    STATUS_CHOICES = [
        ('UNREAD', 'Unread'),
        ('READ', 'Read'),
        ('SNOOZED', 'Snoozed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alert_statuses')
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='user_statuses')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='UNREAD')
    snoozed_until = models.DateTimeField(null=True, blank=True)
    last_notified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.alert.title} ({self.status})"
    
    def mark_as_read(self):
        """State Pattern method: Mark alert as read"""
        self.status = 'READ'
        self.snoozed_until = None
        self.save(update_fields=['status', 'snoozed_until', 'updated_at'])
    
    def snooze(self, until_datetime=None):
        """State Pattern method: Snooze alert until specified time"""
        if until_datetime is None:
            # Snooze until end of current day
            from django.utils import timezone
            now = timezone.now()
            until_datetime = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        self.status = 'SNOOZED'
        self.snoozed_until = until_datetime
        self.save(update_fields=['status', 'snoozed_until', 'updated_at'])
    
    def reset_snooze(self):
        """Reset snoozed alert back to unread"""
        if self.status == 'SNOOZED':
            self.status = 'UNREAD'
            self.snoozed_until = None
            self.save(update_fields=['status', 'snoozed_until', 'updated_at'])
    
    class Meta:
        unique_together = ('user', 'alert')
        ordering = ['-created_at']