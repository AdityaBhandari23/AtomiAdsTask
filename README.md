# Alerting & Notification Platform

A complete backend system for managing alerts and notifications using Django and Django Rest Framework.

## Features

- **User & Team Management**: Custom user model with team associations
- **Alert System**: Create, manage, and target alerts to organizations, teams, or individual users
- **Real-time Notifications**: Background task system for sending reminders and managing snooze functionality
- **Analytics**: System-wide metrics and reporting
- **RESTful API**: Comprehensive API endpoints for all functionality
- **Admin Interface**: Django admin integration for easy management

## Technology Stack

- **Framework**: Django 4.2
- **API**: Django Rest Framework (DRF)
- **Background Tasks**: django-q2 with Redis
- **Database**: SQLite (development) / PostgreSQL (production ready)
- **Authentication**: Django's built-in authentication system

## Architecture Patterns

- **Strategy Pattern**: Notification channels (In-App, Email, SMS, etc.)
- **State Pattern**: User alert status management (Unread, Read, Snoozed)
- **Signal Pattern**: Automatic user alert status creation on alert creation

## Project Structure

```
notification_system/
├── notification_system/    # Django project settings
├── users/                  # User and Team management
├── alerts/                 # Alert creation and management
├── notifications/          # Notification delivery and analytics
├── manage.py
└── requirements.txt
```

## Quick Start

### Prerequisites

- Python 3.8+
- Redis server (for background tasks)

### Installation

1. **Clone the repository and navigate to project directory**
   ```bash
   cd notification_system
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   .\venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install Django djangorestframework django-q2 redis django-cors-headers
   ```

4. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create sample data**
   ```bash
   python manage.py seed_data
   ```

6. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

### Running the Application

1. **Start the Django development server**
   ```bash
   python manage.py runserver
   ```
   The API will be available at `http://localhost:8000/api/`

2. **Start Redis server** (in a separate terminal)
   ```bash
   redis-server
   ```

3. **Start the django-q2 cluster** (in another separate terminal)
   ```bash
   # Activate virtual environment first
   .\venv\Scripts\activate  # Windows
   # source venv/bin/activate  # macOS/Linux
   
   python manage.py qcluster
   ```

4. **Set up the reminder scheduler** (one-time setup)
   ```bash
   python manage.py setup_scheduler
   ```

## API Endpoints

### Admin APIs (prefix: `/api/admin/`)

- `POST /api/admin/alerts/` - Create a new alert
- `GET /api/admin/alerts/` - List all alerts (supports filtering)
- `PUT /api/admin/alerts/<id>/` - Update an existing alert
- `DELETE /api/admin/alerts/<id>/` - Delete an alert

### User APIs (prefix: `/api/user/`)

- `GET /api/user/alerts/` - Fetch active alerts for authenticated user
- `POST /api/user/alerts/<id>/read/` - Mark alert as read
- `POST /api/user/alerts/<id>/snooze/` - Snooze alert

### Analytics API

- `GET /api/analytics/` - Get system-wide metrics

### Additional APIs

- `GET /api/teams/` - List teams
- `GET /api/users/` - List users
- `GET /api/users/me/` - Get current user profile
- `GET /api/deliveries/` - View notification delivery logs (admin only)

## API Usage Examples

### Creating an Alert (Admin)

```bash
curl -X POST http://localhost:8000/api/admin/alerts/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Basic <your-auth-token>" \
  -d '{
    "title": "System Maintenance",
    "message": "Scheduled maintenance tonight",
    "severity": "INFO",
    "start_time": "2024-01-01T20:00:00Z",
    "expiry_time": "2024-01-02T06:00:00Z",
    "reminders_enabled": true,
    "targets": [
      {"target_type": "ORG", "target_id": null}
    ]
  }'
```

### Getting User Alerts

```bash
curl -X GET http://localhost:8000/api/user/alerts/ \
  -H "Authorization: Basic <your-auth-token>"
```

### Marking Alert as Read

```bash
curl -X POST http://localhost:8000/api/user/alerts/1/read/ \
  -H "Authorization: Basic <your-auth-token>"
```

### Getting Analytics

```bash
curl -X GET http://localhost:8000/api/analytics/ \
  -H "Authorization: Basic <your-auth-token>"
```

## Data Models

### User & Teams
- **Team**: name, created_at
- **User**: Extends Django's AbstractUser with team relationship

### Alerts
- **Alert**: title, message, severity, start_time, expiry_time, reminders_enabled
- **AlertTarget**: Defines alert audience (ORG/TEAM/USER)
- **UserAlertStatus**: Tracks user-specific alert states

### Notifications
- **NotificationDelivery**: Logs all notification attempts

## Background Tasks

The system uses django-q2 to handle:

1. **Snooze Reset**: Automatically resets snoozed alerts when snooze period expires
2. **Reminder System**: Sends notifications every 2 hours for unread alerts

Tasks run every 10 minutes to process these operations.

## Authentication

The API uses Django's built-in authentication system. For development, you can use:

- **Username/Password**: Basic authentication
- **Session Authentication**: For web clients

## Testing Data

The `seed_data` command creates:
- 5 teams (Engineering, Product, Marketing, Sales, Support)
- 6 users including an admin user
- 6 sample alerts with different severities and targets

**Default login credentials:**
- Admin: `admin_user` / `password123`
- Regular users: `john_doe`, `jane_smith`, etc. / `password123`

## Development

### Running Tests

```bash
python manage.py test
```

### Clearing and Reseeding Data

```bash
python manage.py seed_data --clear
```

### Accessing Django Admin

Visit `http://localhost:8000/admin/` and login with superuser credentials.

### Monitoring Background Tasks

Visit Django admin → Django Q → Tasks to monitor background task execution.

## Production Deployment

For production deployment:

1. **Environment Variables**: Set up proper environment variables for sensitive settings
2. **Database**: Configure PostgreSQL or another production database
3. **Redis**: Set up Redis server for background tasks
4. **Static Files**: Configure static file serving
5. **Security**: Update security settings, CORS, and authentication

## API Response Format

### Success Response
```json
{
  "id": 1,
  "title": "Alert Title",
  "message": "Alert message",
  "severity": "INFO",
  "status": "UNREAD"
}
```

### Error Response
```json
{
  "error": "Error message",
  "detail": "Detailed error information"
}
```

### Analytics Response
```json
{
  "total_alerts": 150,
  "alerts_by_severity": {
    "INFO": 100,
    "WARNING": 40,
    "CRITICAL": 10
  },
  "read_vs_unread": {
    "read": 800,
    "unread": 1200
  },
  "snooze_counts_per_alert": [
    {
      "alert_id": 1,
      "alert_title": "System Outage",
      "snooze_count": 45
    }
  ]
}
```

## Troubleshooting

### Common Issues

1. **Redis Connection Error**: Ensure Redis server is running
2. **Migration Issues**: Run `python manage.py makemigrations` then `python manage.py migrate`
3. **Permission Denied**: Ensure user has proper authentication and permissions
4. **Background Tasks Not Running**: Verify django-q2 cluster is running and Redis is accessible

### Logs

Background tasks log to Django's logging system. Check console output or configure file logging for production.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.
