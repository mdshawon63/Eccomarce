
from django.db import migrations, models


def copy_product_price_to_variants(apps, schema_editor):
    ProductVariant = apps.get_model("products", "ProductVariant")

    for variant in ProductVariant.objects.select_related("product").all().iterator():
        variant.price = variant.product.price
        variant.save(update_fields=["price"])


class Migration(migrations.Migration):

    dependencies = [
        ("products", "0005_remove_productvariant_price"),
    ]

    operations = [
        migrations.AddField(
            model_name="productvariant",
            name="price",
            field=models.DecimalField(
                decimal_places=2,
                default=0,
                max_digits=10,
            ),
        ),
        migrations.AlterField(
            model_name="productvariant",
            name="stock",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.RunPython(
            copy_product_price_to_variants,
            migrations.RunPython.noop,
        ),
    ]
