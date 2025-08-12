import json
import hmac
import hashlib
from django.http import HttpResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
from apps.flows.models import WebhookEvent


@csrf_exempt
@require_http_methods(["POST"])
def shopify_webhook(request, topic):
    """
    Handle Shopify webhooks
    https://shopify.dev/docs/apps/webhooks
    """
    # Verify webhook signature
    signature = request.headers.get('X-Shopify-Hmac-Sha256')
    if not verify_shopify_signature(request.body, signature):
        return HttpResponseBadRequest('Invalid signature')
    
    # Store webhook event
    webhook = WebhookEvent.objects.create(
        channel='shopify',
        topic=topic,
        payload=json.loads(request.body)
    )
    
    # TODO: Process webhook based on topic
    # - product/created, product/updated, product/deleted
    # - inventory_levels/update
    # - orders/create, orders/updated
    
    return HttpResponse(status=200)


@csrf_exempt
@require_http_methods(["POST"])
def ebay_webhook(request, topic):
    """
    Handle eBay webhooks
    https://developer.ebay.com/api-docs/static/notifications-overview.html
    """
    # Store webhook event
    webhook = WebhookEvent.objects.create(
        channel='ebay',
        topic=topic,
        payload=json.loads(request.body)
    )
    
    # TODO: Process eBay notifications
    # - INVENTORY_ITEM_UPDATED
    # - OFFER_PUBLISHED
    # - ORDER_PAID
    
    return HttpResponse(status=200)


@csrf_exempt
@require_http_methods(["POST"])
def amazon_webhook(request, topic):
    """
    Handle Amazon webhooks
    https://developer-docs.amazon.com/sp-api/docs/notifications-api-v1-use-case-guide
    """
    # Store webhook event
    webhook = WebhookEvent.objects.create(
        channel='amazon',
        topic=topic,
        payload=json.loads(request.body)
    )
    
    # TODO: Process Amazon notifications
    # - CATALOG_ITEM_CHANGE
    # - PRICING_ITEM_CHANGE
    # - INVENTORY_ITEM_CHANGE
    
    return HttpResponse(status=200)


def verify_shopify_signature(body, signature):
    """
    Verify Shopify webhook signature
    """
    if not hasattr(settings, 'SHOPIFY_WEBHOOK_SECRET'):
        return True  # Skip verification if secret not configured
    
    expected_signature = hmac.new(
        settings.SHOPIFY_WEBHOOK_SECRET.encode('utf-8'),
        body,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(signature, expected_signature)


# Webhook URL patterns
webhook_patterns = [
    path('webhooks/shopify/<str:topic>/', shopify_webhook, name='shopify-webhook'),
    path('webhooks/ebay/<str:topic>/', ebay_webhook, name='ebay-webhook'),
    path('webhooks/amazon/<str:topic>/', amazon_webhook, name='amazon-webhook'),
]
