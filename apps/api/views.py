from rest_framework import viewsets, status, filters as drf_filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters import rest_framework as django_filters
from django.utils import timezone
from django.db.models import Q, Count
from datetime import datetime, timedelta

from apps.flows.models import FlowRun, FlowStep, IntegrationLog, WebhookEvent
from apps.mappings.models import MappingRule, ChannelListing
from apps.catalog.models import Product, Variant
from apps.mappings.engine import MappingEngine
from apps.mappings.tester import MappingTester
from apps.api.serializers import (
    FlowRunSerializer, FlowStepSerializer, IntegrationLogSerializer,
    WebhookEventSerializer, MappingRuleSerializer, ChannelListingSerializer,
    ProductSerializer, VariantSerializer, MappingTestSerializer,
    SyncRequestSerializer, ReplayRequestSerializer
)


class FlowRunViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for managing flow runs with filtering and replay capabilities
    """
    queryset = FlowRun.objects.all().order_by('-created_at')
    serializer_class = FlowRunSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [django_filters.DjangoFilterBackend, drf_filters.SearchFilter, drf_filters.OrderingFilter]
    filterset_fields = ['status', 'entity_type', 'channel']
    search_fields = ['dedupe_key', 'trigger']
    ordering_fields = ['created_at', 'started_at', 'finished_at', 'duration_ms']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'], serializer_class=ReplayRequestSerializer)
    def replay(self, request, pk=None):
        """
        Replay a flow run with optional channel filtering
        """
        flow_run = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Check if flow is already running
        if flow_run.status in [FlowRun.RUNNING, FlowRun.PENDING]:
            return Response(
                {'error': 'Flow is already running'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create new flow run for replay
        new_flow_run = FlowRun.objects.create(
            entity_type=flow_run.entity_type,
            channel=flow_run.channel,
            trigger={'source': 'replay', 'original_run_id': flow_run.id},
            dedupe_key=f"replay_{flow_run.id}_{int(timezone.now().timestamp())}"
        )
        
        # TODO: Implement actual replay logic using the flow orchestrator
        # This would rebuild the canonical payload and re-execute the flow
        
        return Response({
            'message': 'Replay initiated',
            'new_flow_run_id': new_flow_run.id
        }, status=status.HTTP_202_ACCEPTED)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Get flow run statistics
        """
        # Get date range from query params
        days = int(request.query_params.get('days', 7))
        since = timezone.now() - timedelta(days=days)
        
        queryset = self.get_queryset().filter(created_at__gte=since)
        
        stats = {
            'total_runs': queryset.count(),
            'successful_runs': queryset.filter(status=FlowRun.SUCCESS).count(),
            'failed_runs': queryset.filter(status=FlowRun.ERROR).count(),
            'pending_runs': queryset.filter(status=FlowRun.PENDING).count(),
            'running_runs': queryset.filter(status=FlowRun.RUNNING).count(),
            'avg_duration_ms': queryset.filter(duration_ms__isnull=False).aggregate(
                avg_duration=models.Avg('duration_ms')
            )['avg_duration'] or 0,
            'by_channel': queryset.values('channel').annotate(
                count=Count('id')
            ).order_by('-count'),
            'by_entity_type': queryset.values('entity_type').annotate(
                count=Count('id')
            ).order_by('-count'),
        }
        
        return Response(stats)


class FlowStepViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for flow steps
    """
    queryset = FlowStep.objects.all().order_by('-created_at')
    serializer_class = FlowStepSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [django_filters.DjangoFilterBackend, drf_filters.OrderingFilter]
    filterset_fields = ['flow_run', 'status', 'name']
    ordering_fields = ['created_at', 'started_at', 'finished_at', 'duration_ms']
    ordering = ['-created_at']


class IntegrationLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for integration logs
    """
    queryset = IntegrationLog.objects.all().order_by('-created_at')
    serializer_class = IntegrationLogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [django_filters.DjangoFilterBackend, drf_filters.SearchFilter, drf_filters.OrderingFilter]
    filterset_fields = ['flow_run', 'channel', 'status', 'direction', 'step']
    search_fields = ['endpoint', 'message', 'dedupe_key']
    ordering_fields = ['created_at', 'duration_ms', 'attempt']
    ordering = ['-created_at']


class WebhookEventViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for webhook events
    """
    queryset = WebhookEvent.objects.all().order_by('-received_at')
    serializer_class = WebhookEventSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [django_filters.DjangoFilterBackend, drf_filters.SearchFilter, drf_filters.OrderingFilter]
    filterset_fields = ['channel', 'topic', 'processed', 'flow_run']
    search_fields = ['topic']
    ordering_fields = ['received_at']
    ordering = ['-received_at']

    @action(detail=True, methods=['post'])
    def reprocess(self, request, pk=None):
        """
        Reprocess a webhook event
        """
        webhook = self.get_object()
        webhook.processed = False
        webhook.error = None
        webhook.save()
        
        # TODO: Trigger webhook processing
        return Response({'message': 'Webhook queued for reprocessing'})


class MappingRuleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for mapping rules with testing capabilities
    """
    queryset = MappingRule.objects.all().order_by('-priority', 'id')
    serializer_class = MappingRuleSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [django_filters.DjangoFilterBackend, drf_filters.SearchFilter, drf_filters.OrderingFilter]
    filterset_fields = ['entity_type', 'channel', 'is_active']
    search_fields = ['name']
    ordering_fields = ['priority', 'created_at', 'updated_at']
    ordering = ['-priority', 'id']

    @action(detail=False, methods=['post'], serializer_class=MappingTestSerializer)
    def test(self, request):
        """
        Test mapping rules with sample data
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        tester = MappingTester()
        
        if 'rule_id' in serializer.validated_data:
            # Test specific rule
            result = tester.test_rule(
                serializer.validated_data['rule_id'],
                serializer.validated_data['input_data']
            )
        else:
            # Test channel mapping
            result = tester.test_channel_mapping(
                serializer.validated_data['entity_type'],
                serializer.validated_data['channel'],
                serializer.validated_data['input_data']
            )
        
        return Response(result)

    @action(detail=False, methods=['get'])
    def sample_data(self, request):
        """
        Get sample data for testing
        """
        entity_type = request.query_params.get('entity_type', 'product')
        tester = MappingTester()
        sample_data = tester.get_sample_data(entity_type)
        
        return Response({
            'entity_type': entity_type,
            'sample_data': sample_data
        })


class ChannelListingViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for channel listings
    """
    queryset = ChannelListing.objects.all().order_by('-last_synced_at')
    serializer_class = ChannelListingSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [django_filters.DjangoFilterBackend, drf_filters.SearchFilter, drf_filters.OrderingFilter]
    filterset_fields = ['channel', 'status', 'product_id', 'variant_id']
    search_fields = ['remote_id', 'remote_sku']
    ordering_fields = ['last_synced_at']
    ordering = ['-last_synced_at']


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for products with sync capabilities
    """
    queryset = Product.objects.all().order_by('-updated_at')
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [django_filters.DjangoFilterBackend, drf_filters.SearchFilter, drf_filters.OrderingFilter]
    filterset_fields = ['status', 'vendor', 'product_type']
    search_fields = ['title', 'handle', 'sku', 'tags']
    ordering_fields = ['created_at', 'updated_at']
    ordering = ['-updated_at']

    @action(detail=True, methods=['post'], serializer_class=SyncRequestSerializer)
    def sync(self, request, pk=None):
        """
        Sync a product to specified channels
        """
        product = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        channels = serializer.validated_data.get('channels', ['shopify', 'ebay', 'amazon'])
        
        # TODO: Implement actual sync logic
        # This would create a flow run for each channel
        
        return Response({
            'message': f'Product {product.id} queued for sync to {", ".join(channels)}',
            'product_id': product.id,
            'channels': channels
        }, status=status.HTTP_202_ACCEPTED)

    @action(detail=False, methods=['post'], serializer_class=SyncRequestSerializer)
    def bulk_sync(self, request):
        """
        Bulk sync products based on filters
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Build queryset based on filters
        queryset = self.get_queryset()
        
        if 'since' in serializer.validated_data:
            queryset = queryset.filter(updated_at__gte=serializer.validated_data['since'])
        
        if 'sku_pattern' in serializer.validated_data:
            pattern = serializer.validated_data['sku_pattern']
            queryset = queryset.filter(variants__sku__icontains=pattern)
        
        channels = serializer.validated_data.get('channels', ['shopify', 'ebay', 'amazon'])
        
        # TODO: Implement bulk sync logic
        product_count = queryset.count()
        
        return Response({
            'message': f'{product_count} products queued for sync to {", ".join(channels)}',
            'product_count': product_count,
            'channels': channels
        }, status=status.HTTP_202_ACCEPTED)


class VariantViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for variants
    """
    queryset = Variant.objects.all().order_by('-updated_at')
    serializer_class = VariantSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [django_filters.DjangoFilterBackend, drf_filters.SearchFilter, drf_filters.OrderingFilter]
    filterset_fields = ['product', 'weight_unit']
    search_fields = ['sku', 'barcode']
    ordering_fields = ['created_at', 'updated_at', 'price']
    ordering = ['-updated_at']
