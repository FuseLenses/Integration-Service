"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

def api_root(request):
    return JsonResponse({
        "message": "Integration Service API",
        "version": "1.0.0",
        "endpoints": {
            "admin": "/admin/",
            "api": "/api/",
            "products": "/api/products/",
            "flows": "/api/flows/",
            "mappings": "/api/mappings/",
            "logs": "/api/logs/"
        },
        "documentation": "Check the README.md for API documentation"
    })

@csrf_exempt
def test_products(request):
    """Sample products endpoint for testing (no auth required)"""
    products = [
        {
            "id": 1,
            "title": "Oakley Holbrook",
            "vendor": "Oakley",
            "product_type": "Sunglasses",
            "status": "active",
            "shape_id": "106688",
            "variants": [
                {
                    "id": 1,
                    "sku": "OO9208-0558",
                    "title": "Black",
                    "price": "159.99",
                    "inventory_quantity": 45,
                    "color_code": "bl",
                    "options": {
                        "option1": "Black",
                        "option2": "Standard",
                        "option3": "Prizm"
                    }
                },
                {
                    "id": 2,
                    "sku": "OO9208-0559",
                    "title": "Navy",
                    "price": "159.99",
                    "inventory_quantity": 32,
                    "color_code": "nov",
                    "options": {
                        "option1": "Navy",
                        "option2": "Standard",
                        "option3": "Prizm"
                    }
                },
                {
                    "id": 3,
                    "sku": "OO9208-0560",
                    "title": "Zinc Smoke",
                    "price": "159.99",
                    "inventory_quantity": 28,
                    "color_code": "zsnovp",
                    "options": {
                        "option1": "Zinc Smoke",
                        "option2": "Standard",
                        "option3": "Prizm"
                    }
                },
                {
                    "id": 4,
                    "sku": "OO9208-0561",
                    "title": "Matte Black",
                    "price": "159.99",
                    "inventory_quantity": 38,
                    "color_code": "amongp",
                    "options": {
                        "option1": "Matte Black",
                        "option2": "Standard",
                        "option3": "Prizm"
                    }
                }
            ]
        },
        {
            "id": 2,
            "title": "Oakley Gascan",
            "vendor": "Oakley",
            "product_type": "Sunglasses",
            "status": "active",
            "shape_id": "106689",
            "variants": [
                {
                    "id": 5,
                    "sku": "OO9209-0558",
                    "title": "Black",
                    "price": "149.99",
                    "inventory_quantity": 25,
                    "color_code": "bl",
                    "options": {
                        "option1": "Black",
                        "option2": "Standard",
                        "option3": "Prizm"
                    }
                },
                {
                    "id": 6,
                    "sku": "OO9209-0559",
                    "title": "Navy",
                    "price": "149.99",
                    "inventory_quantity": 18,
                    "color_code": "nov",
                    "options": {
                        "option1": "Navy",
                        "option2": "Standard",
                        "option3": "Prizm"
                    }
                },
                {
                    "id": 7,
                    "sku": "OO9209-0560",
                    "title": "Matte Black",
                    "price": "149.99",
                    "inventory_quantity": 22,
                    "color_code": "amongp",
                    "options": {
                        "option1": "Matte Black",
                        "option2": "Standard",
                        "option3": "Prizm"
                    }
                }
            ]
        },
        {
            "id": 3,
            "title": "Ray-Ban Aviator Classic",
            "vendor": "Ray-Ban",
            "product_type": "Sunglasses",
            "status": "active",
            "shape_id": "106690",
            "variants": [
                {
                    "id": 8,
                    "sku": "RB3025-001",
                    "title": "Gold/Green",
                    "price": "189.99",
                    "inventory_quantity": 30,
                    "color_code": "gg",
                    "options": {
                        "option1": "Gold",
                        "option2": "Green",
                        "option3": "Standard"
                    }
                },
                {
                    "id": 9,
                    "sku": "RB3025-002",
                    "title": "Gold/Brown",
                    "price": "189.99",
                    "inventory_quantity": 25,
                    "color_code": "gb",
                    "options": {
                        "option1": "Gold",
                        "option2": "Brown",
                        "option3": "Standard"
                    }
                },
                {
                    "id": 10,
                    "sku": "RB3025-003",
                    "title": "Silver/Green",
                    "price": "189.99",
                    "inventory_quantity": 20,
                    "color_code": "sg",
                    "options": {
                        "option1": "Silver",
                        "option2": "Green",
                        "option3": "Standard"
                    }
                }
            ]
        },
        {
            "id": 4,
            "title": "Ray-Ban Wayfarer",
            "vendor": "Ray-Ban",
            "product_type": "Sunglasses",
            "status": "active",
            "shape_id": "106691",
            "variants": [
                {
                    "id": 11,
                    "sku": "RB2140-001",
                    "title": "Black",
                    "price": "169.99",
                    "inventory_quantity": 35,
                    "color_code": "bl",
                    "options": {
                        "option1": "Black",
                        "option2": "Standard",
                        "option3": "Classic"
                    }
                },
                {
                    "id": 12,
                    "sku": "RB2140-002",
                    "title": "Tortoise",
                    "price": "169.99",
                    "inventory_quantity": 28,
                    "color_code": "tor",
                    "options": {
                        "option1": "Tortoise",
                        "option2": "Standard",
                        "option3": "Classic"
                    }
                },
                {
                    "id": 13,
                    "sku": "RB2140-003",
                    "title": "Crystal",
                    "price": "179.99",
                    "inventory_quantity": 15,
                    "color_code": "cry",
                    "options": {
                        "option1": "Crystal",
                        "option2": "Standard",
                        "option3": "Classic"
                    }
                }
            ]
        },
        {
            "id": 5,
            "title": "Maui Jim Red Sands",
            "vendor": "Maui Jim",
            "product_type": "Sunglasses",
            "status": "active",
            "shape_id": "106692",
            "variants": [
                {
                    "id": 14,
                    "sku": "MJ429-2M",
                    "title": "Matte Black",
                    "price": "299.99",
                    "inventory_quantity": 12,
                    "color_code": "amongp",
                    "options": {
                        "option1": "Matte Black",
                        "option2": "Standard",
                        "option3": "PolarizedPlus2"
                    }
                },
                {
                    "id": 15,
                    "sku": "MJ429-2M",
                    "title": "Tortoise",
                    "price": "299.99",
                    "inventory_quantity": 8,
                    "color_code": "tor",
                    "options": {
                        "option1": "Tortoise",
                        "option2": "Standard",
                        "option3": "PolarizedPlus2"
                    }
                }
            ]
        }
    ]
    
    return JsonResponse({
        "message": "Sample Products (No Auth Required)",
        "count": len(products),
        "products": products
    })

urlpatterns = [
    path('', api_root, name='api_root'),
    path('test-products/', test_products, name='test_products'),
    path('api/', include('apps.api.urls')),
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
