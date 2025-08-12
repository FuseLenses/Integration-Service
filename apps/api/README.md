# Integration Service API Documentation

## Overview

This API provides endpoints for managing multi-channel e-commerce integrations with Shopify, eBay, and Amazon.

## Authentication

All API endpoints require authentication using token authentication:

```
Authorization: Token your-api-token-here
```

## Base URL

```
https://your-domain.com/api/v1/
```

## Endpoints

### Flows

#### List Flow Runs
```
GET /flows/
```

**Query Parameters:**
- `status`: Filter by status (PENDING, RUNNING, SUCCESS, ERROR, etc.)
- `channel`: Filter by channel (shopify, ebay, amazon)
- `entity_type`: Filter by entity type (product, variant, price, inventory)
- `search`: Search in dedupe_key and trigger
- `ordering`: Sort by created_at, started_at, finished_at, duration_ms

**Response:**
```json
{
  "count": 100,
  "next": "https://api.example.com/flows/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "entity_type": "product",
      "channel": "shopify",
      "status": "SUCCESS",
      "started_at": "2024-01-15T10:30:00Z",
      "finished_at": "2024-01-15T10:30:05Z",
      "duration_ms": 5000,
      "dedupe_key": "abc123",
      "trigger": {"source": "manual", "user_id": 1},
      "steps_count": 3,
      "logs_count": 5,
      "duration_formatted": "5000ms"
    }
  ]
}
```

#### Get Flow Run Details
```
GET /flows/{id}/
```

#### Replay Flow Run
```
POST /flows/{id}/replay/
```

**Request Body:**
```json
{
  "force": false,
  "channels": ["shopify", "ebay"]
}
```

#### Flow Statistics
```
GET /flows/stats/?days=7
```

### Products

#### List Products
```
GET /products/
```

**Query Parameters:**
- `status`: Filter by status
- `vendor`: Filter by vendor
- `product_type`: Filter by product type
- `search`: Search in title, handle, sku, tags
- `ordering`: Sort by created_at, updated_at

#### Sync Product
```
POST /products/{id}/sync/
```

**Request Body:**
```json
{
  "channels": ["shopify", "ebay", "amazon"],
  "since": "2024-01-15T00:00:00Z"
}
```

#### Bulk Sync Products
```
POST /sync/
```

**Request Body:**
```json
{
  "channels": ["shopify", "ebay"],
  "since": "2024-01-15T00:00:00Z",
  "sku_pattern": "ABC*",
  "entity_types": ["product", "variant"]
}
```

### Mappings

#### List Mapping Rules
```
GET /mappings/
```

**Query Parameters:**
- `entity_type`: Filter by entity type
- `channel`: Filter by channel
- `is_active`: Filter by active status
- `search`: Search in name
- `ordering`: Sort by priority, created_at, updated_at

#### Create Mapping Rule
```
POST /mappings/
```

**Request Body:**
```json
{
  "entity_type": "product",
  "channel": "shopify",
  "name": "Luxury Brand Mapping",
  "is_active": true,
  "priority": 200,
  "match_expr": {
    "vendor": {
      "in": ["Oakley", "Ray-Ban"]
    }
  },
  "transform": {
    "title": {
      "concat": ["vendor", " ", "title"]
    },
    "handle": {
      "concat": ["vendor", "-", "handle"]
    },
    "tags": {
      "concat": ["luxury,premium,", "tags"]
    }
  }
}
```

#### Test Mapping Rules
```
POST /mappings/test/
```

**Request Body:**
```json
{
  "entity_type": "product",
  "channel": "shopify",
  "input_data": {
    "title": "Sample Product",
    "vendor": "Oakley",
    "handle": "sample-product"
  }
}
```

**Response:**
```json
{
  "entity_type": "product",
  "channel": "shopify",
  "matches": true,
  "input_data": {...},
  "final_data": {
    "title": "Oakley Sample Product",
    "handle": "Oakley-sample-product",
    "tags": "luxury,premium,sample"
  },
  "applied_rules": [
    {
      "rule_id": 1,
      "rule_name": "Luxury Brand Mapping",
      "priority": 200,
      "transformed_data": {...},
      "diff": {...}
    }
  ],
  "total_rules_applied": 1
}
```

#### Get Sample Data
```
GET /mappings/sample-data/?entity_type=product
```

### Integration Logs

#### List Logs
```
GET /logs/
```

**Query Parameters:**
- `flow_run`: Filter by flow run ID
- `channel`: Filter by channel
- `status`: Filter by status
- `direction`: Filter by direction (IN, OUT)
- `step`: Filter by step name
- `search`: Search in endpoint, message, dedupe_key

### Webhook Events

#### List Webhook Events
```
GET /webhooks/
```

**Query Parameters:**
- `channel`: Filter by channel
- `topic`: Filter by topic
- `processed`: Filter by processed status
- `flow_run`: Filter by flow run ID

#### Reprocess Webhook
```
POST /webhooks/{id}/reprocess/
```

### Channel Listings

#### List Channel Listings
```
GET /channel-listings/
```

**Query Parameters:**
- `channel`: Filter by channel
- `status`: Filter by status
- `product_id`: Filter by product ID
- `variant_id`: Filter by variant ID
- `search`: Search in remote_id, remote_sku

## Webhook Endpoints

### Shopify Webhooks
```
POST /webhooks/shopify/{topic}/
```

**Topics:**
- `product/created`
- `product/updated`
- `product/deleted`
- `inventory_levels/update`
- `orders/create`
- `orders/updated`

### eBay Webhooks
```
POST /webhooks/ebay/{topic}/
```

**Topics:**
- `INVENTORY_ITEM_UPDATED`
- `OFFER_PUBLISHED`
- `ORDER_PAID`

### Amazon Webhooks
```
POST /webhooks/amazon/{topic}/
```

**Topics:**
- `CATALOG_ITEM_CHANGE`
- `PRICING_ITEM_CHANGE`
- `INVENTORY_ITEM_CHANGE`

## Error Responses

All endpoints return consistent error responses:

```json
{
  "error": "Error message",
  "detail": "Detailed error information",
  "code": "ERROR_CODE"
}
```

## Rate Limiting

API requests are rate limited to 100 requests per hour per token.

## Pagination

List endpoints support pagination with the following response format:

```json
{
  "count": 1000,
  "next": "https://api.example.com/endpoint/?page=2",
  "previous": null,
  "results": [...]
}
```

## Examples

### Complete Product Sync Flow

1. **Get product data:**
```bash
curl -H "Authorization: Token your-token" \
     https://api.example.com/products/123/
```

2. **Test mapping rules:**
```bash
curl -X POST -H "Authorization: Token your-token" \
     -H "Content-Type: application/json" \
     -d '{"entity_type": "product", "channel": "shopify", "input_data": {...}}' \
     https://api.example.com/mappings/test/
```

3. **Sync to channels:**
```bash
curl -X POST -H "Authorization: Token your-token" \
     -H "Content-Type: application/json" \
     -d '{"channels": ["shopify", "ebay"]}' \
     https://api.example.com/products/123/sync/
```

4. **Monitor progress:**
```bash
curl -H "Authorization: Token your-token" \
     https://api.example.com/flows/?entity_type=product&channel=shopify
```
