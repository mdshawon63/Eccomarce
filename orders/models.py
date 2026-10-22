
from django.db import models
from shared.models import TimeStampMixin
from accounts.models import Customer
from products.models import Product, ProductVariant


class Order(TimeStampMixin):
    STATUS_CHOISE = [
        ("pending", "PENDING"),
        ("paid", "PAID"),
        ("shipped", "SHIPPED"),
        ("deliverd", "DELIVERD"),
        ("cancel", "CANCEL"),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    address = models.CharField(max_length=500)
    status = models.CharField(
        choices=STATUS_CHOISE,
        max_length=255,
        default="pending",
    )
    transaction_id = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True,
    )

    @property
    def total_order_ammount(self):
        return sum(item.total_price for item in self.order_items.all())

    def __str__(self):
        return f"Order {self.id} - {self.customer.user.username}"


class OrderItem(TimeStampMixin):
    oder = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="order_items",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="products",
    )
    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    cart_item = models.ForeignKey(
        "cart.CartItem",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    qantity = models.PositiveIntegerField(default=1)

    @property
    def total_price(self):
        return self.qantity * self.unit_price

    def __str__(self):
        return f"{self.product.product_name} x {self.qantity}"
