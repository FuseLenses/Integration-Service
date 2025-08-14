from typing import List, Optional, Dict, Any
from decimal import Decimal
from pydantic import BaseModel, Field, HttpUrl
from .dtos import ProductDTO, VariantDTO


class ShopifyProductDTO(BaseModel):
    """
    Maps to Shopify's Product API format
    https://shopify.dev/api/admin-rest/2024-01/resources/product
    """
    title: str
    body_html: Optional[str] = None
    vendor: Optional[str] = None
    product_type: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    status: str = "active"
    published_scope: str = "web"
    variants: List[Dict[str, Any]] = Field(default_factory=list)
    options: List[Dict[str, Any]] = Field(default_factory=list)
    images: List[Dict[str, Any]] = Field(default_factory=list)

    @classmethod
    def from_product_dto(cls, product: ProductDTO):
        """Convert from canonical ProductDTO to Shopify format"""
        variants = []
        for variant in product.variants:
            variant_data = {
                "sku": variant.sku,
                "price": str(variant.price),
                "inventory_quantity": variant.inventory_quantity,
                "inventory_management": "shopify",
                "inventory_policy": "continue",
                "fulfillment_service": "manual",
                "requires_shipping": True,
                "taxable": True,
                "barcode": variant.barcode,
            }
            
            # Add option values if they exist
            if variant.option1_value:
                variant_data["option1"] = variant.option1_value
            if variant.option2_value:
                variant_data["option2"] = variant.option2_value
            if variant.option3_value:
                variant_data["option3"] = variant.option3_value
                
            variants.append(variant_data)

        # Build options from product
        options = []
        if product.option1_name:
            options.append({
                "name": product.option1_name,
                "values": list(set(v.option1_value for v in product.variants if v.option1_value))
            })
        if product.option2_name:
            options.append({
                "name": product.option2_name,
                "values": list(set(v.option2_value for v in product.variants if v.option2_value))
            })
        if product.option3_name:
            options.append({
                "name": product.option3_name,
                "values": list(set(v.option3_value for v in product.variants if v.option3_value))
            })

        # Build images
        images = []
        for img in product.images:
            images.append({
                "src": str(img.src),
                "alt": img.alt or product.title,
                "position": img.position or 1
            })

        return cls(
            title=product.title,
            body_html=product.description,
            vendor=product.vendor,
            product_type=product.product_type,
            tags=product.tags or [],
            variants=variants,
            options=options,
            images=images
        )


class EbayInventoryItemDTO(BaseModel):
    """
    Maps to eBay's Inventory API format
    https://developer.ebay.com/api-docs/sell/inventory/resources/inventory_item/methods/createOrReplaceInventoryItem
    """
    sku: str
    availability: dict = Field(default_factory=lambda: {
        "shipToLocationAvailability": {
            "quantity": 0
        }
    })
    condition: str = "NEW"
    product: dict = Field(default_factory=dict)  # Contains aspects and item specifics
    locale: str = "en_US"

    @classmethod
    def from_variant_dto(cls, variant: VariantDTO, product: ProductDTO):
        # Build item specifics from product and variant data
        aspects = {
            "Brand": [product.vendor] if product.vendor else [],
            "Type": [product.product_type] if product.product_type else [],
        }
        
        # Add variant options as aspects if they exist
        if variant.option1_value and product.option1_name:
            aspects[product.option1_name] = [variant.option1_value]
        if variant.option2_value and product.option2_name:
            aspects[product.option2_name] = [variant.option2_value]
        if variant.option3_value and product.option3_name:
            aspects[product.option3_name] = [variant.option3_value]

        return cls(
            sku=variant.sku,
            availability={
                "shipToLocationAvailability": {
                    "quantity": variant.inventory_quantity
                }
            },
            product={
                "title": product.title,
                "description": product.description or "",
                "aspects": aspects,
                "imageUrls": [str(img.src) for img in product.images],
                "brand": product.vendor or "",
                "mpn": variant.sku,  # Manufacturer Part Number
                "upc": [variant.barcode] if variant.barcode else [],
            }
        )


class EbayOfferDTO(BaseModel):
    """
    Maps to eBay's Offer API format
    https://developer.ebay.com/api-docs/sell/inventory/resources/offer/methods/createOffer
    """
    sku: str
    marketplaceId: str = "EBAY_US"
    format: str = "FIXED_PRICE"
    availableQuantity: int
    categoryId: str  # Required - must be looked up via taxonomy API
    listingDescription: str
    listingPolicies: dict
    pricingSummary: dict
    quantityLimitPerBuyer: int = 10

    @classmethod
    def from_variant_dto(cls, variant: VariantDTO, product: ProductDTO, category_id: str):
        return cls(
            sku=variant.sku,
            availableQuantity=variant.inventory_quantity,
            categoryId=category_id,
            listingDescription=product.description or product.title,
            listingPolicies={
                "fulfillmentPolicies": [{
                    "shippingCost": {
                        "value": "0.0",
                        "currency": "USD"
                    }
                }],
                "paymentPolicies": [{
                    "paymentMethods": [{
                        "paymentMethodType": "PAYPAL"
                    }]
                }],
                "returnPolicies": [{
                    "returnPeriod": {
                        "value": 30,
                        "unit": "DAY"
                    }
                }]
            },
            pricingSummary={
                "price": {
                    "value": str(variant.price),
                    "currency": "USD"
                },
                "originalPrice": {
                    "value": str(variant.compare_at_price) if variant.compare_at_price else str(variant.price),
                    "currency": "USD"
                }
            }
        )


class AmazonProductDTO(BaseModel):
    """
    Maps to Amazon's Catalog API format for product creation/update
    https://github.com/amzn/selling-partner-api-docs/blob/main/references/catalog-items-api/catalogItems_2020-12-01.md
    """
    sku: str
    product_type: str  # ASIN type (e.g., "SHOES", "SHIRT")
    title: str
    brand: Optional[str] = None
    description: Optional[str] = None
    bullet_points: List[str] = Field(default_factory=list)
    model_number: Optional[str] = None  # Usually maps to SKU
    product_id: Optional[str] = None  # ASIN if known
    product_id_type: Optional[str] = None  # "ASIN"
    condition: str = "New"
    item_package_quantity: int = 1
    website_display_group: Optional[str] = None  # Product type/category
    standard_product_id: Optional[dict] = None  # UPC/EAN/ISBN
    variation_data: Optional[dict] = None  # For parent-child relationships

    @classmethod
    def from_variant_dto(cls, variant: VariantDTO, product: ProductDTO):
        # Build bullet points from product features
        bullets = []
        if product.vendor:
            bullets.append(f"Brand: {product.vendor}")
        if variant.option1_value and product.option1_name:
            bullets.append(f"{product.option1_name}: {variant.option1_value}")
        if variant.option2_value and product.option2_name:
            bullets.append(f"{product.option2_name}: {variant.option2_value}")
        if variant.option3_value and product.option3_name:
            bullets.append(f"{product.option3_name}: {variant.option3_value}")

        # Build standard product ID if barcode exists
        standard_product_id = None
        if variant.barcode:
            if len(variant.barcode) == 12:
                standard_product_id = {"type": "UPC", "value": variant.barcode}
            elif len(variant.barcode) == 13:
                standard_product_id = {"type": "EAN", "value": variant.barcode}

        return cls(
            sku=variant.sku,
            product_type=product.product_type or "GENERAL",
            title=product.title,
            brand=product.vendor,
            description=product.description,
            bullet_points=bullets,
            model_number=variant.sku,
            website_display_group=product.product_type,
            standard_product_id=standard_product_id,
            variation_data={
                "parentage": "child",  # or "parent" for main product
                "theme": [
                    {"name": product.option1_name, "value": variant.option1_value} if variant.option1_value else None,
                    {"name": product.option2_name, "value": variant.option2_value} if variant.option2_value else None,
                    {"name": product.option3_name, "value": variant.option3_value} if variant.option3_value else None
                ]
            } if any([variant.option1_value, variant.option2_value, variant.option3_value]) else None
        )


class AmazonInventoryDTO(BaseModel):
    """
    Maps to Amazon's Inventory API format
    https://github.com/amzn/selling-partner-api-docs/blob/main/references/inventory-api/inventory_2020-07-01.md
    """
    seller_sku: str
    fulfillment_availability: List[dict] = Field(default_factory=list)
    price: dict
    condition: str = "New"

    @classmethod
    def from_variant_dto(cls, variant: VariantDTO):
        return cls(
            seller_sku=variant.sku,
            fulfillment_availability=[{
                "fulfillment_channel_code": "DEFAULT",
                "quantity": variant.inventory_quantity
            }],
            price={
                "amount": float(variant.price),
                "currency": "USD"
            }
        )


class AmazonPriceDTO(BaseModel):
    """
    Maps to Amazon's Pricing API format
    https://github.com/amzn/selling-partner-api-docs/blob/main/references/pricing-api/pricing_2022-05-01.md
    """
    seller_sku: str
    price: dict

    @classmethod
    def from_variant_dto(cls, variant: VariantDTO):
        return cls(
            seller_sku=variant.sku,
            price={
                "regular": {
                    "amount": float(variant.compare_at_price or variant.price),
                    "currency": "USD"
                },
                "sale": {
                    "amount": float(variant.price),
                    "currency": "USD"
                } if variant.compare_at_price else None
            }
        )
