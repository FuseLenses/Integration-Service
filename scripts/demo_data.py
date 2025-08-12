#!/usr/bin/env python
"""
Demo data script for the integration service
Creates sample products, variants, and mapping rules for testing
"""

import os
import sys
import django
from decimal import Decimal
from datetime import datetime, timedelta

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from apps.catalog.models import Product, Variant, Image, Inventory
from apps.mappings.models import MappingRule, ChannelListing
from apps.mappings.examples import create_example_rules


def create_sample_products():
    """Create sample products with variants"""
    
    # Sample product 1: Sunglasses
    sunglasses = Product.objects.create(
        handle='oakley-sunglasses-aviator',
        title='Oakley Aviator Sunglasses',
        description='Premium polarized aviator sunglasses with UV protection',
        vendor='Oakley',
        product_type='Sunglasses',
        tags='sunglasses,aviator,polarized,oakley',
        status='active',
        option1_name='Size',
        option2_name='Color',
        option3_name='Lens'
    )
    
    # Variants for sunglasses
    variants_data = [
        {
            'sku': 'OAK-AVI-001-M-BLK-STD',
            'option1_value': 'Medium',
            'option2_value': 'Black',
            'option3_value': 'Standard',
            'price': Decimal('199.99'),
            'compare_at_price': Decimal('249.99'),
            'inventory_quantity': 15,
            'barcode': '123456789012',
            'weight': Decimal('0.15'),
            'weight_unit': 'kg'
        },
        {
            'sku': 'OAK-AVI-001-L-BLK-STD',
            'option1_value': 'Large',
            'option2_value': 'Black',
            'option3_value': 'Standard',
            'price': Decimal('199.99'),
            'compare_at_price': Decimal('249.99'),
            'inventory_quantity': 8,
            'barcode': '123456789013',
            'weight': Decimal('0.16'),
            'weight_unit': 'kg'
        },
        {
            'sku': 'OAK-AVI-001-M-BRN-POL',
            'option1_value': 'Medium',
            'option2_value': 'Brown',
            'option3_value': 'Polarized',
            'price': Decimal('249.99'),
            'compare_at_price': Decimal('299.99'),
            'inventory_quantity': 12,
            'barcode': '123456789014',
            'weight': Decimal('0.15'),
            'weight_unit': 'kg'
        }
    ]
    
    for variant_data in variants_data:
        variant = Variant.objects.create(product=sunglasses, **variant_data)
        # Create inventory record
        Inventory.objects.create(
            variant=variant,
            location='default',
            available=variant.inventory_quantity,
            reserved=0,
            committed=0
        )
    
    # Sample product 2: T-Shirt
    tshirt = Product.objects.create(
        handle='rayban-tshirt-classic',
        title='Ray-Ban Classic T-Shirt',
        description='Comfortable cotton t-shirt with Ray-Ban branding',
        vendor='Ray-Ban',
        product_type='Clothing',
        tags='tshirt,cotton,rayban,clothing',
        status='active',
        option1_name='Size',
        'option2_name': 'Color',
        option3_name='Style'
    )
    
    # Variants for t-shirt
    tshirt_variants = [
        {
            'sku': 'RB-TSH-001-S-WHT-CLS',
            'option1_value': 'Small',
            'option2_value': 'White',
            'option3_value': 'Classic',
            'price': Decimal('29.99'),
            'compare_at_price': Decimal('39.99'),
            'inventory_quantity': 25,
            'barcode': '123456789015',
            'weight': Decimal('0.2'),
            'weight_unit': 'kg'
        },
        {
            'sku': 'RB-TSH-001-M-WHT-CLS',
            'option1_value': 'Medium',
            'option2_value': 'White',
            'option3_value': 'Classic',
            'price': Decimal('29.99'),
            'compare_at_price': Decimal('39.99'),
            'inventory_quantity': 30,
            'barcode': '123456789016',
            'weight': Decimal('0.22'),
            'weight_unit': 'kg'
        },
        {
            'sku': 'RB-TSH-001-L-BLK-VNT',
            'option1_value': 'Large',
            'option2_value': 'Black',
            'option3_value': 'Vintage',
            'price': Decimal('34.99'),
            'compare_at_price': Decimal('44.99'),
            'inventory_quantity': 18,
            'barcode': '123456789017',
            'weight': Decimal('0.24'),
            'weight_unit': 'kg'
        }
    ]
    
    for variant_data in tshirt_variants:
        variant = Variant.objects.create(product=tshirt, **variant_data)
        # Create inventory record
        Inventory.objects.create(
            variant=variant,
            location='default',
            available=variant.inventory_quantity,
            reserved=0,
            committed=0
        )
    
    # Sample product 3: Electronics
    headphones = Product.objects.create(
        'handle': 'sony-headphones-wireless',
        'title': 'Sony Wireless Headphones',
        'description': 'High-quality wireless headphones with noise cancellation',
        'vendor': 'Sony',
        'product_type': 'Electronics',
        'tags': 'headphones,wireless,sony,electronics',
        'status': 'active',
        'option1_name': 'Color',
        'option2_name': 'Size',
        'option3_name': None
    )
    
    # Variants for headphones
    headphone_variants = [
        {
            'sku': 'SONY-HP-001-BLK-ONE',
            'option1_value': 'Black',
            'option2_value': 'One Size',
            'option3_value': None,
            'price': Decimal('299.99'),
            'compare_at_price': Decimal('399.99'),
            'inventory_quantity': 10,
            'barcode': '123456789018',
            'weight': Decimal('0.3'),
            'weight_unit': 'kg'
        },
        {
            'sku': 'SONY-HP-001-WHT-ONE',
            'option1_value': 'White',
            'option2_value': 'One Size',
            'option3_value': None,
            'price': Decimal('299.99'),
            'compare_at_price': Decimal('399.99'),
            'inventory_quantity': 8,
            'barcode': '123456789019',
            'weight': Decimal('0.3'),
            'weight_unit': 'kg'
        }
    ]
    
    for variant_data in headphone_variants:
        variant = Variant.objects.create(product=headphones, **variant_data)
        # Create inventory record
        Inventory.objects.create(
            variant=variant,
            location='default',
            available=variant.inventory_quantity,
            reserved=0,
            committed=0
        )
    
    print(f"Created {Product.objects.count()} products with {Variant.objects.count()} variants")
    return [sunglasses, tshirt, headphones]


def create_sample_channel_listings():
    """Create sample channel listings to simulate existing integrations"""
    
    # Get some variants
    variants = Variant.objects.all()[:5]
    
    for i, variant in enumerate(variants):
        # Shopify listing
        ChannelListing.objects.create(
            product_id=variant.product.id,
            variant_id=variant.id,
            channel='shopify',
            remote_id=f'shopify_product_{variant.id}',
            remote_sku=variant.sku,
            status='active',
            last_synced_at=datetime.now() - timedelta(hours=i),
            metadata={'shopify_id': f'gid://shopify/Product/{variant.id}'}
        )
        
        # eBay listing
        ChannelListing.objects.create(
            product_id=variant.product.id,
            variant_id=variant.id,
            channel='ebay',
            remote_id=f'ebay_item_{variant.id}',
            remote_sku=variant.sku,
            status='active',
            last_synced_at=datetime.now() - timedelta(hours=i+1),
            metadata={'ebay_item_id': f'ebay_item_{variant.id}'}
        )
        
        # Amazon listing
        ChannelListing.objects.create(
            product_id=variant.product.id,
            variant_id=variant.id,
            channel='amazon',
            remote_id=f'amazon_asin_{variant.id}',
            remote_sku=variant.sku,
            status='active',
            last_synced_at=datetime.now() - timedelta(hours=i+2),
            metadata={'amazon_asin': f'B0{variant.id:08d}'}
        )
    
    print(f"Created {ChannelListing.objects.count()} channel listings")


def create_sample_flow_runs():
    """Create sample flow runs to demonstrate the system"""
    from apps.flows.models import FlowRun, FlowStep, IntegrationLog
    
    # Create a successful flow run
    successful_run = FlowRun.objects.create(
        entity_type='product',
        channel='shopify',
        status='SUCCESS',
        started_at=datetime.now() - timedelta(minutes=30),
        finished_at=datetime.now() - timedelta(minutes=29),
        duration_ms=60000,
        dedupe_key='demo_successful_run_1',
        trigger={'source': 'manual', 'user_id': 1}
    )
    
    # Add steps
    steps = [
        ('fetch_product', 'SUCCESS', 'Fetched product data from database'),
        ('apply_mappings', 'SUCCESS', 'Applied mapping rules'),
        ('create_shopify_product', 'SUCCESS', 'Created product in Shopify'),
        ('update_inventory', 'SUCCESS', 'Updated inventory levels')
    ]
    
    for i, (name, status, note) in enumerate(steps):
        step = FlowStep.objects.create(
            flow_run=successful_run,
            name=name,
            status=status,
            attempt=1,
            started_at=successful_run.started_at + timedelta(seconds=i*15),
            finished_at=successful_run.started_at + timedelta(seconds=(i+1)*15),
            duration_ms=15000,
            note=note
        )
        
        # Add integration logs
        IntegrationLog.objects.create(
            flow_run=successful_run,
            step=name,
            direction='OUT',
            channel='shopify',
            endpoint='POST /admin/api/2024-01/products.json',
            status='success',
            http_code=201,
            attempt=1,
            duration_ms=1200,
            dedupe_key=f'shopify_create_{successful_run.id}_{i}',
            message='Product created successfully',
            request_json={'title': 'Sample Product'},
            response_json={'product': {'id': 12345}}
        )
    
    # Create a failed flow run
    failed_run = FlowRun.objects.create(
        entity_type='product',
        channel='ebay',
        status='ERROR',
        started_at=datetime.now() - timedelta(minutes=15),
        finished_at=datetime.now() - timedelta(minutes=14),
        duration_ms=30000,
        dedupe_key='demo_failed_run_1',
        trigger={'source': 'webhook', 'topic': 'product_updated'}
    )
    
    FlowStep.objects.create(
        flow_run=failed_run,
        name='fetch_product',
        status='SUCCESS',
        attempt=1,
        started_at=failed_run.started_at,
        finished_at=failed_run.started_at + timedelta(seconds=5),
        duration_ms=5000,
        note='Fetched product data'
    )
    
    FlowStep.objects.create(
        flow_run=failed_run,
        name='create_ebay_listing',
        status='ERROR',
        attempt=3,
        started_at=failed_run.started_at + timedelta(seconds=10),
        finished_at=failed_run.finished_at,
        duration_ms=20000,
        note='Failed to create eBay listing: Invalid category ID'
    )
    
    print(f"Created {FlowRun.objects.count()} flow runs with {FlowStep.objects.count()} steps")


def main():
    """Main function to create all demo data"""
    print("Creating demo data for integration service...")
    
    # Create mapping rules
    print("\n1. Creating mapping rules...")
    create_example_rules()
    
    # Create sample products
    print("\n2. Creating sample products...")
    create_sample_products()
    
    # Create channel listings
    print("\n3. Creating channel listings...")
    create_sample_channel_listings()
    
    # Create flow runs
    print("\n4. Creating sample flow runs...")
    create_sample_flow_runs()
    
    print("\n✅ Demo data creation complete!")
    print("\nYou can now:")
    print("- Visit http://localhost:8001/api/ to see the API")
    print("- Check http://localhost:8001/api/products/ for sample products")
    print("- Test mappings at http://localhost:8001/api/mappings/test/")
    print("- View flow runs at http://localhost:8001/api/flows/")


if __name__ == '__main__':
    main()
