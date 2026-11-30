from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError

from products.models import ProductImage


class Command(BaseCommand):
    help = "Uploads all local product images (media/) to Cloudinary."

    def handle(self, *args, **options):
        if not settings.USE_CLOUDINARY:
            raise CommandError(
                "USE_CLOUDINARY is False. Set USE_CLOUDINARY=True in .env first."
            )

        uploaded = 0
        skipped = 0
        failed = 0

        for image in ProductImage.objects.all():
            name = image.product_image.name
            if not name:
                skipped += 1
                continue

            local_path = Path(settings.MEDIA_ROOT) / name
            if not local_path.exists():
                # Already moved to Cloudinary, or the local file is missing.
                self.stdout.write(f"Skipped (no local file): {name}")
                skipped += 1
                continue

            try:
                with open(local_path, "rb") as file_obj:
                    image.product_image.save(
                        local_path.name, File(file_obj), save=True
                    )
                self.stdout.write(self.style.SUCCESS(f"Uploaded: {name}"))
                uploaded += 1
            except Exception as error:
                self.stdout.write(self.style.ERROR(f"Failed: {name} -> {error}"))
                failed += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. Uploaded: {uploaded}, Skipped: {skipped}, Failed: {failed}"
            )
        )