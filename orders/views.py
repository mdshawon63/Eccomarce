
import uuid
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse

import requests

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from accounts.models import Customer
from cart.models import Cart, CartItem
from orders.models import Order, OrderItem
from products.models import ProductVariant


SSLCOMMERZ_INIT_URL = (
    "https://sandbox.sslcommerz.com/gwprocess/v4/api.php"
)

SSLCOMMERZ_VALIDATE_URL = (
    "https://sandbox.sslcommerz.com/validator/api/validationserverAPI.php"
)


def _money(value):
    amount = Decimal(str(value))
    if not amount.is_finite():
        raise InvalidOperation
    return amount.quantize(Decimal("0.01"))


def _trusted_gateway_url(url):
    if not url:
        return False

    try:
        parsed = urlparse(url)
    except ValueError:
        return False

    return (
        parsed.scheme == "https"
        and parsed.hostname in {
            "sandbox.sslcommerz.com",
            "securepay.sslcommerz.com",
        }
        and parsed.port in (None, 443)
        and not parsed.username
        and not parsed.password
    )


@login_required
def checkout(request):
    customer, _ = Customer.objects.get_or_create(user=request.user)
    cart, _ = Cart.objects.get_or_create(customer=customer)

    items = list(
        cart.cartitem.select_related("variant", "variant__product")
    )

    if not items:
        messages.error(request, "Your cart is empty.")
        return redirect("cart:cart_detail")

    if request.method == "POST":
        address = request.POST.get("address", "").strip()

        if not address:
            messages.error(request, "Please enter your delivery address.")
        elif len(address) > 500:
            messages.error(request, "Delivery address is too long.")
        else:
            request.session["payment_address"] = address
            return redirect("orders:payment_page")

    total = sum(
        (item.total_price for item in items),
        Decimal("0.00"),
    )

    return render(
        request,
        "orders/checkout.html",
        {
            "items": items,
            "total": total,
            "address": request.session.get("payment_address", ""),
        },
    )


@login_required
def payment_page(request):
    address = request.session.get("payment_address", "").strip()

    if not address:
        messages.error(request, "Please enter your delivery address first.")
        return redirect("orders:checkout")

    customer, _ = Customer.objects.get_or_create(user=request.user)
    cart, _ = Cart.objects.get_or_create(customer=customer)

    items = list(
        cart.cartitem.select_related("variant", "variant__product")
    )

    if not items:
        messages.error(request, "Your cart is empty.")
        return redirect("cart:cart_detail")

    total = sum(
        (item.total_price for item in items),
        Decimal("0.00"),
    )

    return render(
        request,
        "orders/payment_page.html",
        {
            "items": items,
            "total": total,
            "address": address,
        },
    )


@login_required
@require_POST
def payment_start(request):
    address = request.session.get("payment_address", "").strip()

    if not address:
        messages.error(request, "Please enter your delivery address first.")
        return redirect("orders:checkout")

    store_id = getattr(settings, "SSLCOMMERZ_STORE_ID", "")
    store_password = getattr(settings, "SSLCOMMERZ_STORE_PASSWORD", "")

    if not store_id or not store_password:
        messages.error(request, "SSLCOMMERZ credentials are not configured.")
        return redirect("orders:checkout")

    customer, _ = Customer.objects.get_or_create(user=request.user)
    transaction_id = uuid.uuid4().hex
    order = None
    total = Decimal("0.00")

    try:
        with transaction.atomic():
            cart = Cart.objects.select_for_update().get(customer=customer)

            items = list(
                CartItem.objects.select_for_update()
                .filter(cart=cart)
                .select_related("variant", "variant__product")
                .order_by("id")
            )

            if not items:
                messages.error(request, "Your cart is empty.")
                return redirect("cart:cart_detail")

            order_lines = []
            required_stock = {}

            for item in items:
                if item.variant_id is None or item.quantity < 1:
                    messages.error(
                        request,
                        "A cart item has invalid product information.",
                    )
                    return redirect("cart:cart_detail")

                variant = (
                    ProductVariant.objects.select_for_update()
                    .filter(pk=item.variant_id)
                    .first()
                )

                if variant is None:
                    messages.error(
                        request,
                        "A selected product variant no longer exists.",
                    )
                    return redirect("cart:cart_detail")

                price = _money(variant.price)

                if price <= 0:
                    messages.error(request, "A product has an invalid price.")
                    return redirect("cart:cart_detail")

                required_stock[variant.pk] = (
                    required_stock.get(variant.pk, 0) + item.quantity
                )

                total += price * item.quantity
                order_lines.append((item, variant, price))

            for item, variant, price in order_lines:
                if variant.stock < required_stock[variant.pk]:
                    messages.error(
                        request,
                        f"Insufficient stock for {variant.Variant_name}.",
                    )
                    return redirect("cart:cart_detail")

            if total <= 0:
                messages.error(
                    request,
                    "The payment amount must be greater than zero.",
                )
                return redirect("cart:cart_detail")

            order = Order.objects.create(
                customer=customer,
                address=address,
                status="pending",
                transaction_id=transaction_id,
            )

            for item, variant, price in order_lines:
                OrderItem.objects.create(
                    oder=order,
                    product=variant.product,
                    variant=variant,
                    cart_item=item,
                    unit_price=price,
                    qantity=item.quantity,
                )

    except (Cart.DoesNotExist, InvalidOperation, ValueError):
        messages.error(
            request,
            "Could not prepare your order. Please try again.",
        )
        return redirect("cart:cart_detail")

    payload = {
        "store_id": store_id,
        "store_passwd": store_password,
        "total_amount": str(_money(total)),
        "currency": "BDT",
        "tran_id": transaction_id,
        "success_url": request.build_absolute_uri(
            reverse("orders:payment_success")
        ),
        "fail_url": request.build_absolute_uri(
            reverse("orders:payment_fail")
        ),
        "cancel_url": request.build_absolute_uri(
            reverse("orders:payment_cancel")
        ),
        "ipn_url": request.build_absolute_uri(
            reverse("orders:payment_ipn")
        ),
        "cus_name": (
            request.user.get_full_name()
            or request.user.get_username()
        )[:100],
        "cus_email": (
            request.user.email or "customer@example.com"
        )[:100],
        "cus_add1": address[:200],
        "cus_city": "Dhaka",
        "cus_postcode": "1200",
        "cus_country": "Bangladesh",
        "cus_phone": "01700000000",
        "shipping_method": "NO",
        "product_name": "Hera's Store Order",
        "product_category": "General",
        "product_profile": "general",
    }

    try:
        response = requests.post(
            SSLCOMMERZ_INIT_URL,
            data=payload,
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()

    except (requests.RequestException, ValueError):
        # A timeout does not prove that the gateway rejected the request.
        # Keep the order pending for reconciliation.
        messages.error(
            request,
            "Could not confirm the payment session. Check order history "
            "before attempting another payment.",
        )
        return redirect("orders:order_history")

    gateway_url = result.get("GatewayPageURL") if isinstance(result, dict) else None

    if not _trusted_gateway_url(gateway_url):
        order.status = "cancel"
        order.save(update_fields=["status"])
        messages.error(
            request,
            "SSLCOMMERZ returned an invalid payment URL.",
        )
        return redirect("orders:order_history")

    return redirect(gateway_url)


def _validated_order(request):
    transaction_id = request.POST.get("tran_id", "").strip()
    validation_id = request.POST.get("val_id", "").strip()

    if not transaction_id or not validation_id:
        return None

    store_id = getattr(settings, "SSLCOMMERZ_STORE_ID", "")
    store_password = getattr(settings, "SSLCOMMERZ_STORE_PASSWORD", "")

    if not store_id or not store_password:
        return None

    order = Order.objects.filter(
        transaction_id=transaction_id,
    ).first()

    if order is None:
        return None

    try:
        response = requests.get(
            SSLCOMMERZ_VALIDATE_URL,
            params={
                "val_id": validation_id,
                "store_id": store_id,
                "store_passwd": store_password,
                "format": "json",
            },
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()

    except (requests.RequestException, ValueError):
        return None

    if not isinstance(result, dict):
        return None

    if result.get("status") not in ("VALID", "VALIDATED"):
        return None

    if result.get("tran_id") != transaction_id:
        return None

    if result.get("val_id") != validation_id:
        return None

    if result.get("currency") != "BDT":
        return None

    try:
        paid_amount = _money(result.get("amount", ""))
        order_total = _money(order.total_order_ammount)
    except (InvalidOperation, TypeError, ValueError):
        return None

    if paid_amount != order_total:
        return None

    return order


def _finalize_verified_order(order):
    with transaction.atomic():
        locked_order = (
            Order.objects.select_for_update()
            .filter(pk=order.pk)
            .first()
        )

        if locked_order is None:
            return False

        # Prevent duplicate stock deduction on repeated callbacks.
        if locked_order.status == "paid":
            return True

        if locked_order.status != "pending":
            return False

        order_items = list(
            locked_order.order_items.all().order_by("variant_id", "id")
        )

        if not order_items:
            return False

        required_stock = {}

        for item in order_items:
            if item.variant_id is None or item.qantity < 1:
                return False

            required_stock[item.variant_id] = (
                required_stock.get(item.variant_id, 0) + item.qantity
            )

        locked_variants = {}

        for variant_id in sorted(required_stock):
            variant = (
                ProductVariant.objects.select_for_update()
                .filter(pk=variant_id)
                .first()
            )

            if variant is None:
                return False

            if variant.stock < required_stock[variant_id]:
                return False

            locked_variants[variant_id] = variant

        # All stock is checked before any stock is deducted.
        for variant_id, quantity in required_stock.items():
            variant = locked_variants[variant_id]
            variant.stock -= quantity
            variant.save(update_fields=["stock"])

        locked_order.status = "paid"
        locked_order.save(update_fields=["status"])

        # Delete only the original cart items if they are unchanged.
        for item in order_items:
            if not item.cart_item_id:
                continue

            CartItem.objects.filter(
                pk=item.cart_item_id,
                cart__customer=locked_order.customer,
                variant_id=item.variant_id,
                quantity=item.qantity,
            ).delete()

    return True


@csrf_exempt
@require_POST
def payment_success(request):
    order = _validated_order(request)

    if order is None:
        messages.error(
            request,
            "Payment could not be verified. Your order remains pending.",
        )
        return redirect("orders:order_history")

    if not _finalize_verified_order(order):
        messages.error(
            request,
            "Payment was verified, but the order needs manual review.",
        )
        return redirect("orders:order_history")

    request.session.pop("payment_address", None)

    messages.success(
        request,
        "Payment verified successfully. Your order is confirmed.",
    )
    return redirect("orders:order_history")


@csrf_exempt
@require_POST
def payment_ipn(request):
    order = _validated_order(request)

    if order is None:
        return render(
            request,
            "orders/payment_pending.html",
            status=400,
        )

    if not _finalize_verified_order(order):
        return render(
            request,
            "orders/payment_pending.html",
            status=409,
        )

    return render(
        request,
        "orders/payment_pending.html",
        status=200,
    )


@csrf_exempt
@require_POST
def payment_fail(request):
    messages.warning(
        request,
        "Payment failed. Your order has not been marked as paid.",
    )
    return redirect("orders:order_history")


@csrf_exempt
@require_POST
def payment_cancel(request):
    messages.info(
        request,
        "Payment was cancelled. Your order has not been marked as paid.",
    )
    return redirect("orders:order_history")


@login_required
def order_history(request):
    customer, _ = Customer.objects.get_or_create(user=request.user)

    orders = (
        Order.objects.filter(customer=customer)
        .prefetch_related(
            "order_items__product",
            "order_items__variant",
        )
        .order_by("-create_at")
    )

    return render(
        request,
        "orders/order_history.html",
        {"orders": orders},
    )


@login_required
def demo_payment(request):
    return redirect("orders:checkout")


@login_required
@require_POST
def demo_payment_success(request):
    return redirect("orders:checkout")


@login_required
def demo_payment_cancel(request):
    request.session.pop("payment_address", None)
    messages.info(request, "Payment cancelled.")
    return redirect("cart:cart_detail")
