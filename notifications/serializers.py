from rest_framework import serializers
from .models import NotificationDelivery


class NotificationDeliverySerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user_alert_status.user.username', read_only=True)
    alert_title = serializers.CharField(source='user_alert_status.alert.title', read_only=True)
    alert_severity = serializers.CharField(source='user_alert_status.alert.severity', read_only=True)
    
    class Meta:
        model = NotificationDelivery
        fields = [
            'id', 'timestamp', 'channel', 'success', 'error_message',
            'user_username', 'alert_title', 'alert_severity'
        ]
        read_only_fields = ['timestamp']


class AnalyticsSerializer(serializers.Serializer):
    """Serializer for analytics endpoint response"""
    total_alerts = serializers.IntegerField()
    alerts_by_severity = serializers.DictField()
    read_vs_unread = serializers.DictField()
    snooze_counts_per_alert = serializers.ListField(
        child=serializers.DictField()
    )
