from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from . import views

# Create router and register viewsets
router = DefaultRouter()
router.register(r'flows', views.FlowRunViewSet, basename='flow')
router.register(r'flow-steps', views.FlowStepViewSet, basename='flow-step')
router.register(r'logs', views.IntegrationLogViewSet, basename='log')
router.register(r'webhooks', views.WebhookEventViewSet, basename='webhook')
router.register(r'mappings', views.MappingRuleViewSet, basename='mapping')
router.register(r'channel-listings', views.ChannelListingViewSet, basename='channel-listing')
router.register(r'products', views.ProductViewSet, basename='product')
router.register(r'variants', views.VariantViewSet, basename='variant')

# API URL patterns
urlpatterns = [
    # Router URLs
    path('', include(router.urls)),
    
    # Authentication
    path('auth/token/', obtain_auth_token, name='api_token_auth'),
    
    # Custom endpoints
    path('sync/', views.ProductViewSet.as_view({'post': 'bulk_sync'}), name='bulk-sync'),
    path('mappings/test/', views.MappingRuleViewSet.as_view({'post': 'test'}), name='mapping-test'),
    path('mappings/sample-data/', views.MappingRuleViewSet.as_view({'get': 'sample_data'}), name='mapping-sample-data'),
    path('flows/stats/', views.FlowRunViewSet.as_view({'get': 'stats'}), name='flow-stats'),
]

# Include DRF browsable API
urlpatterns += [
    path('api-auth/', include('rest_framework.urls')),
]
