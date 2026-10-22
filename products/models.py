
from django.db import models
from django.utils.text import slugify
from shared.models import TimeStampMixin


class ProductCategory(TimeStampMixin):
    category_name = models.CharField(max_length=255)
    category_slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
        null=True
    )

    def save(self, *args, **kwargs):
        if not self.category_slug:
            self.category_slug = slugify(self.category_name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.category_name


class Product(TimeStampMixin):
    product_name = models.CharField(max_length=255)
    product_slug = models.SlugField(
        max_length=255,
        unique=True,
        blank=True,
        null=True
    )
    product_category = models.ForeignKey(
        ProductCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="product"
    )
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    def save(self, *args, **kwargs):
        if not self.product_slug:
            self.product_slug = slugify(self.product_name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.product_name


class ProductVariant(TimeStampMixin):
    Variant_name = models.CharField(max_length=255)
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    stock = models.PositiveIntegerField(default=0)
    color = models.CharField(max_length=50)

    def __str__(self):
        return self.Variant_name


class ProductImage(TimeStampMixin):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images"
    )
    product_image = models.ImageField(upload_to="product")

    def __str__(self):
        return str(self.product)
