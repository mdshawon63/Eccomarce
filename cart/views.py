from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import Customer
from products.models import ProductVariant
from .models import Cart, CartItem


def get_cart(user):
    customer, _ = Customer.objects.get_or_create(user=user)
    cart, _ = Cart.objects.get_or_create(customer=customer)
    return cart


@login_required
@require_POST
def add_to_cart(request):
    variant = get_object_or_404(
        ProductVariant,
        pk=request.POST.get("variant")
    )

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        messages.error(request, "Please enter a valid quantity.")
        return redirect(
            "products:product_detail",
            slug=variant.product.product_slug
        )

    if quantity < 1:
        messages.error(request, "Quantity must be at least 1.")
        return redirect(
            "products:product_detail",
            slug=variant.product.product_slug
        )

    cart = get_cart(request.user)

    item = CartItem.objects.filter(
        cart=cart,
        variant=variant
    ).first()

    current_quantity = item.quantity if item else 0
    requested_quantity = current_quantity + quantity

    if variant.stock < 1:
        messages.error(request, f"{variant} is out of stock.")
        return redirect(
            "products:product_detail",
            slug=variant.product.product_slug
        )

    if requested_quantity > variant.stock:
        messages.error(
            request,
            f"Only {variant.stock} units of {variant} are available."
        )
        return redirect("cart:cart_detail")

    if item:
        item.quantity = requested_quantity
        item.save(update_fields=["quantity"])
    else:
        CartItem.objects.create(
            cart=cart,
            variant=variant,
            quantity=quantity,
        )

    messages.success(
        request,
        f"{quantity} x {variant} added to your cart."
    )
    return redirect("cart:cart_detail")


@login_required
@require_POST
def update_cart_item(request, item_id):
    cart = get_cart(request.user)

    item = get_object_or_404(
        CartItem,
        pk=item_id,
        cart=cart
    )

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        messages.error(request, "Please enter a valid quantity.")
        return redirect("cart:cart_detail")

    if quantity < 1:
        messages.error(request, "Quantity must be at least 1.")
        return redirect("cart:cart_detail")

    if quantity > item.variant.stock:
        messages.error(
            request,
            f"Only {item.variant.stock} units are available."
        )
        return redirect("cart:cart_detail")

    item.quantity = quantity
    item.save(update_fields=["quantity"])

    messages.success(request, "Cart quantity updated successfully.")
    return redirect("cart:cart_detail")


@login_required
@require_POST
def remove_cart_item(request, item_id):
    cart = get_cart(request.user)

    item = get_object_or_404(
        CartItem,
        pk=item_id,
        cart=cart
    )

    item.delete()

    messages.success(request, "Product removed from your cart.")
    return redirect("cart:cart_detail")


@login_required
def cart_detail(request):
    cart = get_cart(request.user)

    items = (
        cart.cartitem
        .select_related("variant__product")
        .order_by("variant__product__product_name")
    )

    total = sum(item.total_price for item in items)

    return render(
        request,
        "cart/cart_detail.html",
        {
            "items": items,
            "total": total,
        }
    )
