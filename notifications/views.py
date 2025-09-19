from rest_framework import viewsets, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count, Q
from alerts.models import Alert, UserAlertStatus
from .models import NotificationDelivery
from .serializers import NotificationDeliverySerializer, AnalyticsSerializer


class NotificationDeliveryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing notification delivery logs (admin only)"""
    queryset = NotificationDelivery.objects.all()
    serializer_class = NotificationDeliverySerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        """Filter by query parameters"""
        queryset = NotificationDelivery.objects.select_related(
            'user_alert_status__user',
            'user_alert_status__alert'
        ).order_by('-timestamp')
        
        # Filter by success status
        success = self.request.query_params.get('success')
        if success is not None:
            success_bool = success.lower() == 'true'
            queryset = queryset.filter(success=success_bool)
        
        # Filter by channel
        channel = self.request.query_params.get('channel')
        if channel:
            queryset = queryset.filter(channel=channel)
        
        # Filter by user
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_alert_status__user_id=user_id)
        
        return queryset


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def analytics_view(request):
    """
    Analytics API endpoint returning system-wide metrics
    """
    try:
        # Total alerts
        total_alerts = Alert.objects.count()
        
        # Alerts by severity
        alerts_by_severity = dict(
            Alert.objects.values('severity').annotate(
                count=Count('id')
            ).values_list('severity', 'count')
        )
        
        # Ensure all severity levels are represented
        for severity in ['INFO', 'WARNING', 'CRITICAL']:
            if severity not in alerts_by_severity:
                alerts_by_severity[severity] = 0
        
        # Read vs unread counts
        read_vs_unread = {
            'read': UserAlertStatus.objects.filter(status='READ').count(),
            'unread': UserAlertStatus.objects.filter(status='UNREAD').count(),
        }
        
        # Snooze counts per alert
        snooze_counts = UserAlertStatus.objects.filter(
            status='SNOOZED'
        ).values(
            'alert_id', 'alert__title'
        ).annotate(
            snooze_count=Count('id')
        ).order_by('-snooze_count')
        
        snooze_counts_per_alert = [
            {
                'alert_id': item['alert_id'],
                'alert_title': item['alert__title'],
                'snooze_count': item['snooze_count']
            }
            for item in snooze_counts
        ]
        
        analytics_data = {
            'total_alerts': total_alerts,
            'alerts_by_severity': alerts_by_severity,
            'read_vs_unread': read_vs_unread,
            'snooze_counts_per_alert': snooze_counts_per_alert
        }
        
        serializer = AnalyticsSerializer(analytics_data)
        return Response(serializer.data)
        
    except Exception as e:
        return Response({
            'error': 'Failed to generate analytics',
            'detail': str(e)
        }, status=500)