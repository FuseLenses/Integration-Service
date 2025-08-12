from typing import Optional, Dict, Any, List
import json
from django.conf import settings
from sp_api.api import Catalog, Inventory, Pricing
from sp_api.base import SellingApiException, Marketplaces
from apps.channels.base import BaseChannelService
from apps.catalog.channel_dtos import AmazonProductDTO, AmazonInventoryDTO, AmazonPriceDTO
from apps.flows.models import FlowRun


class AmazonService(BaseChannelService):
    """
    Modern Amazon service using Selling Partner API
    https://github.com/saleweaver/python-amazon-sp-api
    """
    
    def __init__(
        self,
        refresh_token: Optional[str] = None,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        aws_access_key: Optional[str] = None,
        aws_secret_key: Optional[str] = None,
        marketplace_id: Optional[str] = None,
        environment: Optional[str] = None,
        flow_run: Optional[FlowRun] = None
    ):
        super().__init__(flow_run)
        
        self.refresh_token = refresh_token or settings.AMAZON_REFRESH_TOKEN
        self.client_id = client_id or settings.AMAZON_CLIENT_ID
        self.client_secret = client_secret or settings.AMAZON_CLIENT_SECRET
        self.aws_access_key = aws_access_key or settings.AMAZON_AWS_ACCESS_KEY
        self.aws_secret_key = aws_secret_key or settings.AMAZON_AWS_SECRET_KEY
        self.marketplace_id = marketplace_id or settings.AMAZON_MARKETPLACE_ID
        self.environment = environment or settings.AMAZON_ENVIRONMENT
        
        # Common credentials for SP-API
        self.credentials = {
            'refresh_token': self.refresh_token,
            'lwa_app_id': self.client_id,
            'lwa_client_secret': self.client_secret,
            'aws_access_key': self.aws_access_key,
            'aws_secret_key': self.aws_secret_key,
            'role_arn': None,  # Only needed for grantless operations
        }
        
        # Set marketplace based on environment
        self.marketplace = (
            Marketplaces.US 
            if self.environment == 'PRODUCTION' 
            else Marketplaces.US_SANDBOX
        )

    @property
    def channel_name(self) -> str:
        return "amazon"

    async def create_or_update_product(self, product: AmazonProductDTO) -> Dict[str, Any]:
        """
        Create or update a product using the Catalog API
        
        Args:
            product: AmazonProductDTO instance
            
        Returns:
            Created/updated product data
        """
        try:
            catalog_api = Catalog(
                credentials=self.credentials,
                marketplace=self.marketplace
            )
            
            response = catalog_api.put_item(
                body=product.dict(exclude_none=True)
            )
            
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="create_or_update_product",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Catalog.put_item",
                    status="success",
                    request_json=product.dict(),
                    response_json=response.payload,
                    dedupe_key=f"amazon:catalog:put_item:{product.sku}"
                )
            
            return response.payload
            
        except SellingApiException as e:
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="create_or_update_product",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Catalog.put_item",
                    status="error",
                    request_json=product.dict(),
                    response_json=e.payload if hasattr(e, 'payload') else None,
                    message=str(e),
                    dedupe_key=f"amazon:catalog:put_item:{product.sku}"
                )
            raise

    async def update_inventory(self, inventory: AmazonInventoryDTO) -> Dict[str, Any]:
        """
        Update inventory levels using the Inventory API
        
        Args:
            inventory: AmazonInventoryDTO instance
            
        Returns:
            Updated inventory data
        """
        try:
            inventory_api = Inventory(
                credentials=self.credentials,
                marketplace=self.marketplace
            )
            
            response = inventory_api.submit_inventory_update(
                body={
                    'inventory': {
                        inventory.seller_sku: inventory.dict(exclude={'seller_sku'})
                    }
                }
            )
            
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="update_inventory",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Inventory.submit_inventory_update",
                    status="success",
                    request_json=inventory.dict(),
                    response_json=response.payload,
                    dedupe_key=f"amazon:inventory:update:{inventory.seller_sku}"
                )
            
            return response.payload
            
        except SellingApiException as e:
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="update_inventory",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Inventory.submit_inventory_update",
                    status="error",
                    request_json=inventory.dict(),
                    response_json=e.payload if hasattr(e, 'payload') else None,
                    message=str(e),
                    dedupe_key=f"amazon:inventory:update:{inventory.seller_sku}"
                )
            raise

    async def update_pricing(self, price: AmazonPriceDTO) -> Dict[str, Any]:
        """
        Update product pricing using the Pricing API
        
        Args:
            price: AmazonPriceDTO instance
            
        Returns:
            Updated pricing data
        """
        try:
            pricing_api = Pricing(
                credentials=self.credentials,
                marketplace=self.marketplace
            )
            
            response = pricing_api.submit_price(
                body={
                    'prices': [price.dict(exclude_none=True)]
                }
            )
            
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="update_pricing",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Pricing.submit_price",
                    status="success",
                    request_json=price.dict(),
                    response_json=response.payload,
                    dedupe_key=f"amazon:pricing:update:{price.seller_sku}"
                )
            
            return response.payload
            
        except SellingApiException as e:
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="update_pricing",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Pricing.submit_price",
                    status="error",
                    request_json=price.dict(),
                    response_json=e.payload if hasattr(e, 'payload') else None,
                    message=str(e),
                    dedupe_key=f"amazon:pricing:update:{price.seller_sku}"
                )
            raise

    async def get_product(self, sku: str) -> Optional[Dict[str, Any]]:
        """
        Get product data by SKU
        
        Args:
            sku: Product SKU to look up
            
        Returns:
            Product data if found, None if not found
        """
        try:
            catalog_api = Catalog(
                credentials=self.credentials,
                marketplace=self.marketplace
            )
            
            response = catalog_api.get_item(
                seller_sku=sku
            )
            
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="get_product",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Catalog.get_item",
                    status="success",
                    request_json={"sku": sku},
                    response_json=response.payload,
                    dedupe_key=f"amazon:catalog:get_item:{sku}"
                )
            
            return response.payload
            
        except SellingApiException as e:
            if "not found" in str(e).lower():
                return None
            
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="get_product",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Catalog.get_item",
                    status="error",
                    request_json={"sku": sku},
                    response_json=e.payload if hasattr(e, 'payload') else None,
                    message=str(e),
                    dedupe_key=f"amazon:catalog:get_item:{sku}"
                )
            raise

    async def delete_product(self, sku: str) -> None:
        """
        Delete a product by SKU
        
        Args:
            sku: Product SKU to delete
        """
        try:
            catalog_api = Catalog(
                credentials=self.credentials,
                marketplace=self.marketplace
            )
            
            response = catalog_api.delete_item(
                seller_sku=sku
            )
            
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="delete_product",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Catalog.delete_item",
                    status="success",
                    request_json={"sku": sku},
                    response_json=response.payload,
                    dedupe_key=f"amazon:catalog:delete_item:{sku}"
                )
            
        except SellingApiException as e:
            if self.flow_run:
                IntegrationLog.record(
                    flow_run=self.flow_run,
                    step="delete_product",
                    direction=IntegrationLog.OUT,
                    channel=self.channel_name,
                    endpoint="Catalog.delete_item",
                    status="error",
                    request_json={"sku": sku},
                    response_json=e.payload if hasattr(e, 'payload') else None,
                    message=str(e),
                    dedupe_key=f"amazon:catalog:delete_item:{sku}"
                )
            raise
