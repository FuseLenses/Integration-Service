from django.db import models


class Product(models.Model):
    handle = models.CharField(max_length=255, unique=True)  # URL-friendly unique identifier
    title = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)  # Maps to Body (HTML) in Shopify
    vendor = models.CharField(max_length=255, null=True, blank=True)
    product_type = models.CharField(max_length=255, null=True, blank=True)
    tags = models.CharField(max_length=500, null=True, blank=True)
    status = models.CharField(max_length=20, default='active')  # active, draft, archived
    option1_name = models.CharField(max_length=100, null=True, blank=True)  # e.g., "Size"
    option2_name = models.CharField(max_length=100, null=True, blank=True)  # e.g., "Color"
    option3_name = models.CharField(max_length=100, null=True, blank=True)  # e.g., "Material"
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False  # Tells Django this is an existing table
        db_table = 'products'  # Your actual table name
        indexes = [
            models.Index(fields=['handle']),
            models.Index(fields=['status']),
            models.Index(fields=['updated_at']),
        ]

    def __str__(self):
        return self.title


class Variant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    sku = models.CharField(max_length=100, unique=True)
    option1_value = models.CharField(max_length=100, null=True, blank=True)  # e.g., "Small"
    option2_value = models.CharField(max_length=100, null=True, blank=True)  # e.g., "Blue"
    option3_value = models.CharField(max_length=100, null=True, blank=True)  # e.g., "Cotton"
    price = models.DecimalField(max_digits=10, decimal_places=2)
    compare_at_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    inventory_quantity = models.IntegerField(default=0)
    image_src = models.URLField(max_length=2000, null=True, blank=True)
    variant_image = models.URLField(max_length=2000, null=True, blank=True)
    barcode = models.CharField(max_length=100, null=True, blank=True)  # UPC, ISBN, etc.
    weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    weight_unit = models.CharField(max_length=10, default='kg')  # kg, g, lb, oz
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False  # Tells Django this is an existing table
        db_table = 'variants'  # Your actual table name
        indexes = [
            models.Index(fields=['sku']),
            models.Index(fields=['product']),
            models.Index(fields=['updated_at']),
        ]

    def __str__(self):
        return f"{self.product.title} - {self.sku}"

    @property
    def title(self):
        """Generate variant title from option values"""
        options = []
        if self.option1_value:
            options.append(self.option1_value)
        if self.option2_value:
            options.append(self.option2_value)
        if self.option3_value:
            options.append(self.option3_value)
        return ' / '.join(options) if options else 'Default Title'


class Image(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    variant = models.ForeignKey(Variant, on_delete=models.SET_NULL, null=True, related_name='variant_images')
    src = models.URLField(max_length=2000)
    position = models.IntegerField(default=1)
    alt = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False  # Tells Django this is an existing table
        db_table = 'product_images'  # Your actual table name
        ordering = ['position', 'id']
        indexes = [
            models.Index(fields=['product']),
            models.Index(fields=['variant']),
        ]

    def __str__(self):
        return f"Image for {self.product.title}"


class Inventory(models.Model):
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE, related_name='inventory_items')
    location = models.CharField(max_length=100, default='default')
    available = models.IntegerField(default=0)
    reserved = models.IntegerField(default=0)
    committed = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False  # Tells Django this is an existing table
        db_table = 'inventory'  # Your actual table name
        unique_together = [('variant', 'location')]
        indexes = [
            models.Index(fields=['variant', 'location']),
            models.Index(fields=['updated_at']),
        ]

    def __str__(self):
        return f"Inventory for {self.variant.sku} at {self.location}"

    @property
    def quantity(self):
        """Total available quantity"""
        return self.available - self.reserved - self.committed
