from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import Alert, AlertTarget, UserAlertStatus

User = get_user_model()


@receiver(post_save, sender=Alert)
def create_user_alert_statuses(sender, instance, created, **kwargs):
    """
    Signal receiver to create UserAlertStatus records when a new Alert is created.
    This implements the core business logic for alert visibility and initial state creation.
    """
    if created and instance.is_active:
        # Get all target users for this alert
        target_users = get_target_users_for_alert(instance)
        
        # Create UserAlertStatus records for each target user
        user_alert_statuses = []
        for user in target_users:
            user_alert_status = UserAlertStatus(
                user=user,
                alert=instance,
                status='UNREAD'
            )
            user_alert_statuses.append(user_alert_status)
        
        # Bulk create for better performance
        if user_alert_statuses:
            UserAlertStatus.objects.bulk_create(user_alert_statuses, ignore_conflicts=True)


def get_target_users_for_alert(alert):
    """
    Determine all target users for a given alert based on AlertTarget entries.
    
    Args:
        alert: Alert instance
        
    Returns:
        QuerySet of User instances
    """
    target_users = User.objects.none()  # Empty queryset to start
    
    for target in alert.targets.all():
        if target.target_type == 'ORG':
            # Organization-wide alert - target all users
            target_users = target_users.union(User.objects.all())
            
        elif target.target_type == 'TEAM' and target.target_id:
            # Team-specific alert - target all users in the team
            team_users = User.objects.filter(team_id=target.target_id)
            target_users = target_users.union(team_users)
            
        elif target.target_type == 'USER' and target.target_id:
            # User-specific alert - target specific user
            specific_user = User.objects.filter(id=target.target_id)
            target_users = target_users.union(specific_user)
    
    return target_users.distinct()
