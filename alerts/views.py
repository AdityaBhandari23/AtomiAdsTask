from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth import get_user_model
from .models import Alert, UserAlertStatus
from .serializers import (
    AlertSerializer, UserAlertStatusSerializer, 
    UserAlertListSerializer, AlertActionSerializer
)

User = get_user_model()


class AlertViewSet(viewsets.ModelViewSet):
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer
    
    def get_permissions(self):
        """Admin permissions for all alert management"""
        return [permissions.IsAdminUser()]
    
    def get_queryset(self):
        """Filter alerts based on query parameters"""
        queryset = Alert.objects.all()
        
        # Filter by severity
        severity = self.request.query_params.get('severity')
        if severity:
            queryset = queryset.filter(severity=severity)
        
        # Filter by status (active/expired)
        status_filter = self.request.query_params.get('status')
        if status_filter == 'active':
            now = timezone.now()
            queryset = queryset.filter(
                Q(start_time__lte=now) & 
                (Q(expiry_time__isnull=True) | Q(expiry_time__gte=now))
            )
        elif status_filter == 'expired':
            now = timezone.now()
            queryset = queryset.filter(
                expiry_time__isnull=False,
                expiry_time__lt=now
            )
        
        return queryset.order_by('-created_at')


class UserAlertViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for end users to view their alerts"""
    serializer_class = UserAlertListSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Get active alerts for the current user"""
        user = self.request.user
        now = timezone.now()
        
        # Get user's alert statuses for active alerts
        return UserAlertStatus.objects.filter(
            user=user,
            alert__start_time__lte=now
        ).filter(
            Q(alert__expiry_time__isnull=True) | Q(alert__expiry_time__gte=now)
        ).select_related('alert').order_by('-created_at')
    
    @action(detail=True, methods=['post'])
    def read(self, request, pk=None):
        """Mark a specific alert as read for the user"""
        try:
            user_alert_status = self.get_object()
            user_alert_status.mark_as_read()
            
            serializer = UserAlertStatusSerializer(user_alert_status)
            return Response({
                'success': True,
                'message': 'Alert marked as read',
                'data': serializer.data
            })
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def snooze(self, request, pk=None):
        """Snooze an alert for the current day"""
        try:
            user_alert_status = self.get_object()
            
            # Get snooze_until from request data or default to end of day
            snooze_until = request.data.get('snooze_until')
            if snooze_until:
                from django.utils.dateparse import parse_datetime
                snooze_until = parse_datetime(snooze_until)
            
            user_alert_status.snooze(snooze_until)
            
            serializer = UserAlertStatusSerializer(user_alert_status)
            return Response({
                'success': True,
                'message': 'Alert snoozed',
                'data': serializer.data
            })
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    def get_object(self):
        """Override to ensure user can only access their own alert statuses"""
        obj = super().get_object()
        if obj.user != self.request.user:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can only access your own alerts")
        return obj