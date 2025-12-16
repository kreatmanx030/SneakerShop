from django.apps import AppConfig
from django.db.models.signals import post_save


class ShopConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'shop'

    def ready(self):
        from django.contrib.auth.models import User
        from .models import Profile

        def create_profile(sender, instance, created, **kwargs):
            if created:
                Profile.objects.create(user=instance)

        def save_profile(sender, instance, **kwargs):
            if hasattr(instance, 'profile'):
                instance.profile.save()

        post_save.connect(create_profile, sender=User)
        post_save.connect(save_profile, sender=User)