from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, HttpUrl, Field


class ImageDTO(BaseModel):
    src: HttpUrl
    position: int = 1
    alt: Optional[str] = None
    variant_id: Optional[int] = None

    @classmethod
    def from_model(cls, image):
        return cls(
            src=image.src,
            position=image.position,
            alt=image.alt,
            variant_id=image.variant_id if image.variant else None
        )


class VariantDTO(BaseModel):
    id: Optional[int] = None
    product_id: int
    sku: str
    option1_value: Optional[str] = None
    option2_value: Optional[str] = None
    option3_value: Optional[str] = None
    price: Decimal
    compare_at_price: Optional[Decimal] = None
    inventory_quantity: int = 0
    image_src: Optional[HttpUrl] = None
    variant_image: Optional[HttpUrl] = None
    barcode: Optional[str] = None
    weight: Optional[Decimal] = None
    weight_unit: str = 'kg'

    @classmethod
    def from_model(cls, variant):
        return cls(
            id=variant.id,
            product_id=variant.product_id,
            sku=variant.sku,
            option1_value=variant.option1_value,
            option2_value=variant.option2_value,
            option3_value=variant.option3_value,
            price=variant.price,
            compare_at_price=variant.compare_at_price,
            inventory_quantity=variant.inventory_quantity,
            image_src=variant.image_src,
            variant_image=variant.variant_image,
            barcode=variant.barcode,
            weight=variant.weight,
            weight_unit=variant.weight_unit
        )


class ProductDTO(BaseModel):
    id: Optional[int] = None
    handle: str
    title: str
    description: Optional[str] = None
    vendor: Optional[str] = None
    product_type: Optional[str] = None
    tags: Optional[str] = None
    status: str = 'active'
    option1_name: Optional[str] = None
    option2_name: Optional[str] = None
    option3_name: Optional[str] = None
    variants: List[VariantDTO] = Field(default_factory=list)
    images: List[ImageDTO] = Field(default_factory=list)

    @classmethod
    def from_model(cls, product):
        return cls(
            id=product.id,
            handle=product.handle,
            title=product.title,
            description=product.description,
            vendor=product.vendor,
            product_type=product.product_type,
            tags=product.tags,
            status=product.status,
            option1_name=product.option1_name,
            option2_name=product.option2_name,
            option3_name=product.option3_name,
            variants=[VariantDTO.from_model(v) for v in product.variants.all()],
            images=[ImageDTO.from_model(i) for i in product.images.all()]
        )


class InventoryDTO(BaseModel):
    variant_id: int
    location: str = 'default'
    available: int = 0
    reserved: int = 0
    committed: int = 0

    @property
    def quantity(self) -> int:
        return self.available - self.reserved - self.committed

    @classmethod
    def from_model(cls, inventory):
        return cls(
            variant_id=inventory.variant_id,
            location=inventory.location,
            available=inventory.available,
            reserved=inventory.reserved,
            committed=inventory.committed
        )


# Channel-specific DTOs for transformed data

class ShopifyProductDTO(BaseModel):
    handle: str
    title: str
    body_html: Optional[str] = None
    vendor: Optional[str] = None
    product_type: Optional[str] = None
    tags: Optional[str] = None
    status: str = 'active'
    variants: List[dict] = Field(default_factory=list)
    options: List[dict] = Field(default_factory=list)
    images: List[dict] = Field(default_factory=list)
    metafields: List[dict] = Field(default_factory=list)

    @classmethod
    def from_product_dto(cls, product: ProductDTO):
        # Convert our canonical DTO to Shopify format
        options = []
        if product.option1_name:
            options.append({"name": product.option1_name})
        if product.option2_name:
            options.append({"name": product.option2_name})
        if product.option3_name:
            options.append({"name": product.option3_name})

        return cls(
            handle=product.handle,
            title=product.title,
            body_html=product.description,
            vendor=product.vendor,
            product_type=product.product_type,
            tags=product.tags,
            status=product.status,
            options=options,
            variants=[{
                "sku": v.sku,
                "price": str(v.price),
                "compare_at_price": str(v.compare_at_price) if v.compare_at_price else None,
                "option1": v.option1_value,
                "option2": v.option2_value,
                "option3": v.option3_value,
                "barcode": v.barcode,
                "weight": float(v.weight) if v.weight else None,
                "weight_unit": v.weight_unit,
                "inventory_quantity": v.inventory_quantity,
            } for v in product.variants],
            images=[{
                "src": str(i.src),
                "position": i.position,
                "alt": i.alt,
                "variant_ids": [i.variant_id] if i.variant_id else []
            } for i in product.images]
        )
