from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q

User = get_user_model()


class EmailOrUsernameBackend(ModelBackend):
    """
    Authentification par email OU username
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None:
            username = kwargs.get('username')
        
        if username is None or password is None:
            return None
        
        try:
            # Essayer de trouver l'utilisateur par email ou username
            user = User.objects.get(Q(username=username) | Q(email=username))
        except User.DoesNotExist:
            # Retourner None pour déclencher le rate limiting
            User().set_password(password)
            return None
        except User.MultipleObjectsReturned:
            # Si plusieurs utilisateurs ont le même email, prendre le premier
            user = User.objects.filter(Q(username=username) | Q(email=username)).first()
        
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        
        return None
