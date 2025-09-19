from abc import ABC, abstractmethod
from typing import Dict, Any
from .models import NotificationDelivery


class NotificationChannel(ABC):
    """Abstract base class for notification channels (Strategy Pattern)"""
    
    @abstractmethod
    def send(self, user_alert_status, **kwargs) -> Dict[str, Any]:
        """
        Send notification to user
        
        Args:
            user_alert_status: UserAlertStatus instance
            **kwargs: Additional channel-specific parameters
            
        Returns:
            Dict with 'success' (bool) and optional 'error_message' (str)
        """
        pass
    
    @abstractmethod
    def get_channel_name(self) -> str:
        """Return the channel name for logging"""
        pass


class InAppChannel(NotificationChannel):
    """In-app notification channel implementation"""
    
    def send(self, user_alert_status, **kwargs) -> Dict[str, Any]:
        """
        Send in-app notification (for MVP, just log the delivery)
        """
        try:
            # For MVP, we just create a delivery record
            # In a real implementation, this might push to a websocket or queue
            
            delivery = NotificationDelivery.objects.create(
                user_alert_status=user_alert_status,
                channel='IN_APP',
                success=True
            )
            
            return {
                'success': True,
                'delivery_id': delivery.id,
                'message': f"In-app notification sent to {user_alert_status.user.username}"
            }
            
        except Exception as e:
            # Log the error and create failed delivery record
            NotificationDelivery.objects.create(
                user_alert_status=user_alert_status,
                channel='IN_APP',
                success=False,
                error_message=str(e)
            )
            
            return {
                'success': False,
                'error_message': str(e)
            }
    
    def get_channel_name(self) -> str:
        return 'IN_APP'


class EmailChannel(NotificationChannel):
    """Email notification channel implementation (placeholder for future)"""
    
    def send(self, user_alert_status, **kwargs) -> Dict[str, Any]:
        """
        Send email notification (placeholder implementation)
        """
        try:
            # Placeholder implementation
            # In a real implementation, this would use Django's email backend
            
            delivery = NotificationDelivery.objects.create(
                user_alert_status=user_alert_status,
                channel='EMAIL',
                success=True
            )
            
            return {
                'success': True,
                'delivery_id': delivery.id,
                'message': f"Email notification sent to {user_alert_status.user.email}"
            }
            
        except Exception as e:
            NotificationDelivery.objects.create(
                user_alert_status=user_alert_status,
                channel='EMAIL',
                success=False,
                error_message=str(e)
            )
            
            return {
                'success': False,
                'error_message': str(e)
            }
    
    def get_channel_name(self) -> str:
        return 'EMAIL'


class NotificationChannelFactory:
    """Factory class to get notification channel instances"""
    
    _channels = {
        'IN_APP': InAppChannel,
        'EMAIL': EmailChannel,
    }
    
    @classmethod
    def get_channel(cls, channel_name: str) -> NotificationChannel:
        """Get notification channel instance by name"""
        if channel_name not in cls._channels:
            raise ValueError(f"Unknown notification channel: {channel_name}")
        
        return cls._channels[channel_name]()
    
    @classmethod
    def get_available_channels(cls) -> list:
        """Get list of available channel names"""
        return list(cls._channels.keys())
