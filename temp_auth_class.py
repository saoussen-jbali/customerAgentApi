import os
from django.contrib.auth import get_user_model
from rest_framework import authentication, exceptions
from jose import jwt
from jose.exceptions import JWTError

User = get_user_model()

class KeycloakAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')

        if not auth_header:
            return None

        try:
            token_type, token = auth_header.split(' ')
            if token_type.lower() != 'bearer':
                return None
        except ValueError:
            raise exceptions.AuthenticationFailed('Invalid Authorization header format.')

        try:
            keycloak_public_key = os.getenv('KEYCLOAK_PUBLIC_KEY')
            if not keycloak_public_key:
                raise exceptions.AuthenticationFailed('KEYCLOAK_PUBLIC_KEY is not set.')

            # Les variables d'environnement multilignes peuvent perdre leurs sauts de ligne.
            # Remplacer un caractère de substitution (ex: |) par de vrais sauts de ligne.
            keycloak_public_key = keycloak_public_key.replace('|', '\n')

            options = {
                'verify_signature': True,
                'verify_aud': True,
                'verify_exp': True
            }
            
            issuer_url = f"{os.getenv('KEYCLOAK_SERVER_URL')}realms/{os.getenv('KEYCLOAK_REALM')}"

            payload = jwt.decode(
                token,
                keycloak_public_key,
                algorithms=['RS256'],
                audience=os.getenv('KEYCLOAK_CLIENT_ID'),
                issuer=issuer_url,
                options=options
            )

            user, created = User.objects.get_or_create(
                keycloak_id=payload['sub'],
                defaults={
                    'email': payload.get('email'),
                    'username': payload.get('preferred_username'),
                    'roles': payload.get('realm_access', {}).get('roles', [])
                }
            )

            if not created:
                # Mettre à jour l'utilisateur si les informations ont changé
                if (user.email != payload.get('email') or
                    user.username != payload.get('preferred_username') or
                    user.roles != payload.get('realm_access', {}).get('roles', [])):
                    
                    user.email = payload.get('email')
                    user.username = payload.get('preferred_username')
                    user.roles = payload.get('realm_access', {}).get('roles', [])
                    user.save()

            return (user, token)

        except JWTError as e:
            raise exceptions.AuthenticationFailed(f'Token validation failed: {e}')
        except Exception as e:
            raise exceptions.AuthenticationFailed(f'An unexpected error occurred during authentication: {e}')
