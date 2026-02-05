from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from .managers import CustomUserManager

class User(AbstractBaseUser, PermissionsMixin):
    keycloak_id = models.CharField(max_length=255, unique=True)
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    # Le champ 'roles' sera un JSONField pour stocker les rôles de Keycloak
    roles = models.JSONField(default=list)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'keycloak_id']

    objects = CustomUserManager()

    def __str__(self):
        return self.email
