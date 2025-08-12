from rest_framework.routers import DefaultRouter
from shopapp.views_api import ProductViewSet, OrderViewSet  # Импортируй свои ViewSet

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'orders', OrderViewSet, basename='order')

urlpatterns = router.urls