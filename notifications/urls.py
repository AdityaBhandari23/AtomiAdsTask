from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import NotificationDeliveryViewSet, analytics_view

router = DefaultRouter()
router.register(r'deliveries', NotificationDeliveryViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('analytics/', analytics_view, name='analytics'),
]
