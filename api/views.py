from django.conf import settings
from django.db import models
from django.db.models import Value, IntegerField, Case, When
from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes as drf_permission_classes
from rest_framework.response import Response
from .permissions import IsAdminOrReadOnly
from .models import (
    User, Formation, Module, UserFormationProgress, CompletedModule,
    FormationStep, FormationFeature, FormationStat,
    AIFinderCategory, AIFinderSubCategory, AIFinderTool,
    AlternativesGPT, BlogCategory, Blog, Partenaire, SiteStatistics
)
from .serializers import (
    UserSerializer, FormationSerializer, ModuleSerializer, ModuleListSerializer, ModuleDetailSerializer,
    UserFormationProgressSerializer,
    AIFinderCategorySerializer, AIFinderSubCategorySerializer, AIFinderToolSerializer,
    AlternativesGPTSerializer, BlogCategorySerializer, BlogSerializer, PartenaireSerializer,
    SiteStatisticsSerializer
)
import logging
logger = logging.getLogger(__name__)


# =============================================================================
# Price IDs & Access Configuration (chargés depuis settings/env)
# =============================================================================

# Abonnement gratuit attribué automatiquement à l'inscription
FREE_SUBSCRIPTION_PRICE_ID = settings.STRIPE_FREE_SUBSCRIPTION_PRICE_ID

# Formation Price IDs
GUIDE_ALIENAI_PRICE_ID = settings.STRIPE_GUIDE_PRICE_ID
FORMATION_30_JOURS_PRICE_ID = settings.STRIPE_FORMATION_30_JOURS_PRICE_ID

# Mapping abonnement -> formations accessibles
SUBSCRIPTION_ACCESS = {
    FREE_SUBSCRIPTION_PRICE_ID: [GUIDE_ALIENAI_PRICE_ID],
} if FREE_SUBSCRIPTION_PRICE_ID else {}


def user_has_formation_access(user, formation):
    """
    Vérifie si un utilisateur a accès à une formation.
    Accès accordé si:
    - Le price_id de la formation est dans purchased_price_ids de l'utilisateur
    - OU un des abonnements actifs donne accès à cette formation
    """
    if not user or not user.is_authenticated:
        return False

    if not formation.stripe_price_id:
        return False

    # Vérifier achat direct
    if formation.stripe_price_id in (user.purchased_price_ids or []):
        return True

    # Vérifier accès via abonnement
    for subscription_id in (user.active_subscription_price_ids or []):
        accessible_formations = SUBSCRIPTION_ACCESS.get(subscription_id, [])
        if formation.stripe_price_id in accessible_formations:
            return True

    return False


# =============================================================================
# Authentication Views
# =============================================================================

@api_view(['POST'])
@drf_permission_classes([permissions.AllowAny])
def auth_login(request):
    """
    Endpoint de connexion.
    Accepte email ou username + password.
    """
    email_or_username = request.data.get('email') or request.data.get('username')
    password = request.data.get('password')
    
    if not email_or_username or not password:
        return Response(
            {'error': 'Email/username et mot de passe requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Authentification (le backend EmailOrUsernameBackend gère email ou username)
    user = authenticate(request, username=email_or_username, password=password)
    
    if user is not None:
        if user.is_active:
            login(request, user)
            serializer = UserSerializer(user)
            return Response({
                'message': 'Connexion réussie',
                'user': serializer.data
            })
        else:
            return Response(
                {'error': 'Compte désactivé'},
                status=status.HTTP_403_FORBIDDEN
            )
    else:
        return Response(
            {'error': 'Email/username ou mot de passe incorrect'},
            status=status.HTTP_401_UNAUTHORIZED
        )


@api_view(['POST'])
@drf_permission_classes([permissions.IsAuthenticated])
def auth_logout(request):
    """
    Endpoint de déconnexion.
    On ne révoque PAS le token Google pour permettre un re-login rapide
    (sans prompt:consent, Google ne fournirait pas de nouveau refresh_token).
    Le SocialAccount et ses tokens restent intacts pour la prochaine connexion.
    """
    logout(request)
    return Response({'message': 'Déconnexion réussie'})


@api_view(['POST'])
@drf_permission_classes([permissions.AllowAny])
def auth_register(request):
    """
    Endpoint d'inscription.
    """
    email = request.data.get('email')
    password = request.data.get('password')
    password_confirm = request.data.get('password_confirm')
    first_name = request.data.get('first_name', '')
    last_name = request.data.get('last_name', '')
    
    # Validations
    if not email or not password:
        return Response(
            {'error': 'Email et mot de passe requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if password != password_confirm:
        return Response(
            {'error': 'Les mots de passe ne correspondent pas'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    from django.contrib.auth.password_validation import validate_password
    from django.core.exceptions import ValidationError as DjangoValidationError
    try:
        validate_password(password)
    except DjangoValidationError as e:
        return Response(
            {'error': e.messages[0]},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Vérifier si l'email existe déjà (message générique pour éviter l'énumération)
    if User.objects.filter(email=email).exists():
        return Response(
            {'error': 'Impossible de créer le compte. Vérifiez vos informations ou essayez de vous connecter.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Créer l'utilisateur
    # Générer un username unique à partir de l'email
    base_username = email.split('@')[0]
    username = base_username
    counter = 1
    while User.objects.filter(username=username).exists():
        username = f"{base_username}_{counter}"
        counter += 1
    
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        active_subscription_price_ids=[FREE_SUBSCRIPTION_PRICE_ID],  # Abonnement gratuit par défaut
    )

    # Ajouter le contact à la liste Brevo
    from .services.brevo_service import add_contact_to_list
    add_contact_to_list(email, first_name, last_name)

    # Connecter automatiquement après inscription (backend explicite car plusieurs backends configurés)
    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    
    serializer = UserSerializer(user)
    return Response({
        'message': 'Inscription réussie',
        'user': serializer.data
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@drf_permission_classes([permissions.AllowAny])
def auth_me(request):
    """
    Endpoint pour récupérer l'utilisateur connecté.
    """
    if request.user.is_authenticated:
        serializer = UserSerializer(request.user)
        return Response({
            'authenticated': True,
            'user': serializer.data
        })
    else:
        return Response({
            'authenticated': False,
            'user': None
        })


@api_view(['GET'])
@drf_permission_classes([permissions.AllowAny])
def get_csrf_token(request):
    """
    Endpoint pour récupérer le token CSRF.
    Nécessaire pour les requêtes POST avec session auth.
    """
    return Response({'csrfToken': get_token(request)})


@api_view(['GET'])
@drf_permission_classes([permissions.IsAuthenticated])
def google_token_status(request):
    """
    Endpoint pour vérifier le statut du token Google OAuth de l'utilisateur.
    Retourne si l'utilisateur a un compte Google lié et si le token est valide.
    """
    from .google_oauth import get_google_social_account, is_token_expired

    social_account = get_google_social_account(request.user)

    if not social_account:
        return Response({
            'has_google_account': False,
            'token_valid': False,
            'message': 'Aucun compte Google lié'
        })

    is_expired = is_token_expired(social_account)

    return Response({
        'has_google_account': True,
        'token_valid': not is_expired,
        'token_expired': is_expired,
        'expires_at': social_account.extra_data.get('expires_at'),
        'message': 'Token valide' if not is_expired else 'Token expiré'
    })


@api_view(['POST'])
@drf_permission_classes([permissions.IsAuthenticated])
def google_token_refresh(request):
    """
    Endpoint pour forcer le rafraîchissement du token Google OAuth.
    Utile si le front détecte que le token est expiré.
    """
    from .google_oauth import refresh_google_token, get_google_social_account

    social_account = get_google_social_account(request.user)

    if not social_account:
        return Response(
            {'error': 'Aucun compte Google lié'},
            status=status.HTTP_400_BAD_REQUEST
        )

    token_data = refresh_google_token(social_account)

    if token_data:
        return Response({
            'success': True,
            'message': 'Token rafraîchi avec succès',
            'expires_at': social_account.extra_data.get('expires_at')
        })
    else:
        # Erreur attendue (ex. refresh_token absent, refus Google) → 400, pas 500
        return Response(
            {'error': 'Impossible de rafraîchir le token'},
            status=status.HTTP_400_BAD_REQUEST
        )


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet pour le modèle User"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Les utilisateurs ne peuvent voir que leur propre profil sauf si admin"""
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)

    def perform_update(self, serializer):
        if not self.request.user.is_staff and serializer.instance.id != self.request.user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Vous ne pouvez modifier que votre propre profil")
        serializer.save()

    def perform_destroy(self, instance):
        if not self.request.user.is_staff and instance.id != self.request.user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Vous ne pouvez supprimer que votre propre profil")
        instance.delete()


class FormationViewSet(viewsets.ModelViewSet):
    """ViewSet pour le modèle Formation"""
    queryset = Formation.objects.filter(is_active=True)
    serializer_class = FormationSerializer
    permission_classes = [IsAdminOrReadOnly]
    
    def get_queryset(self):
        """Permettre de voir toutes les formations actives avec modules/steps/features/stats"""
        from django.db.models import Prefetch
        
        queryset = Formation.objects.filter(is_active=True).prefetch_related(
            Prefetch('modules', queryset=Module.objects.filter(is_active=True)),
            Prefetch('steps', queryset=FormationStep.objects.filter(is_active=True)),
            Prefetch('features', queryset=FormationFeature.objects.filter(is_active=True)),
            Prefetch('stats', queryset=FormationStat.objects.filter(is_active=True))
        )
        # Si admin, permettre de voir aussi les inactives
        if self.request.user.is_staff:
            queryset = Formation.objects.all().prefetch_related(
                'modules',
                'steps',
                'features', 
                'stats'
            )
        return queryset.order_by('id')
    
    def list(self, request, *args, **kwargs):
        """
        Liste des formations avec filtrage des modules selon les permissions.
        Les utilisateurs ne voient que les modules des formations auxquelles ils ont accès.
        """
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            data = self._filter_modules_by_access(serializer.data, request.user)
            return self.get_paginated_response(data)
        
        serializer = self.get_serializer(queryset, many=True)
        data = self._filter_modules_by_access(serializer.data, request.user)
        return Response(data)
    
    def retrieve(self, request, *args, **kwargs):
        """
        Détail d'une formation.
        
        NOTE: On retourne toujours la liste des modules pour permettre le prerendering
        et l'affichage de la structure. Le contenu détaillé des modules est protégé
        au niveau du ModuleViewSet.retrieve().
        """
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    def _filter_modules_by_access(self, formations_data, user):
        """
        Filtre les modules dans la liste de formations selon les permissions utilisateur.
        
        NOTE: On retourne toujours la liste des modules (ID, titre, durée) pour permettre
        le prerendering et l'affichage de la structure. Le contenu détaillé des modules
        est protégé au niveau du ModuleViewSet.retrieve().
        """
        # Toujours retourner la liste des modules (ModuleListSerializer ne contient pas de contenu sensible)
        # La protection du contenu se fait au niveau de ModuleViewSet.retrieve()
        return formations_data


class ModuleViewSet(viewsets.ModelViewSet):
    """ViewSet pour le modèle Module avec protection du contenu"""
    queryset = Module.objects.filter(is_active=True)
    serializer_class = ModuleListSerializer  # Par défaut, serializer sans contenu
    permission_classes = [IsAdminOrReadOnly]
    
    def get_serializer_class(self):
        """
        Utiliser ModuleListSerializer pour list/create
        Utiliser ModuleDetailSerializer pour retrieve (si autorisé)
        """
        if self.action == 'retrieve':
            return ModuleDetailSerializer
        return ModuleListSerializer
    
    def get_queryset(self):
        """Filtrer par formation si fourni"""
        queryset = Module.objects.filter(is_active=True)
        formation_id = self.request.query_params.get('formation', None)
        if formation_id:
            queryset = queryset.filter(formation_id=formation_id)
        # Si admin, permettre de voir aussi les inactives
        if self.request.user.is_staff:
            queryset = Module.objects.all()
            if formation_id:
                queryset = queryset.filter(formation_id=formation_id)
        return queryset.order_by('formation', 'order')
    
    def retrieve(self, request, *args, **kwargs):
        """
        Récupérer un module avec son contenu.
        Vérifie que l'utilisateur a accès à la formation.
        SÉCURITÉ: Le contenu est protégé et n'est accessible que si l'utilisateur a les droits.
        """
        module = self.get_object()
        formation = module.formation
        
        # Vérifier si l'utilisateur est authentifié
        if not request.user.is_authenticated:
            # Retourner uniquement les infos publiques (sans contenu)
            serializer = ModuleListSerializer(module)
            return Response(serializer.data)
        
        # Admin a toujours accès au contenu complet
        if request.user.is_staff:
            serializer = ModuleDetailSerializer(module)
            return Response(serializer.data)
        
        # Vérifier l'accès de l'utilisateur à la formation
        if not user_has_formation_access(request.user, formation):
            # Retourner uniquement les infos publiques (sans contenu)
            serializer = ModuleListSerializer(module)
            return Response({
                **serializer.data,
                'access_denied': True,
                'message': "Vous n'avez pas accès au contenu de ce module. Achetez la formation pour y accéder."
            })
        
        # L'utilisateur a accès, retourner le contenu complet
        serializer = ModuleDetailSerializer(module)
        return Response(serializer.data)


class UserFormationProgressViewSet(viewsets.ModelViewSet):
    """ViewSet pour UserFormationProgress"""
    queryset = UserFormationProgress.objects.all()
    serializer_class = UserFormationProgressSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Toujours filtrer par l'utilisateur courant, y compris staff/superuser.
        # Sinon getOrCreateProgress côté front (results.find par formation_id)
        # pioche la progression d'un autre user et affiche ses modules terminés.
        return UserFormationProgress.objects.filter(user=self.request.user)
    
    def create(self, request, *args, **kwargs):
        """Créer ou récupérer le progress (get_or_create pour éviter les doublons)"""
        formation_id = request.data.get('formation_id')
        if not formation_id:
            return Response({'error': 'formation_id est requis'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            formation = Formation.objects.get(id=formation_id)
        except Formation.DoesNotExist:
            return Response({'error': 'Formation introuvable'}, status=status.HTTP_404_NOT_FOUND)

        progress, created = UserFormationProgress.objects.get_or_create(
            user=request.user,
            formation=formation
        )

        serializer = self.get_serializer(progress)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'])
    def complete_module(self, request, pk=None):
        """Toggle la complétion d'un module (marquer/démarquer comme complété)"""
        progress = self.get_object()
        module_id = request.data.get('module_id')

        if not module_id:
            return Response({'error': 'module_id est requis'}, status=400)

        try:
            module = Module.objects.get(id=module_id, formation=progress.formation)
            completed, created = CompletedModule.objects.get_or_create(
                user_formation_progress=progress,
                module=module
            )
            if not created:
                completed.delete()
                return Response({'status': 'module uncompleted', 'completed': False})
            return Response({'status': 'module completed', 'completed': True})
        except Module.DoesNotExist:
            return Response({'error': 'Module introuvable'}, status=404)


class AIFinderCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet pour AIFinderCategory"""
    queryset = AIFinderCategory.objects.filter(is_active=True)
    serializer_class = AIFinderCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    
    def get_queryset(self):
        """Permettre de voir toutes les catégories actives"""
        queryset = AIFinderCategory.objects.filter(is_active=True)
        # Si admin, permettre de voir aussi les inactives
        if self.request.user.is_staff:
            queryset = AIFinderCategory.objects.all()
        return queryset.order_by('order', 'name')


class AIFinderSubCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet pour AIFinderSubCategory"""
    queryset = AIFinderSubCategory.objects.filter(is_active=True)
    serializer_class = AIFinderSubCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    
    def get_queryset(self):
        """Filtrer par catégorie si fourni"""
        queryset = AIFinderSubCategory.objects.filter(is_active=True)
        category_id = self.request.query_params.get('category', None)
        if category_id:
            queryset = queryset.filter(categories__id=category_id)
        # Si admin, permettre de voir aussi les inactives
        if self.request.user.is_staff:
            queryset = AIFinderSubCategory.objects.all()
            if category_id:
                queryset = queryset.filter(categories__id=category_id)
        return queryset.order_by('order', 'name')


class AIFinderToolViewSet(viewsets.ModelViewSet):
    """ViewSet pour AIFinderTool"""
    queryset = AIFinderTool.objects.filter(is_published=True)
    serializer_class = AIFinderToolSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = 'slug'  # Utiliser le slug au lieu de l'ID

    # Nested serializers (main_categories/sub_categories) otherwise cause
    # one extra SELECT per tool per page of the paginated listing.
    _PREFETCH = ('main_categories', 'sub_categories')

    def get_queryset(self):
        """Filtrer par catégorie ou sous-catégorie si fourni"""
        queryset = AIFinderTool.objects.filter(is_published=True).prefetch_related(*self._PREFETCH)
        
        category_id = self.request.query_params.get('category', None)
        subcategory_id = self.request.query_params.get('subcategory', None)
        search = self.request.query_params.get('search', None)
        
        if category_id:
            queryset = queryset.filter(main_categories__id=category_id)
        if subcategory_id:
            queryset = queryset.filter(sub_categories__id=subcategory_id)
        if search:
            queryset = queryset.filter(
                models.Q(name__icontains=search) |
                models.Q(description__icontains=search) |
                models.Q(content__icontains=search)
            )
        
        # Si admin, permettre de voir aussi les non publiés
        if self.request.user.is_staff:
            queryset = AIFinderTool.objects.all().prefetch_related(*self._PREFETCH)
            if category_id:
                queryset = queryset.filter(main_categories__id=category_id)
            if subcategory_id:
                queryset = queryset.filter(sub_categories__id=subcategory_id)
            if search:
                queryset = queryset.filter(
                    models.Q(name__icontains=search) |
                    models.Q(description__icontains=search) |
                    models.Q(content__icontains=search)
                )
        
        return queryset.distinct().annotate(
            order_is_null=Case(
                When(order__isnull=True, then=Value(1)),
                default=Value(0),
                output_field=IntegerField(),
            )
        ).order_by('order_is_null', 'order', '-favorites_count', '-note', 'name')
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def toggle_favorite(self, request, slug=None):
        """
        Toggle le favori pour l'outil courant.
        Ajoute ou retire l'outil des favoris de l'utilisateur
        et met à jour le compteur favorites_count de l'outil.
        """
        tool = self.get_object()
        user = request.user
        
        # Initialiser ai_favorites si None
        if user.ai_favorites is None:
            user.ai_favorites = []
        
        # Convertir en liste si ce n'est pas le cas (sécurité)
        if not isinstance(user.ai_favorites, list):
            user.ai_favorites = list(user.ai_favorites)
        
        if tool.id in user.ai_favorites:
            # Retirer des favoris
            user.ai_favorites.remove(tool.id)
            tool.favorites_count = max(0, tool.favorites_count - 1)
            is_favorite = False
        else:
            # Ajouter aux favoris
            user.ai_favorites.append(tool.id)
            tool.favorites_count += 1
            is_favorite = True
        
        user.save(update_fields=['ai_favorites'])
        tool.save(update_fields=['favorites_count'])
        
        return Response({
            'is_favorite': is_favorite,
            'favorites_count': tool.favorites_count,
            'tool_id': tool.id,
            'user_favorites': user.ai_favorites  # Retourner la liste complète des favoris
        })


class AlternativesGPTViewSet(viewsets.ModelViewSet):
    """ViewSet pour AlternativesGPT"""
    queryset = AlternativesGPT.objects.filter(is_active=True)
    serializer_class = AlternativesGPTSerializer
    permission_classes = [IsAdminOrReadOnly]

    # Serializer nests tools with their own categories -> deep N+1 without this.
    _PREFETCH = (
        'tools',
        'tools__main_categories',
        'tools__sub_categories',
    )

    def get_queryset(self):
        """Permettre de voir tous les groupes actifs"""
        base = AlternativesGPT.objects.all() if self.request.user.is_staff \
            else AlternativesGPT.objects.filter(is_active=True)
        return base.prefetch_related(*self._PREFETCH).order_by('title')


class BlogCategoryViewSet(viewsets.ModelViewSet):
    """ViewSet pour BlogCategory"""
    queryset = BlogCategory.objects.all()
    serializer_class = BlogCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    
    def get_queryset(self):
        """Permettre de voir toutes les catégories"""
        return BlogCategory.objects.all().order_by('name')


class BlogViewSet(viewsets.ModelViewSet):
    """ViewSet pour Blog"""
    queryset = Blog.objects.filter(is_published=True)
    serializer_class = BlogSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = 'slug'  # Utiliser le slug au lieu de l'ID
    
    def get_queryset(self):
        """Filtrer par catégorie si fourni, et par statut published"""
        base = Blog.objects.all() if self.request.user.is_staff \
            else Blog.objects.filter(is_published=True)
        queryset = base.select_related('category')

        category_id = self.request.query_params.get('category', None)
        search = self.request.query_params.get('search', None)

        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if search:
            queryset = queryset.filter(
                models.Q(title__icontains=search) |
                models.Q(short_description__icontains=search) |
                models.Q(content__icontains=search) |
                models.Q(author__icontains=search)
            )

        return queryset.order_by('-published_date', '-created_at')


class PartenaireViewSet(viewsets.ModelViewSet):
    """ViewSet pour Partenaire"""
    queryset = Partenaire.objects.filter(is_active=True)
    serializer_class = PartenaireSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        """Permettre de voir tous les partenaires actifs"""
        queryset = Partenaire.objects.filter(is_active=True)
        # Si admin, permettre de voir aussi les inactifs
        if self.request.user.is_staff:
            queryset = Partenaire.objects.all()
        return queryset.order_by('title')


@api_view(['GET'])
@drf_permission_classes([permissions.IsAuthenticated])
def my_formations(request):
    """
    Endpoint pour récupérer les formations de l'utilisateur connecté.
    Retourne les formations :
    - Accessibles via achat direct (purchased_price_ids)
    - Accessibles via abonnement actif (active_subscription_price_ids via
      SUBSCRIPTION_ACCESS)
    - OU pour lesquelles l'utilisateur a déjà un UserFormationProgress (même
      sans accès actuel — permet de voir sa progression passée et la prochaine
      étape).

    Enrichit chaque module avec un champ `completed` basé sur
    UserFormationProgress.
    """
    user = request.user

    # 1. Formations où l'utilisateur a déjà progressé
    progressed_formation_ids = set(
        UserFormationProgress.objects.filter(user=user)
        .values_list('formation_id', flat=True)
    )

    # 2. Toutes les formations actives (pour la check d'accès)
    formations = Formation.objects.filter(is_active=True).prefetch_related(
        'modules', 'steps', 'features', 'stats'
    )

    visible_formations = []
    for formation in formations:
        if user_has_formation_access(user, formation) or formation.id in progressed_formation_ids:
            visible_formations.append(formation)

    # 3. Modules complétés (sur TOUTES les formations visibles)
    completed_module_ids = set(
        CompletedModule.objects.filter(
            user_formation_progress__user=user,
            user_formation_progress__formation__in=visible_formations,
        ).values_list('module_id', flat=True)
    )

    serializer = FormationSerializer(
        visible_formations, many=True, context={'request': request}
    )

    # 4. Enrichir chaque module avec le statut completed
    formations_data = serializer.data
    for formation_data in formations_data:
        for module_data in formation_data.get('modules', []):
            module_data['completed'] = module_data['id'] in completed_module_ids

    return Response({
        'count': len(visible_formations),
        'formations': formations_data,
    })


@api_view(['GET'])
@drf_permission_classes([permissions.AllowAny])
def site_statistics(request):
    """
    Endpoint pour récupérer les statistiques du site.
    Met à jour les stats avant de les retourner.
    """
    stats = SiteStatistics.update_stats()
    serializer = SiteStatisticsSerializer(stats)
    return Response(serializer.data)


# =============================================================================
# Password Reset
# =============================================================================

@api_view(['POST'])
@drf_permission_classes([permissions.AllowAny])
def password_reset_request(request):
    """
    Demande de réinitialisation de mot de passe.
    Génère un code à 6 chiffres et l'envoie par email via Brevo.
    Retourne toujours 200 pour ne pas révéler si l'email existe.
    """
    import secrets
    from django.utils import timezone
    from datetime import timedelta
    from django.contrib.auth.hashers import make_password
    from .axes_config import FingerprintThrottle
    from .services.brevo_service import send_reset_code_email

    # Rate limiting: 3 requests/hour par device fingerprint
    throttle = FingerprintThrottle()
    if not throttle.allow_request(request, None):
        return Response({'error': 'Trop de demandes. Réessayez plus tard.'}, status=status.HTTP_429_TOO_MANY_REQUESTS)

    email = request.data.get('email', '').strip().lower()
    if not email:
        return Response({'error': 'Email requis'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(email=email)
        code = f"{secrets.randbelow(1000000):06d}"
        user.reset_code = make_password(code)
        user.reset_code_expires = timezone.now() + timedelta(minutes=15)
        user.save(update_fields=['reset_code', 'reset_code_expires'])
        send_reset_code_email(email, code)
    except User.DoesNotExist:
        pass  # Ne pas révéler si l'email existe

    return Response({'message': 'Si un compte existe avec cet email, un code de réinitialisation a été envoyé.'})


@api_view(['POST'])
@drf_permission_classes([permissions.AllowAny])
def password_reset_confirm(request):
    """
    Confirme la réinitialisation du mot de passe avec le code reçu par email.
    Uses constant-time comparison to prevent timing attacks.
    """
    import secrets
    from django.utils import timezone
    from django.contrib.auth.hashers import check_password

    email = request.data.get('email', '').strip().lower()
    code = request.data.get('code', '').strip()
    new_password = request.data.get('new_password', '')

    if not email or not code or not new_password:
        return Response({'error': 'Email, code et nouveau mot de passe requis'}, status=status.HTTP_400_BAD_REQUEST)

    from django.contrib.auth.password_validation import validate_password
    from django.core.exceptions import ValidationError as DjangoValidationError
    try:
        validate_password(new_password)
    except DjangoValidationError as e:
        return Response({'error': e.messages[0]}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        # Perform dummy check to prevent timing attack on email enumeration
        check_password(code, 'pbkdf2_sha256$600000$dummy$hash')
        return Response({'error': 'Code invalide ou expiré'}, status=status.HTTP_400_BAD_REQUEST)

    if not user.reset_code or not check_password(code, user.reset_code):
        return Response({'error': 'Code invalide ou expiré'}, status=status.HTTP_400_BAD_REQUEST)

    if not user.reset_code_expires or user.reset_code_expires < timezone.now():
        return Response({'error': 'Code invalide ou expiré'}, status=status.HTTP_400_BAD_REQUEST)

    user.set_password(new_password)
    user.reset_code = None
    user.reset_code_expires = None
    user.save(update_fields=['password', 'reset_code', 'reset_code_expires'])

    return Response({'message': 'Mot de passe réinitialisé avec succès'})


# =============================================================================
# Chatbot Assistant
# =============================================================================

@api_view(['POST'])
@drf_permission_classes([permissions.AllowAny])
def chatbot_assistant(request):
    """
    Endpoint pour le chatbot assistant utilisant Grok.

    Body attendu:
    {
        "user_input": "Message de l'utilisateur",
        "conversation_history": [{"role": "user", "content": "..."}, ...] (optionnel)
    }
    """
    from .services.grok_service import GrokService

    user_input = request.data.get('user_input')
    conversation_history = request.data.get('conversation_history', [])

    # Validation
    if not user_input:
        return Response(
            {'error': 'user_input est requis'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        # Initialiser le service Grok
        grok_service = GrokService()

        # Appeler le service
        result = grok_service.chat(
            user_input=user_input,
            conversation_history=conversation_history
        )

        # Si erreur dans le résultat
        if 'error' in result and result.get('error'):
            return Response(
                {'error': result['error'], 'content': result.get('content', '')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(result)

    except ValueError:
        # Erreur de configuration (clé API manquante)
        logger.error('Chatbot configuration error', exc_info=True)
        return Response(
            {'error': 'Service temporairement indisponible'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    except Exception:
        logger.error('Chatbot unexpected error', exc_info=True)
        return Response(
            {'error': 'Une erreur est survenue. Veuillez réessayer.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
