from django.contrib.auth.models import BaseUserManager

class CustomUserManager(BaseUserManager):
    def create_user(self, email, username, keycloak_id, **extra_fields):
        if not email:
            raise ValueError('The Email must be set')
        if not keycloak_id:
            raise ValueError('The Keycloak ID must be set')
            
        email = self.normalize_email(email)
        user = self.model(
            email=email,
            username=username,
            keycloak_id=keycloak_id,
            **extra_fields
        )
        user.set_unusable_password()
        user.save()
        return user

    def create_superuser(self, email, username, keycloak_id, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
            
        return self.create_user(email, username, keycloak_id, **extra_fields)
