from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Alert, AlertTarget, UserAlertStatus

User = get_user_model()


class AlertTargetSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertTarget
        fields = ['target_type', 'target_id']


class AlertSerializer(serializers.ModelSerializer):
    targets = AlertTargetSerializer(many=True)
    is_active = serializers.ReadOnlyField()
    
    class Meta:
        model = Alert
        fields = [
            'id', 'title', 'message', 'severity', 'start_time',
            'expiry_time', 'reminders_enabled', 'created_at',
            'targets', 'is_active'
        ]
        read_only_fields = ['created_at']
    
    def create(self, validated_data):
        targets_data = validated_data.pop('targets')
        alert = Alert.objects.create(**validated_data)
        
        for target_data in targets_data:
            AlertTarget.objects.create(alert=alert, **target_data)
        
        return alert
    
    def update(self, instance, validated_data):
        targets_data = validated_data.pop('targets', None)
        
        # Update alert fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update targets if provided
        if targets_data is not None:
            # Delete existing targets
            instance.targets.all().delete()
            
            # Create new targets
            for target_data in targets_data:
                AlertTarget.objects.create(alert=instance, **target_data)
        
        return instance


class UserAlertStatusSerializer(serializers.ModelSerializer):
    alert_title = serializers.CharField(source='alert.title', read_only=True)
    alert_message = serializers.CharField(source='alert.message', read_only=True)
    alert_severity = serializers.CharField(source='alert.severity', read_only=True)
    alert_start_time = serializers.DateTimeField(source='alert.start_time', read_only=True)
    alert_expiry_time = serializers.DateTimeField(source='alert.expiry_time', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = UserAlertStatus
        fields = [
            'id', 'alert', 'alert_title', 'alert_message', 'alert_severity',
            'alert_start_time', 'alert_expiry_time', 'status', 'snoozed_until',
            'last_notified_at', 'created_at', 'updated_at', 'user_username'
        ]
        read_only_fields = ['created_at', 'updated_at', 'last_notified_at']


class UserAlertListSerializer(serializers.ModelSerializer):
    """Serializer for user's alert list view with embedded alert details"""
    alert = AlertSerializer(read_only=True)
    
    class Meta:
        model = UserAlertStatus
        fields = [
            'id', 'alert', 'status', 'snoozed_until',
            'last_notified_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'last_notified_at']


class AlertActionSerializer(serializers.Serializer):
    """Serializer for alert actions like read/snooze"""
    action = serializers.ChoiceField(choices=['read', 'snooze'])
    snooze_until = serializers.DateTimeField(required=False)
    
    def validate(self, data):
        if data['action'] == 'snooze' and 'snooze_until' not in data:
            # If no snooze_until provided, we'll snooze until end of day
            pass
        return data
