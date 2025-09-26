from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .apps import NetworkConfig
from .views import NetworkElementViewSet

app_name = NetworkConfig.name


router = DefaultRouter()
router.register(r"", NetworkElementViewSet, basename="network")

urlpatterns = [
    path("", include(router.urls)),
]

