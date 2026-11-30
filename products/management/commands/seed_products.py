import zlib
from decimal import Decimal

import requests
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from products.models import (
    Product,
    ProductCategory,
    ProductImage,
    ProductVariant,
)

# Format of each product:
# (name, category, price, description, image_keyword, [(variant_name, color, price, stock), ...])
PRODUCTS = [
    # ---------- Beauty ----------
    (
        "Matte Liquid Lipstick Set",
        "Beauty",
        1200,
        "Long-lasting matte liquid lipstick in popular shades. Smudge-proof, "
        "lightweight and comfortable for all-day wear.",
        "lipstick",
        [("Rose Pink", "Pink", 1200, 25), ("Classic Red", "Red", 1200, 20), ("Nude Brown", "Brown", 1250, 15)],
    ),
    (
        "Herbal Face Wash",
        "Beauty",
        480,
        "Gentle herbal face wash that cleans oil and dust without drying the "
        "skin. Suitable for daily use.",
        "skincare",
        [("100ml", "Green", 480, 40), ("200ml", "Green", 820, 30)],
    ),
    # ---------- Books ----------
    (
        "The Art of Focus - Self Help Book",
        "Books",
        450,
        "A practical self-improvement book on building habits, managing time "
        "and staying focused in a distracting world.",
        "book",
        [("Paperback", "White", 450, 50), ("Hardcover", "Blue", 750, 20)],
    ),
    (
        "Classic Bangla Short Story Collection",
        "Books",
        380,
        "A collection of timeless Bangla short stories in one volume. A great "
        "gift for book lovers.",
        "books,library",
        [("Standard Edition", "Brown", 380, 35)],
    ),
    # ---------- Fashion ----------
    (
        "Cotton Printed Kurti",
        "Fashion",
        1450,
        "Soft pure cotton kurti with a modern print. Breathable and "
        "comfortable for daily and casual wear.",
        "kurti,dress",
        [("Medium - Maroon", "Maroon", 1450, 15), ("Large - Maroon", "Maroon", 1450, 12), ("Medium - Navy", "Navy", 1450, 14)],
    ),
    (
        "Men's Slim Fit Casual Shirt",
        "Fashion",
        1350,
        "Slim fit cotton-blend casual shirt that is easy to iron and "
        "suitable for office or outings.",
        "shirt,clothing",
        [("Medium - Sky Blue", "Sky Blue", 1350, 18), ("Large - White", "White", 1350, 16)],
    ),
    # ---------- Groceries ----------
    (
        "Premium Basmati Rice 5kg",
        "Groceries",
        950,
        "Long-grain aromatic basmati rice. Fluffy when cooked, perfect for "
        "biryani and pulao.",
        "rice",
        [("5kg Pack", "White", 950, 60), ("10kg Pack", "White", 1850, 30)],
    ),
    (
        "Pure Mustard Oil 1L",
        "Groceries",
        280,
        "Cold-pressed pure mustard oil with a strong, authentic aroma for "
        "everyday cooking.",
        "oil,bottle",
        [("1 Litre", "Yellow", 280, 70), ("2 Litre", "Yellow", 540, 40)],
    ),
    # ---------- Home & Kitchen ----------
    (
        "Non-Stick Frying Pan 26cm",
        "Home & Kitchen",
        1650,
        "Durable non-stick frying pan with a heat-resistant handle. Works on "
        "gas and induction stoves.",
        "frypan,kitchen",
        [("26cm Black", "Black", 1650, 22), ("26cm Red", "Red", 1700, 14)],
    ),
    (
        "Stainless Steel Water Bottle 1L",
        "Home & Kitchen",
        720,
        "Double-wall insulated steel bottle that keeps drinks cold or hot for "
        "hours. Leak-proof lid.",
        "waterbottle",
        [("Silver", "Silver", 720, 35), ("Blue", "Blue", 750, 28)],
    ),
    # ---------- Sports ----------
    (
        "Non-Slip Yoga Mat",
        "Sports",
        1100,
        "Thick, non-slip yoga mat with good cushioning for yoga, stretching "
        "and home workouts.",
        "yogamat",
        [("Purple", "Purple", 1100, 25), ("Green", "Green", 1100, 20)],
    ),
    (
        "Adjustable Skipping Rope",
        "Sports",
        350,
        "Lightweight adjustable jump rope with comfortable grip handles. A "
        "simple tool for cardio fitness.",
        "jumprope,fitness",
        [("Black", "Black", 350, 45), ("Orange", "Orange", 350, 38)],
    ),
    # ---------- Technology ----------
    (
        "Wireless Bluetooth Earbuds",
        "Technology",
        2400,
        "True wireless earbuds with clear sound, touch controls and a "
        "charging case for long battery life.",
        "earbuds",
        [("Black", "Black", 2400, 30), ("White", "White", 2400, 26)],
    ),
    (
        "10000mAh Fast Charging Power Bank",
        "Technology",
        1950,
        "Slim power bank with dual USB output and fast charging support. "
        "Easily charges a phone multiple times.",
        "powerbank",
        [("Black", "Black", 1950, 24), ("Blue", "Blue", 1950, 18)],
    ),
]

HEADERS = {"User-Agent": "Mozilla/5.0 (seed_products management command)"}


def download_image(keyword, slug):
    """Try a keyword based image first, then a random placeholder."""
    lock = zlib.crc32(slug.encode()) % 1000
    urls = [
        f"https://loremflickr.com/800/800/{keyword}?lock={lock}",
        f"https://picsum.photos/seed/{slug}/800/800",
    ]
    for url in urls:
        try:
            response = requests.get(url, headers=HEADERS, timeout=30)
            content_type = response.headers.get("Content-Type", "")
            if response.status_code == 200 and content_type.startswith("image"):
                return response.content
        except requests.RequestException:
            continue
    return None


def get_category(category_name):
    """Use an existing category (case-insensitive). Create only if missing."""
    category = ProductCategory.objects.filter(
        category_name__iexact=category_name
    ).first()
    if category is None:
        category = ProductCategory.objects.create(category_name=category_name)
    return category


class Command(BaseCommand):
    help = "Adds sample products, variants and images to existing categories."

    def add_arguments(self, parser):
        parser.add_argument(
            "--no-images",
            action="store_true",
            help="Add products without downloading images.",
        )

    def handle(self, *args, **options):
        skip_images = options["no_images"]
        created_count = 0

        for name, category_name, price, description, keyword, variants in PRODUCTS:
            category = get_category(category_name)

            if Product.objects.filter(product_name=name).exists():
                self.stdout.write(f"Skipped (already exists): {name}")
                continue

            product = Product.objects.create(
                product_name=name,
                product_category=category,
                description=description,
                price=Decimal(price),
            )

            for variant_name, color, variant_price, stock in variants:
                ProductVariant.objects.create(
                    product=product,
                    Variant_name=f"{name} - {variant_name}",
                    color=color,
                    price=Decimal(variant_price),
                    stock=stock,
                )

            if not skip_images:
                slug = slugify(name)
                image_bytes = download_image(keyword, slug)
                if image_bytes:
                    product_image = ProductImage(product=product)
                    product_image.product_image.save(
                        f"{slug}.jpg", ContentFile(image_bytes), save=True
                    )
                    self.stdout.write(self.style.SUCCESS(f"Added with image: {name}"))
                else:
                    self.stdout.write(
                        self.style.WARNING(f"Added WITHOUT image (download failed): {name}")
                    )
            else:
                self.stdout.write(self.style.SUCCESS(f"Added: {name}"))

            created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Done. {created_count} new products created."))