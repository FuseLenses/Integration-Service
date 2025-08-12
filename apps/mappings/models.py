from django.db import models


class MappingRule(models.Model):
    PRODUCT = 'product'
    VARIANT = 'variant'
    PRICE = 'price'
    INVENTORY = 'inventory'

    ENTITY_TYPE_CHOICES = [
        (PRODUCT, 'Product'),
        (VARIANT, 'Variant'),
        (PRICE, 'Price'),
        (INVENTORY, 'Inventory'),
    ]

    SHOPIFY = 'shopify'
    EBAY = 'ebay'
    AMAZON = 'amazon'

    CHANNEL_CHOICES = [
        (SHOPIFY, 'Shopify'),
        (EBAY, 'eBay'),
        (AMAZON, 'Amazon'),
    ]

    entity_type = models.CharField(max_length=20, choices=ENTITY_TYPE_CHOICES)
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES)
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=0)
    match_expr = models.JSONField()  # {field: {op: value}} or {and: [{...}, {...}]}
    transform = models.JSONField()  # {target_field: {op: source_field}}
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'mappings_mappingrule'
        indexes = [
            models.Index(fields=['entity_type', 'channel', 'is_active']),
            models.Index(fields=['priority']),
        ]
        ordering = ['-priority', 'id']


class ChannelListing(models.Model):
    product_id = models.IntegerField()
    variant_id = models.IntegerField(null=True)
    channel = models.CharField(max_length=20, choices=MappingRule.CHANNEL_CHOICES)
    remote_id = models.CharField(max_length=100)
    remote_sku = models.CharField(max_length=100)
    status = models.CharField(max_length=20)
    last_synced_at = models.DateTimeField(auto_now=True)
    metadata = models.JSONField(default=dict)

    class Meta:
        db_table = 'channels_channellisting'
        unique_together = [
            ('product_id', 'variant_id', 'channel'),
            ('channel', 'remote_id'),
            ('channel', 'remote_sku'),
        ]
        indexes = [
            models.Index(fields=['product_id', 'variant_id']),
            models.Index(fields=['channel', 'remote_id']),
            models.Index(fields=['channel', 'remote_sku']),
            models.Index(fields=['last_synced_at']),
        ]
