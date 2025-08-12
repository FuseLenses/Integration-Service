from typing import Optional, List, Dict, Any
from urllib.parse import urljoin
import json
from django.conf import settings
from apps.channels.base import BaseChannelService
from apps.catalog.channel_dtos import ShopifyProductDTO
from apps.flows.models import FlowRun


class ShopifyService(BaseChannelService):
    """
    Modern Shopify service using GraphQL API where possible, falling back to REST
    for simpler operations or when GraphQL isn't available
    """
    
    def __init__(
        self,
        shop_name: Optional[str] = None,
        access_token: Optional[str] = None,
        api_version: Optional[str] = None,
        flow_run: Optional[FlowRun] = None
    ):
        super().__init__(flow_run)
        
        self.shop_name = shop_name or settings.SHOPIFY_SHOP_NAME
        self.access_token = access_token or settings.SHOPIFY_ACCESS_TOKEN
        self.api_version = api_version or settings.SHOPIFY_API_VERSION
        
        # Set up base URLs
        self.shop_url = f"https://{self.shop_name}.myshopify.com"
        self.admin_url = f"{self.shop_url}/admin/api/{self.api_version}"
        
        # Add auth headers
        self.client.headers.update({
            "X-Shopify-Access-Token": self.access_token,
            "Content-Type": "application/json",
        })

    @property
    def channel_name(self) -> str:
        return "shopify"

    async def create_product(self, product: ShopifyProductDTO) -> Dict[str, Any]:
        """
        Create a new product using GraphQL API
        
        Args:
            product: ShopifyProductDTO instance
            
        Returns:
            Created product data including IDs
        """
        # GraphQL mutation for product creation
        mutation = """
        mutation productCreate($input: ProductInput!) {
          productCreate(input: $input) {
            product {
              id
              handle
              variants(first: 250) {
                edges {
                  node {
                    id
                    sku
                  }
                }
              }
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "input": {
                "title": product.title,
                "handle": product.handle,
                "descriptionHtml": product.body_html,
                "vendor": product.vendor,
                "productType": product.product_type,
                "tags": product.tags.split(",") if product.tags else [],
                "variants": product.variants,
                "options": product.options,
                "status": product.status.upper(),
            }
        }
        
        response = await self._request(
            "POST",
            f"{self.admin_url}/graphql.json",
            data={"query": mutation, "variables": variables},
            step="create_product"
        )
        
        data = response.json()
        if data.get("data", {}).get("productCreate", {}).get("userErrors"):
            errors = data["data"]["productCreate"]["userErrors"]
            raise ValueError(f"Failed to create product: {json.dumps(errors)}")
            
        return data["data"]["productCreate"]["product"]

    async def update_product(self, product_id: str, product: ShopifyProductDTO) -> Dict[str, Any]:
        """
        Update an existing product using GraphQL API
        
        Args:
            product_id: Shopify product ID (gid://shopify/Product/...)
            product: ShopifyProductDTO instance
            
        Returns:
            Updated product data
        """
        mutation = """
        mutation productUpdate($input: ProductInput!) {
          productUpdate(input: $input) {
            product {
              id
              handle
              variants(first: 250) {
                edges {
                  node {
                    id
                    sku
                  }
                }
              }
            }
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "input": {
                "id": product_id,
                "title": product.title,
                "handle": product.handle,
                "descriptionHtml": product.body_html,
                "vendor": product.vendor,
                "productType": product.product_type,
                "tags": product.tags.split(",") if product.tags else [],
                "variants": product.variants,
                "options": product.options,
                "status": product.status.upper(),
            }
        }
        
        response = await self._request(
            "POST", 
            f"{self.admin_url}/graphql.json",
            data={"query": mutation, "variables": variables},
            step="update_product"
        )
        
        data = response.json()
        if data.get("data", {}).get("productUpdate", {}).get("userErrors"):
            errors = data["data"]["productUpdate"]["userErrors"]
            raise ValueError(f"Failed to update product: {json.dumps(errors)}")
            
        return data["data"]["productUpdate"]["product"]

    async def update_inventory(self, inventory_item_id: str, available: int) -> Dict[str, Any]:
        """
        Update inventory levels using REST API (simpler than GraphQL for this operation)
        
        Args:
            inventory_item_id: Shopify inventory item ID
            available: Available quantity
            
        Returns:
            Updated inventory data
        """
        # First get the location ID
        locations = await self._request(
            "GET",
            f"{self.admin_url}/locations.json",
            step="get_locations"
        )
        
        location_id = locations.json()["locations"][0]["id"]
        
        # Then set inventory
        response = await self._request(
            "POST",
            f"{self.admin_url}/inventory_levels/set.json",
            data={
                "location_id": location_id,
                "inventory_item_id": inventory_item_id,
                "available": available
            },
            step="update_inventory"
        )
        
        return response.json()

    async def get_product_by_sku(self, sku: str) -> Optional[Dict[str, Any]]:
        """
        Find a product by SKU using GraphQL API
        
        Args:
            sku: Product SKU to search for
            
        Returns:
            Product data if found, None otherwise
        """
        query = """
        query getProductBySku($query: String!) {
          products(first: 1, query: $query) {
            edges {
              node {
                id
                handle
                variants(first: 250) {
                  edges {
                    node {
                      id
                      sku
                      inventoryItem {
                        id
                      }
                    }
                  }
                }
              }
            }
          }
        }
        """
        
        variables = {
            "query": f"sku:{sku}"
        }
        
        response = await self._request(
            "POST",
            f"{self.admin_url}/graphql.json",
            data={"query": query, "variables": variables},
            step="get_product_by_sku"
        )
        
        data = response.json()
        products = data.get("data", {}).get("products", {}).get("edges", [])
        
        return products[0]["node"] if products else None

    async def delete_product(self, product_id: str) -> None:
        """
        Delete a product using GraphQL API
        
        Args:
            product_id: Shopify product ID to delete
        """
        mutation = """
        mutation productDelete($input: ProductDeleteInput!) {
          productDelete(input: $input) {
            deletedProductId
            userErrors {
              field
              message
            }
          }
        }
        """
        
        variables = {
            "input": {
                "id": product_id
            }
        }
        
        response = await self._request(
            "POST",
            f"{self.admin_url}/graphql.json",
            data={"query": mutation, "variables": variables},
            step="delete_product"
        )
        
        data = response.json()
        if data.get("data", {}).get("productDelete", {}).get("userErrors"):
            errors = data["data"]["productDelete"]["userErrors"]
            raise ValueError(f"Failed to delete product: {json.dumps(errors)}")
