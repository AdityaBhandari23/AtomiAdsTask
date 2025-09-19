from django.core.management.base import BaseCommand
from notifications.tasks import schedule_reminder_task


class Command(BaseCommand):
    help = 'Set up the recurring reminder task scheduler'
    
    def handle(self, *args, **options):
        self.stdout.write('Setting up reminder task scheduler...')
        
        try:
            schedule_reminder_task()
            self.stdout.write(
                self.style.SUCCESS('Successfully set up reminder task scheduler')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Failed to set up scheduler: {str(e)}')
            )
            raise
