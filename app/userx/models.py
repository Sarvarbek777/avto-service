from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db.models import CharField, DateTimeField, ImageField, BooleanField

from app.userx.managers import UserManager


class Userx(AbstractBaseUser, PermissionsMixin):
    full_name = CharField(max_length=255)
    phone = CharField(max_length=255, unique=True)
    image = ImageField(upload_to="avatar/", null=True, blank=True)
    telegram = CharField(max_length=255, null=True, blank=True)
    created_at = DateTimeField(auto_now=True)
    update_at = DateTimeField(auto_now_add=True)
    is_superuser = BooleanField(default=False)
    is_staff = BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "phone"

    def __str__(self):
        return self.full_name

    def save(self, *args, **kwargs):
        if self.telegram:
            self.telegram = self.format_telegram_url(self.telegram)
        super().save(*args, **kwargs)

    def format_telegram_url(self, telegram_input):
        if not telegram_input:
            return telegram_input

        username = telegram_input.lstrip("@")

        if username.startswith("https://t.me/"):
            username = username.replace("https://t.me/", "")

        return f"https://t.me/{username}"
