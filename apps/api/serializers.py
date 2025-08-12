from rest_framework import serializers
from django_filters import rest_framework as filters
from apps.flows.models import FlowRun, FlowStep, IntegrationLog, WebhookEvent
from apps.mappings.models import MappingRule, ChannelListing
from apps.catalog.models import Product, Variant, Image, Inventory
from apps.catalog.dtos import ProductDTO, VariantDTO


class FlowRunSerializer(serializers.ModelSerializer):
    steps_count = serializers.SerializerMethodField()
    logs_count = serializers.SerializerMethodField()
    duration_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = FlowRun
        fields = [
            'id', 'entity_type', 'channel', 'status', 'started_at', 
            'finished_at', 'duration_ms', 'dedupe_key', 'trigger',
            'created_at', 'updated_at', 'steps_count', 'logs_count',
            'duration_formatted'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_steps_count(self, obj):
        return obj.steps.count()

    def get_logs_count(self, obj):
        return obj.logs.count()

    def get_duration_formatted(self, obj):
        if obj.duration_ms:
            return f"{obj.duration_ms}ms"
        return None


class FlowStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = FlowStep
        fields = [
            'id', 'flow_run', 'name', 'status', 'attempt', 
            'started_at', 'finished_at', 'duration_ms', 'note', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class IntegrationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = IntegrationLog
        fields = [
            'id', 'flow_run', 'step', 'direction', 'channel', 'endpoint',
            'status', 'http_code', 'attempt', 'duration_ms', 'dedupe_key',
            'message', 'request_json', 'response_json', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class WebhookEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebhookEvent
        fields = [
            'id', 'channel', 'topic', 'received_at', 'payload',
            'flow_run', 'processed', 'error'
        ]
        read_only_fields = ['id', 'received_at']


class MappingRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = MappingRule
        fields = [
            'id', 'entity_type', 'channel', 'name', 'is_active',
            'priority', 'match_expr', 'transform', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ChannelListingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChannelListing
        fields = [
            'id', 'product_id', 'variant_id', 'channel', 'remote_id',
            'remote_sku', 'status', 'last_synced_at', 'metadata'
        ]
        read_only_fields = ['id', 'last_synced_at']


class ProductSerializer(serializers.ModelSerializer):
    variants_count = serializers.SerializerMethodField()
    images_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'handle', 'title', 'description', 'vendor', 'product_type',
            'tags', 'status', 'option1_name', 'option2_name', 'option3_name',
            'created_at', 'updated_at', 'variants_count', 'images_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_variants_count(self, obj):
        return obj.variants.count()

    def get_images_count(self, obj):
        return obj.images.count()


class VariantSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source='product.title', read_only=True)
    inventory_quantity = serializers.SerializerMethodField()
    
    class Meta:
        model = Variant
        fields = [
            'id', 'product', 'product_title', 'sku', 'option1_value',
            'option2_value', 'option3_value', 'price', 'compare_at_price',
            'inventory_quantity', 'image_src', 'variant_image', 'barcode',
            'weight', 'weight_unit', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_inventory_quantity(self, obj):
        try:
            return obj.inventory_items.get(location='default').quantity
        except Inventory.DoesNotExist:
            return 0


class MappingTestSerializer(serializers.Serializer):
    entity_type = serializers.ChoiceField(choices=MappingRule.ENTITY_TYPE_CHOICES)
    channel = serializers.ChoiceField(choices=MappingRule.CHANNEL_CHOICES)
    input_data = serializers.JSONField()
    rule_id = serializers.IntegerField(required=False)


class SyncRequestSerializer(serializers.Serializer):
    channels = serializers.ListField(
        child=serializers.ChoiceField(choices=MappingRule.CHANNEL_CHOICES),
        required=False
    )
    since = serializers.DateTimeField(required=False)
    sku_pattern = serializers.CharField(required=False)
    entity_types = serializers.ListField(
        child=serializers.ChoiceField(choices=MappingRule.ENTITY_TYPE_CHOICES),
        required=False
    )


class ReplayRequestSerializer(serializers.Serializer):
    force = serializers.BooleanField(default=False)
    channels = serializers.ListField(
        child=serializers.ChoiceField(choices=MappingRule.CHANNEL_CHOICES),
        required=False
    )
