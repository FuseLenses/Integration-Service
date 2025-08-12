from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import json
from django.conf import settings
from apps.channels.base import BaseChannelService
from apps.catalog.channel_dtos import EbayInventoryItemDTO, EbayOfferDTO
from apps.flows.models import FlowRun


class EbayService(BaseChannelService):
    """
    Modern eBay service using the Sell API
    https://developer.ebay.com/api-docs/sell/inventory/static/overview.html
    """
    
    def __init__(
        self,
        app_id: Optional[str] = None,
        cert_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        refresh_token: Optional[str] = None,
        sandbox: Optional[bool] = None,
        flow_run: Optional[FlowRun] = None
    ):
        super().__init__(flow_run)
        
        self.app_id = app_id or settings.EBAY_APP_ID
        self.cert_id = cert_id or settings.EBAY_CERT_ID
        self.client_secret = client_secret or settings.EBAY_CLIENT_SECRET
        self.refresh_token = refresh_token or settings.EBAY_REFRESH_TOKEN
        self.sandbox = sandbox if sandbox is not None else settings.EBAY_SANDBOX_MODE
        
        # Set up base URLs based on environment
        self.base_url = "https://api.sandbox.ebay.com" if self.sandbox else "https://api.ebay.com"
        self.auth_url = "https://api.sandbox.ebay.com/identity/v1/oauth2/token" if self.sandbox else "https://api.ebay.com/identity/v1/oauth2/token"
        
        self._access_token = None
        self._token_expires_at = None

    @property
    def channel_name(self) -> str:
        return "ebay"

    async def _ensure_token(self) -> None:
        """Ensure we have a valid access token"""
        if not self._access_token or not self._token_expires_at or datetime.now() >= self._token_expires_at:
            response = await self._request(
                "POST",
                self.auth_url,
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": self.refresh_token,
                    "scope": "https://api.ebay.com/oauth/api_scope"
                },
                headers={
                    "Content-Type": "application/x-www-form-urlencoded",
                    "Authorization": f"Basic {self.app_id}:{self.client_secret}"
                },
                step="refresh_token"
            )
            
            data = response.json()
            self._access_token = data["access_token"]
            self._token_expires_at = datetime.now() + timedelta(seconds=data["expires_in"] - 300)  # Refresh 5 mins early
            
            # Update auth header for future requests
            self.client.headers["Authorization"] = f"Bearer {self._access_token}"

    async def create_inventory_item(self, item: EbayInventoryItemDTO) -> Dict[str, Any]:
        """
        Create or update an inventory item
        
        Args:
            item: EbayInventoryItemDTO instance
            
        Returns:
            Created/updated inventory item data
        """
        await self._ensure_token()
        
        response = await self._request(
            "PUT",
            f"{self.base_url}/sell/inventory/v1/inventory_item/{item.sku}",
            data=item.dict(exclude_none=True),
            step="create_inventory_item"
        )
        
        return response.json()

    async def create_offer(self, offer: EbayOfferDTO) -> Dict[str, Any]:
        """
        Create an offer for an inventory item
        
        Args:
            offer: EbayOfferDTO instance
            
        Returns:
            Created offer data including offer ID
        """
        await self._ensure_token()
        
        response = await self._request(
            "POST",
            f"{self.base_url}/sell/inventory/v1/offer",
            data=offer.dict(exclude_none=True),
            step="create_offer"
        )
        
        return response.json()

    async def publish_offer(self, offer_id: str) -> Dict[str, Any]:
        """
        Publish an offer to make it live on eBay
        
        Args:
            offer_id: eBay offer ID to publish
            
        Returns:
            Published listing data
        """
        await self._ensure_token()
        
        response = await self._request(
            "POST",
            f"{self.base_url}/sell/inventory/v1/offer/{offer_id}/publish",
            step="publish_offer"
        )
        
        return response.json()

    async def update_inventory_levels(self, sku: str, quantity: int) -> Dict[str, Any]:
        """
        Update inventory levels for a SKU
        
        Args:
            sku: Product SKU
            quantity: New available quantity
            
        Returns:
            Updated inventory data
        """
        await self._ensure_token()
        
        response = await self._request(
            "POST",
            f"{self.base_url}/sell/inventory/v1/inventory_item/{sku}/availability/update",
            data={
                "shipToLocationAvailability": {
                    "quantity": quantity
                }
            },
            step="update_inventory"
        )
        
        return response.json()

    async def get_inventory_item(self, sku: str) -> Optional[Dict[str, Any]]:
        """
        Get inventory item by SKU
        
        Args:
            sku: Product SKU to look up
            
        Returns:
            Inventory item data if found, None if not found
        """
        await self._ensure_token()
        
        try:
            response = await self._request(
                "GET",
                f"{self.base_url}/sell/inventory/v1/inventory_item/{sku}",
                step="get_inventory_item"
            )
            return response.json()
        except Exception as e:
            if "not found" in str(e).lower():
                return None
            raise

    async def get_offers(self, sku: str) -> List[Dict[str, Any]]:
        """
        Get all offers for a SKU
        
        Args:
            sku: Product SKU to look up offers for
            
        Returns:
            List of offer data
        """
        await self._ensure_token()
        
        response = await self._request(
            "GET",
            f"{self.base_url}/sell/inventory/v1/offer",
            params={"sku": sku},
            step="get_offers"
        )
        
        return response.json().get("offers", [])

    async def delete_inventory_item(self, sku: str) -> None:
        """
        Delete an inventory item and all its offers
        
        Args:
            sku: SKU to delete
        """
        await self._ensure_token()
        
        # First delete all offers
        offers = await self.get_offers(sku)
        for offer in offers:
            await self._request(
                "DELETE",
                f"{self.base_url}/sell/inventory/v1/offer/{offer['offerId']}",
                step="delete_offer"
            )
        
        # Then delete inventory item
        await self._request(
            "DELETE",
            f"{self.base_url}/sell/inventory/v1/inventory_item/{sku}",
            step="delete_inventory_item"
        )
