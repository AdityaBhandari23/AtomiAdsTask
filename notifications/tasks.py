from django.utils import timezone
from datetime import timedelta
from django.db.models import Q
from alerts.models import UserAlertStatus
from .channels import NotificationChannelFactory
import logging

logger = logging.getLogger(__name__)


def process_reminders_and_snooze():
    """
    Main background task that runs every 5-10 minutes to:
    1. Reset snoozed alerts that have expired
    2. Send reminders for unread alerts
    
    This function is designed to be called by django-q2 scheduler
    """
    try:
        # Step 1: Reset expired snoozes
        reset_expired_snoozes()
        
        # Step 2: Send reminders
        send_reminders()
        
        logger.info("Successfully processed reminders and snooze resets")
        
    except Exception as e:
        logger.error(f"Error in process_reminders_and_snooze: {str(e)}")
        raise


def reset_expired_snoozes():
    """
    Find all UserAlertStatus records where status is 'SNOOZED' 
    and the snoozed_until timestamp is in the past.
    Change their status back to 'UNREAD'.
    """
    now = timezone.now()
    
    expired_snoozes = UserAlertStatus.objects.filter(
        status='SNOOZED',
        snoozed_until__lt=now
    )
    
    count = 0
    for user_alert_status in expired_snoozes:
        user_alert_status.reset_snooze()
        count += 1
    
    if count > 0:
        logger.info(f"Reset {count} expired snoozes")
    
    return count


def send_reminders():
    """
    Find all UserAlertStatus records that need reminders and send them.
    
    Conditions for sending reminders:
    - The associated alert is active and has reminders enabled
    - The user's status is 'UNREAD'
    - The last_notified_at field is either null or more than 2 hours in the past
    """
    now = timezone.now()
    two_hours_ago = now - timedelta(hours=2)
    
    # Find users that need reminders
    users_needing_reminders = UserAlertStatus.objects.filter(
        # Alert is active
        Q(alert__start_time__lte=now) &
        (Q(alert__expiry_time__isnull=True) | Q(alert__expiry_time__gte=now)) &
        # Reminders are enabled
        Q(alert__reminders_enabled=True) &
        # Status is UNREAD
        Q(status='UNREAD') &
        # Last notified is null or more than 2 hours ago
        (Q(last_notified_at__isnull=True) | Q(last_notified_at__lt=two_hours_ago))
    ).select_related('user', 'alert')
    
    count = 0
    for user_alert_status in users_needing_reminders:
        try:
            # Send notification using the strategy pattern
            channel = NotificationChannelFactory.get_channel('IN_APP')
            result = channel.send(user_alert_status)
            
            if result['success']:
                # Update last_notified_at timestamp
                user_alert_status.last_notified_at = now
                user_alert_status.save(update_fields=['last_notified_at'])
                count += 1
                
                logger.debug(f"Sent reminder to {user_alert_status.user.username} for alert {user_alert_status.alert.title}")
            else:
                logger.warning(f"Failed to send reminder: {result.get('error_message')}")
                
        except Exception as e:
            logger.error(f"Error sending reminder to {user_alert_status.user.username}: {str(e)}")
    
    if count > 0:
        logger.info(f"Sent {count} reminder notifications")
    
    return count


def schedule_reminder_task():
    """
    Helper function to schedule the recurring task.
    This should be called once to set up the recurring task.
    """
    from django_q.tasks import schedule
    from django_q.models import Schedule
    
    # Check if task is already scheduled
    existing_schedule = Schedule.objects.filter(
        func='notifications.tasks.process_reminders_and_snooze',
        schedule_type=Schedule.MINUTES
    ).first()
    
    if not existing_schedule:
        # Schedule the task to run every 10 minutes
        schedule(
            'notifications.tasks.process_reminders_and_snooze',
            schedule_type=Schedule.MINUTES,
            minutes=10,
            repeats=-1  # Repeat indefinitely
        )
        logger.info("Scheduled reminder task to run every 10 minutes")
    else:
        logger.info("Reminder task already scheduled")


def manual_test_reminders():
    """
    Manual test function for development/debugging
    """
    logger.info("Running manual test of reminder system")
    
    reset_count = reset_expired_snoozes()
    reminder_count = send_reminders()
    
    return {
        'reset_snoozes': reset_count,
        'sent_reminders': reminder_count
    }
