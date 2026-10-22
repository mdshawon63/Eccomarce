from django.db import models
from shared.models import TimeStampMixin
from accounts.models import Customer
from products.models import Product
from django.core.validators import MaxValueValidator, MinValueValidator

# Create your models here.
class Reviews(TimeStampMixin):
    customer = models.ForeignKey(
        to=Customer,
        on_delete=models.CASCADE,
        related_name='reviewes'
    )
    product = models.ForeignKey(
        to=Product,
        on_delete=models.CASCADE,
        related_name='reviewes'
    )
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(5)]  
    )
    comments = models.TextField()
    
    def __str__(self):
        return f'{self.customer.user.username}-{self.product.product_name}'
