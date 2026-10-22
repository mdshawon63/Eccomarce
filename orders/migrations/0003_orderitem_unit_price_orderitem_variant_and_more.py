
from django.db import migrations, models
import django.db.models.deletion


def copy_existing_order_prices(apps, schema_editor):
    OrderItem = apps.get_model("orders", "OrderItem")

    for item in OrderItem.objects.select_related("product").all().iterator():
        item.unit_price = item.product.price
        item.save(update_fields=["unit_price"])


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0002_rename_order_orderitem_oder"),
        ("products", "0006_productvariant_price_alter_productvariant_stock"),
    ]

    operations = [
        migrations.AddField(
            model_name="orderitem",
            name="unit_price",
            field=models.DecimalField(
                max_digits=10,
                decimal_places=2,
                default=0,
            ),
        ),
        migrations.AddField(
            model_name="orderitem",
            name="variant",
            field=models.ForeignKey(
                to="products.productvariant",
                on_delete=django.db.models.deletion.SET_NULL,
                null=True,
                blank=True,
            ),
        ),
        migrations.AlterField(
            model_name="orderitem",
            name="qantity",
            field=models.PositiveIntegerField(default=1),
        ),
        migrations.RunPython(
            copy_existing_order_prices,
            migrations.RunPython.noop,
        ),
    ]
