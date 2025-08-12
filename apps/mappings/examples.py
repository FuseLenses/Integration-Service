"""
Example mapping rules for different channels and scenarios
"""

SHOPIFY_EXAMPLES = [
    {
        'name': 'Basic Product Mapping',
        'entity_type': 'product',
        'channel': 'shopify',
        'priority': 100,
        'match_expr': {},  # Match all products
        'transform': {
            'title': 'title',
            'handle': 'handle',
            'body_html': 'description',
            'vendor': 'vendor',
            'product_type': 'product_type',
            'tags': 'tags',
            'status': 'active',
            'variants': 'variants',
            'options': [
                {'name': 'option1_name'} if 'option1_name' else None,
                {'name': 'option2_name'} if 'option2_name' else None,
                {'name': 'option3_name'} if 'option3_name' else None
            ]
        }
    },
    {
        'name': 'Luxury Brand Mapping',
        'entity_type': 'product',
        'channel': 'shopify',
        'priority': 200,
        'match_expr': {
            'vendor': {
                'in': ['Oakley', 'Ray-Ban', 'Gucci', 'Prada']
            }
        },
        'transform': {
            'title': {
                'concat': ['vendor', 'title']
            },
            'handle': {
                'concat': ['vendor', '-', 'handle']
            },
            'tags': {
                'concat': ['luxury', ',', 'premium', ',', 'tags']
            },
            'status': 'active'
        }
    },
    {
        'name': 'Sale Price Mapping',
        'entity_type': 'variant',
        'channel': 'shopify',
        'priority': 50,
        'match_expr': {
            'compare_at_price': {
                'not': {'eq': None}
            }
        },
        'transform': {
            'compare_at_price': 'compare_at_price',
            'price': 'price'
        }
    }
]

EBAY_EXAMPLES = [
    {
        'name': 'Basic eBay Mapping',
        'entity_type': 'product',
        'channel': 'ebay',
        'priority': 100,
        'match_expr': {},
        'transform': {
            'sku': 'sku',
            'availability': {
                'shipToLocationAvailability': {
                    'quantity': 'inventory_quantity'
                }
            },
            'condition': 'NEW',
            'product': {
                'title': 'title',
                'description': 'description',
                'aspects': {
                    'Brand': ['vendor'],
                    'Type': ['product_type']
                },
                'imageUrls': 'images.src',
                'brand': 'vendor',
                'mpn': 'sku'
            }
        }
    },
    {
        'name': 'Electronics Category Mapping',
        'entity_type': 'product',
        'channel': 'ebay',
        'priority': 150,
        'match_expr': {
            'product_type': {
                'in': ['Electronics', 'Computers', 'Phones']
            }
        },
        'transform': {
            'product': {
                'aspects': {
                    'Brand': ['vendor'],
                    'Type': ['product_type'],
                    'Model': ['sku'],
                    'Condition': ['NEW']
                }
            }
        }
    }
]

AMAZON_EXAMPLES = [
    {
        'name': 'Basic Amazon Mapping',
        'entity_type': 'product',
        'channel': 'amazon',
        'priority': 100,
        'match_expr': {},
        'transform': {
            'sku': 'sku',
            'product_type': 'product_type',
            'title': 'title',
            'brand': 'vendor',
            'description': 'description',
            'bullet_points': [
                'Brand: vendor',
                'Type: product_type'
            ],
            'model_number': 'sku',
            'condition': 'New'
        }
    },
    {
        'name': 'Clothing Variation Mapping',
        'entity_type': 'variant',
        'channel': 'amazon',
        'priority': 200,
        'match_expr': {
            'product_type': {
                'in': ['Shirt', 'Pants', 'Dress', 'Shoes']
            }
        },
        'transform': {
            'variation_data': {
                'parentage': 'child',
                'theme': [
                    {'name': 'option1_name', 'value': 'option1_value'},
                    {'name': 'option2_name', 'value': 'option2_value'},
                    {'name': 'option3_name', 'value': 'option3_value'}
                ]
            }
        }
    }
]

def create_example_rules():
    """
    Create example mapping rules in the database
    """
    from apps.mappings.models import MappingRule
    
    all_examples = SHOPIFY_EXAMPLES + EBAY_EXAMPLES + AMAZON_EXAMPLES
    
    created_rules = []
    for example in all_examples:
        rule, created = MappingRule.objects.get_or_create(
            name=example['name'],
            entity_type=example['entity_type'],
            channel=example['channel'],
            defaults={
                'is_active': True,
                'priority': example['priority'],
                'match_expr': example['match_expr'],
                'transform': example['transform']
            }
        )
        
        if created:
            created_rules.append(rule)
            print(f"Created rule: {rule.name}")
        else:
            print(f"Rule already exists: {rule.name}")
    
    return created_rules
