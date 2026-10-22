
from django.db import models
from accounts.models import Customer
from products.models import ProductVariant
from shared.models import TimeStampMixin


class Cart(TimeStampMixin):
    customer = models.OneToOneField(
        to=Customer,
        on_delete=models.CASCADE,
        related_name="cart"
    )

    @property
    def total_cart_price(self):
        return sum(item.total_price for item in self.cartitem.all())

    def __str__(self):
        return f"{self.customer.user.username}-{self.create_at}"


class CartItem(TimeStampMixin):
    cart = models.ForeignKey(
        to=Cart,
        on_delete=models.CASCADE,
        related_name="cartitem"
    )
    variant = models.ForeignKey(
        to=ProductVariant,
        on_delete=models.CASCADE,
        related_name="cardvariant"
    )
    quantity = models.PositiveIntegerField(default=0)

    @property
    def total_price(self):
        return self.quantity * self.variant.price

    def __str__(self):
        return f"{self.cart.customer.user.username}-{self.variant}-{self.create_at}"
