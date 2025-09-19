from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AlertViewSet, UserAlertViewSet

router = DefaultRouter()
router.register(r'admin/alerts', AlertViewSet, basename='admin-alerts')
router.register(r'user/alerts', UserAlertViewSet, basename='user-alerts')

urlpatterns = [
    path('', include(router.urls)),
]
