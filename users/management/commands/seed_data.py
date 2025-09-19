from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import get_user_model
from users.models import Team
from alerts.models import Alert, AlertTarget

User = get_user_model()


class Command(BaseCommand):
    help = 'Populate the database with sample data for testing'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )
    
    def handle(self, *args, **options):
        if options['clear']:
            self.clear_data()
        
        self.stdout.write('Seeding database with sample data...')
        
        # Create teams
        teams = self.create_teams()
        
        # Create users
        users = self.create_users(teams)
        
        # Create alerts
        alerts = self.create_alerts(teams, users)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created:\n'
                f'- {len(teams)} teams\n'
                f'- {len(users)} users\n'
                f'- {len(alerts)} alerts'
            )
        )
    
    def clear_data(self):
        self.stdout.write('Clearing existing data...')
        
        # Clear in reverse dependency order
        Alert.objects.all().delete()
        User.objects.filter(is_superuser=False).delete()
        Team.objects.all().delete()
        
        self.stdout.write('Existing data cleared.')
    
    def create_teams(self):
        teams_data = [
            'Engineering',
            'Product',
            'Marketing',
            'Sales',
            'Support',
        ]
        
        teams = []
        for team_name in teams_data:
            team, created = Team.objects.get_or_create(name=team_name)
            teams.append(team)
            if created:
                self.stdout.write(f'Created team: {team_name}')
        
        return teams
    
    def create_users(self, teams):
        users_data = [
            {
                'username': 'john_doe',
                'email': 'john@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'team': teams[0],  # Engineering
            },
            {
                'username': 'jane_smith',
                'email': 'jane@example.com',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'team': teams[0],  # Engineering
            },
            {
                'username': 'alice_johnson',
                'email': 'alice@example.com',
                'first_name': 'Alice',
                'last_name': 'Johnson',
                'team': teams[1],  # Product
            },
            {
                'username': 'bob_wilson',
                'email': 'bob@example.com',
                'first_name': 'Bob',
                'last_name': 'Wilson',
                'team': teams[2],  # Marketing
            },
            {
                'username': 'carol_brown',
                'email': 'carol@example.com',
                'first_name': 'Carol',
                'last_name': 'Brown',
                'team': teams[3],  # Sales
            },
            {
                'username': 'admin_user',
                'email': 'admin@example.com',
                'first_name': 'Admin',
                'last_name': 'User',
                'team': None,
                'is_staff': True,
                'is_superuser': True,
            },
        ]
        
        users = []
        for user_data in users_data:
            username = user_data['username']
            user, created = User.objects.get_or_create(
                username=username,
                defaults=user_data
            )
            
            if created:
                user.set_password('password123')  # Default password for testing
                user.save()
                self.stdout.write(f'Created user: {username}')
            
            users.append(user)
        
        return users
    
    def create_alerts(self, teams, users):
        now = timezone.now()
        
        alerts_data = [
            {
                'title': 'System Maintenance Scheduled',
                'message': 'Scheduled maintenance will occur tonight from 2 AM to 4 AM EST. Some services may be temporarily unavailable.',
                'severity': 'INFO',
                'start_time': now,
                'expiry_time': now + timedelta(days=1),
                'reminders_enabled': True,
                'targets': [
                    {'target_type': 'ORG', 'target_id': None},  # Organization-wide
                ]
            },
            {
                'title': 'Database Performance Warning',
                'message': 'Database response times are higher than normal. Engineering team is investigating.',
                'severity': 'WARNING',
                'start_time': now - timedelta(hours=1),
                'expiry_time': now + timedelta(hours=6),
                'reminders_enabled': True,
                'targets': [
                    {'target_type': 'TEAM', 'target_id': teams[0].id},  # Engineering team
                ]
            },
            {
                'title': 'Critical Security Update Required',
                'message': 'A critical security vulnerability has been identified. Please update all systems immediately.',
                'severity': 'CRITICAL',
                'start_time': now - timedelta(minutes=30),
                'expiry_time': now + timedelta(days=2),
                'reminders_enabled': True,
                'targets': [
                    {'target_type': 'TEAM', 'target_id': teams[0].id},  # Engineering team
                ]
            },
            {
                'title': 'New Product Feature Release',
                'message': 'We are excited to announce the release of our new dashboard feature. Check out the updated documentation.',
                'severity': 'INFO',
                'start_time': now - timedelta(hours=2),
                'expiry_time': now + timedelta(days=7),
                'reminders_enabled': False,
                'targets': [
                    {'target_type': 'TEAM', 'target_id': teams[1].id},  # Product team
                    {'target_type': 'TEAM', 'target_id': teams[2].id},  # Marketing team
                ]
            },
            {
                'title': 'Personal Task Reminder',
                'message': 'Remember to complete your quarterly review by the end of the week.',
                'severity': 'INFO',
                'start_time': now - timedelta(hours=4),
                'expiry_time': now + timedelta(days=3),
                'reminders_enabled': True,
                'targets': [
                    {'target_type': 'USER', 'target_id': users[0].id},  # John Doe
                ]
            },
            {
                'title': 'API Rate Limit Exceeded',
                'message': 'API rate limits are being exceeded. Please review usage patterns and optimize API calls.',
                'severity': 'WARNING',
                'start_time': now - timedelta(minutes=45),
                'expiry_time': now + timedelta(hours=4),
                'reminders_enabled': True,
                'targets': [
                    {'target_type': 'TEAM', 'target_id': teams[0].id},  # Engineering team
                ]
            },
        ]
        
        alerts = []
        for alert_data in alerts_data:
            targets_data = alert_data.pop('targets')
            
            alert = Alert.objects.create(**alert_data)
            
            # Create alert targets
            for target_data in targets_data:
                AlertTarget.objects.create(alert=alert, **target_data)
            
            alerts.append(alert)
            self.stdout.write(f'Created alert: {alert.title}')
        
        return alerts
