
from django.db.models import Min
from django.shortcuts import render, get_object_or_404

from products.models import Product, ProductCategory


def product_list(request):
    product_name = request.GET.get("product_name", "").strip()
    selected_category = request.GET.getlist("category")
    price_min = request.GET.get("price_min", "").strip()
    price_max = request.GET.get("price_max", "").strip()

    products = (
        Product.objects
        .select_related("product_category")
        .prefetch_related("images", "variants")
        .annotate(min_variant_price=Min("variants__price"))
        .order_by("product_name")
    )

    if product_name:
        products = products.filter(product_name__icontains=product_name)

    if selected_category:
        products = products.filter(
            product_category__category_slug__in=selected_category
        )

    if price_min:
        products = products.filter(variants__price__gte=price_min)

    if price_max:
        products = products.filter(variants__price__lte=price_max)

    products = products.distinct()

    context = {
        "products": products,
        "product_name": product_name,
        "categories": ProductCategory.objects.order_by("category_name"),
        "selected_categories": selected_category,
        "price_min": price_min,
        "price_max": price_max,
    }

    return render(request, "products/product_list.html", context)


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("product_category")
        .prefetch_related("images", "variants"),
        product_slug=slug,
    )

    return render(request, "products/product_detail.html", {
        "product": product,
        "images": product.images.all(),
        "variants": product.variants.all(),
    })
