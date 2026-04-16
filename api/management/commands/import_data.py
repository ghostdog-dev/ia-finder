import json
import os
from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from api.models import (
    User, Formation, Module, UserFormationProgress, CompletedModule,
    AIFinderCategory, AIFinderSubCategory, AIFinderSubCategoryCategory,
    AIFinderTool, AIFinderToolMainCategory, AIFinderToolSubCategory
)


class Command(BaseCommand):
    """
    Commande de maintenance : Importe les données depuis les fichiers JSON.
    
    Usage:
        python manage.py import_data --json-dir ../export/aliengpt_db/json
    
    Cette commande est utilisée pour importer les données initiales depuis les fichiers JSON.
    Elle peut être utilisée pour réimporter les données si nécessaire.
    """
    help = 'Importe les données depuis les fichiers JSON (commande de maintenance)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--json-dir',
            type=str,
            default='../export/aliengpt_db/json',
            help='Répertoire contenant les fichiers JSON'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Supprime toutes les données avant l\'import'
        )

    def handle(self, *args, **options):
        json_dir = options['json_dir']
        
        if options['clear']:
            self.stdout.write(self.style.WARNING('Suppression des données existantes...'))
            self.clear_data()
        
        self.stdout.write(self.style.SUCCESS('Début de l\'import des données...'))
        
        try:
            # Ordre d'import important pour respecter les dépendances
            # On n'utilise pas transaction.atomic() pour permettre de garder les données même en cas d'erreur partielle
            self.import_categories(json_dir)
            self.import_subcategories(json_dir)
            self.import_subcategory_categories(json_dir)
            self.import_tools(json_dir)
            self.import_tool_categories(json_dir)
            self.import_formations(json_dir)
            self.import_modules(json_dir)
            self.import_users(json_dir)
            self.import_user_progress(json_dir)
                
            self.stdout.write(self.style.SUCCESS('Import terminé avec succès!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Erreur lors de l\'import: {str(e)}'))
            self.stdout.write(self.style.WARNING('Les données importées avant l\'erreur ont été conservées.'))
            # Ne pas raise pour permettre de continuer

    def clear_data(self):
        """Supprime toutes les données dans l'ordre inverse des dépendances"""
        CompletedModule.objects.all().delete()
        UserFormationProgress.objects.all().delete()
        Module.objects.all().delete()
        Formation.objects.all().delete()
        User.objects.all().delete()
        AIFinderToolSubCategory.objects.all().delete()
        AIFinderToolMainCategory.objects.all().delete()
        AIFinderTool.objects.all().delete()
        AIFinderSubCategoryCategory.objects.all().delete()
        AIFinderSubCategory.objects.all().delete()
        AIFinderCategory.objects.all().delete()

    def load_json(self, json_dir, filename):
        """Charge un fichier JSON"""
        filepath = os.path.join(json_dir, filename)
        if not os.path.exists(filepath):
            self.stdout.write(self.style.WARNING(f'Fichier non trouvé: {filepath}'))
            return []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def parse_datetime(self, dt_str):
        """Parse une date depuis une string"""
        if not dt_str:
            return None
        return parse_datetime(dt_str)

    def import_categories(self, json_dir):
        """Importe les catégories IA Finder"""
        self.stdout.write('Import des catégories...')
        data = self.load_json(json_dir, 'iafinder_aifindercategory.json')
        
        if not data:
            return
        
        # Supprimer les catégories existantes avec ces IDs
        existing_ids = [item['id'] for item in data]
        AIFinderCategory.objects.filter(id__in=existing_ids).delete()
        
        # Créer toutes les catégories en une fois
        categories = []
        for item in data:
            categories.append(AIFinderCategory(
                id=item['id'],
                name=item['name'],
                slug=item['slug'],
                description=item.get('description', ''),
                icon=item.get('icon'),
                color=item.get('color'),
                order=item.get('order', 0),
                is_active=item.get('is_active', True),
                created_at=self.parse_datetime(item.get('created_at')),
                updated_at=self.parse_datetime(item.get('updated_at')),
            ))
        
        AIFinderCategory.objects.bulk_create(categories, ignore_conflicts=False)
        self.stdout.write(self.style.SUCCESS(f'  {len(data)} catégories importées'))

    def import_subcategories(self, json_dir):
        """Importe les sous-catégories IA Finder"""
        self.stdout.write('Import des sous-catégories...')
        data = self.load_json(json_dir, 'iafinder_aifindersubcategory.json')
        
        if not data:
            return
        
        existing_ids = [item['id'] for item in data]
        AIFinderSubCategory.objects.filter(id__in=existing_ids).delete()
        
        subcategories = []
        for item in data:
            subcategories.append(AIFinderSubCategory(
                id=item['id'],
                name=item['name'],
                slug=item['slug'],
                description=item.get('description', ''),
                icon=item.get('icon'),
                color=item.get('color'),
                order=item.get('order', 0),
                is_active=item.get('is_active', True),
                created_at=self.parse_datetime(item.get('created_at')),
                updated_at=self.parse_datetime(item.get('updated_at')),
            ))
        
        AIFinderSubCategory.objects.bulk_create(subcategories, ignore_conflicts=False)
        self.stdout.write(self.style.SUCCESS(f'  {len(data)} sous-catégories importées'))

    def import_subcategory_categories(self, json_dir):
        """Importe les relations sous-catégories / catégories"""
        self.stdout.write('Import des relations sous-catégories / catégories...')
        data = self.load_json(json_dir, 'iafinder_aifindersubcategory_categories.json')
        
        if not data:
            return
        
        # Supprimer les relations existantes
        AIFinderSubCategoryCategory.objects.all().delete()
        
        # Créer toutes les relations en une fois
        relations = []
        for item in data:
            try:
                subcategory = AIFinderSubCategory.objects.get(id=item['aifindersubcategory_id'])
                category = AIFinderCategory.objects.get(id=item['aifindercategory_id'])
                relations.append(AIFinderSubCategoryCategory(
                    subcategory=subcategory,
                    category=category
                ))
            except (AIFinderSubCategory.DoesNotExist, AIFinderCategory.DoesNotExist):
                self.stdout.write(self.style.WARNING(
                    f'  Relation ignorée: subcategory_id={item["aifindersubcategory_id"]}, '
                    f'category_id={item["aifindercategory_id"]}'
                ))
        
        AIFinderSubCategoryCategory.objects.bulk_create(relations, ignore_conflicts=True)
        self.stdout.write(self.style.SUCCESS(f'  {len(relations)} relations importées'))

    def import_tools(self, json_dir):
        """Importe les outils IA Finder"""
        self.stdout.write('Import des outils IA...')
        data = self.load_json(json_dir, 'iafinder_aifindertool.json')
        
        if not data:
            return
        
        existing_ids = [item['id'] for item in data]
        AIFinderTool.objects.filter(id__in=existing_ids).delete()
        
        tools = []
        for item in data:
            tools.append(AIFinderTool(
                id=item['id'],
                name=item['name'],
                slug=item['slug'],
                description=item.get('description', ''),
                content=item.get('content', ''),
                url=item.get('url', ''),
                logo=item.get('logo'),
                image=item.get('image'),
                video_url=item.get('video_url'),
                plan=item.get('plan', ''),
                price=item.get('price', ''),
                pricing_model=item.get('pricing_model', ''),
                promo=item.get('promo'),
                status=item.get('status', ''),
                verified=item.get('verified', False),
                is_published=item.get('is_published', True),
                favorites_count=item.get('favorites_count', 0),
                meta_title=item.get('meta_title'),
                meta_description=item.get('meta_description'),
                tags=item.get('tags', []),
                created_at=self.parse_datetime(item.get('created_at')),
                updated_at=self.parse_datetime(item.get('updated_at')),
            ))
        
        AIFinderTool.objects.bulk_create(tools, ignore_conflicts=False)
        self.stdout.write(self.style.SUCCESS(f'  {len(data)} outils importés'))

    def import_tool_categories(self, json_dir):
        """Importe les relations outils / catégories et sous-catégories"""
        self.stdout.write('Import des relations outils / catégories...')
        
        # Relations avec catégories principales
        main_data = self.load_json(json_dir, 'iafinder_aifindertool_main_categories.json')
        main_relations = []
        for item in main_data:
            try:
                tool = AIFinderTool.objects.get(id=item['aifindertool_id'])
                category = AIFinderCategory.objects.get(id=item['aifindercategory_id'])
                main_relations.append(AIFinderToolMainCategory(
                    tool=tool,
                    category=category
                ))
            except (AIFinderTool.DoesNotExist, AIFinderCategory.DoesNotExist):
                self.stdout.write(self.style.WARNING(
                    f'  Relation ignorée: tool_id={item["aifindertool_id"]}, '
                    f'category_id={item["aifindercategory_id"]}'
                ))
        
        # Relations avec sous-catégories
        sub_data = self.load_json(json_dir, 'iafinder_aifindertool_sub_categories.json')
        sub_relations = []
        for item in sub_data:
            try:
                tool = AIFinderTool.objects.get(id=item['aifindertool_id'])
                subcategory = AIFinderSubCategory.objects.get(id=item['aifindersubcategory_id'])
                sub_relations.append(AIFinderToolSubCategory(
                    tool=tool,
                    subcategory=subcategory
                ))
            except (AIFinderTool.DoesNotExist, AIFinderSubCategory.DoesNotExist):
                self.stdout.write(self.style.WARNING(
                    f'  Relation ignorée: tool_id={item["aifindertool_id"]}, '
                    f'subcategory_id={item["aifindersubcategory_id"]}'
                ))
        
        AIFinderToolMainCategory.objects.bulk_create(main_relations, ignore_conflicts=True)
        AIFinderToolSubCategory.objects.bulk_create(sub_relations, ignore_conflicts=True)
        
        self.stdout.write(self.style.SUCCESS(
            f'  {len(main_relations)} relations catégories principales, '
            f'{len(sub_relations)} relations sous-catégories importées'
        ))

    def import_formations(self, json_dir):
        """Importe les formations"""
        self.stdout.write('Import des formations...')
        data = self.load_json(json_dir, 'formation_formation.json')
        
        if not data:
            return
        
        existing_ids = [item['id'] for item in data]
        Formation.objects.filter(id__in=existing_ids).delete()
        
        formations = []
        for item in data:
            formations.append(Formation(
                id=item['id'],
                title=item['title'],
                description=item.get('description', ''),
                icon=item.get('icon'),
                icon_emoji=item.get('icon_emoji'),
                duration=item.get('duration'),
                is_active=item.get('is_active', True),
                stripe_price_id=item.get('stripe_price_id'),
                created_at=self.parse_datetime(item.get('created_at')),
                updated_at=self.parse_datetime(item.get('updated_at')),
            ))
        
        Formation.objects.bulk_create(formations, ignore_conflicts=False)
        self.stdout.write(self.style.SUCCESS(f'  {len(data)} formations importées'))

    def import_modules(self, json_dir):
        """Importe les modules"""
        self.stdout.write('Import des modules...')
        data = self.load_json(json_dir, 'formation_module.json')
        
        if not data:
            return
        
        existing_ids = [item['id'] for item in data]
        Module.objects.filter(id__in=existing_ids).delete()
        
        modules = []
        for item in data:
            try:
                formation = Formation.objects.get(id=item['formation_id'])
                modules.append(Module(
                    id=item['id'],
                    formation=formation,
                    title=item['title'],
                    content=item.get('content', ''),
                    order=item.get('order', 0),
                    difficulty=item.get('difficulty'),
                    duration=item.get('duration'),
                    is_active=item.get('is_active', True),
                    created_at=self.parse_datetime(item.get('created_at')),
                    updated_at=self.parse_datetime(item.get('updated_at')),
                ))
            except Formation.DoesNotExist:
                self.stdout.write(self.style.WARNING(
                    f'  Module ignoré: formation_id={item["formation_id"]} non trouvé'
                ))
        
        Module.objects.bulk_create(modules, ignore_conflicts=False)
        self.stdout.write(self.style.SUCCESS(f'  {len(modules)} modules importés'))

    def import_users(self, json_dir):
        """Importe les utilisateurs"""
        self.stdout.write('Import des utilisateurs...')
        data = self.load_json(json_dir, 'api_user.json')
        
        if not data:
            return
        
        self.stdout.write(f'  {len(data)} utilisateurs à importer (cela peut prendre du temps)...')
        
        # Vérifier quels utilisateurs sont déjà importés pour éviter de les réimporter
        # On ne supprime PAS les utilisateurs existants pour éviter toute perte de données
        self.stdout.write('  Vérification des utilisateurs déjà importés...')
        imported_ids_set = set()
        check_batch_size = 500
        all_ids = [item['id'] for item in data]
        for i in range(0, len(all_ids), check_batch_size):
            batch_ids = all_ids[i:i+check_batch_size]
            imported_ids_set.update(User.objects.filter(id__in=batch_ids).values_list('id', flat=True))
        
        # Filtrer les données pour ne traiter que les utilisateurs non encore importés
        data_to_import = [item for item in data if item['id'] not in imported_ids_set]
        
        if imported_ids_set:
            self.stdout.write(f'  {len(imported_ids_set)} utilisateurs déjà importés seront ignorés (conservés).')
        
        if not data_to_import:
            self.stdout.write(self.style.SUCCESS('  Tous les utilisateurs sont déjà importés!'))
            return
        
        self.stdout.write(f'  {len(data_to_import)} nouveaux utilisateurs à importer...')
        data = data_to_import
        
        # Créer par lots avec batch_size plus grand pour optimiser la vitesse
        # Les mots de passe sont déjà hashés dans les données JSON (viennent d'une autre app Django)
        create_batch_size = 1000
        total_users = len(data)
        users_created = 0
        
        for batch_start in range(0, total_users, create_batch_size):
            batch_data = data[batch_start:batch_start+create_batch_size]
            users = []
            
            for item in batch_data:
                # Utiliser le password déjà hashé du JSON, ou un hash par défaut si invalide
                password = item.get('password', '')
                # Vérifier si le password est valide (doit commencer par un algorithme connu)
                if not password or len(password) < 20 or not password.startswith(('pbkdf2_', 'bcrypt_', 'argon2', 'scrypt_')):
                    # Password invalide ou vide, utiliser un hash par défaut
                    from django.contrib.auth.hashers import make_password
                    password = make_password('changeme123')
                
                user = User(
                    id=item['id'],
                    username=item['username'],
                    email=item.get('email', ''),
                    first_name=item.get('first_name', ''),
                    last_name=item.get('last_name', ''),
                    password=password,  # Utiliser le password déjà hashé du JSON
                    is_superuser=item.get('is_superuser', False),
                    is_staff=item.get('is_staff', False),
                    is_active=item.get('is_active', True),
                    is_email_verified=item.get('is_email_verified', False),
                    email_verification_token=item.get('email_verification_token'),
                    reset_code=item.get('reset_code'),
                    reset_code_expires=self.parse_datetime(item.get('reset_code_expires')),
                    stripe_customer_id=item.get('stripe_customer_id'),
                    active_subscription_price_ids=item.get('active_subscription_price_ids', []),
                    purchased_price_ids=item.get('purchased_price_ids', []),
                    ai_favorites=item.get('ai_favorites', []),
                    formation_progress=item.get('formation_progress', {}),
                    daily_image_requests_count=item.get('daily_image_requests_count', 0),
                    daily_requests_count=item.get('daily_requests_count', 0),
                    daily_tokens_used=item.get('daily_tokens_used', 0),
                    last_daily_reset=item.get('last_daily_reset'),
                    last_monthly_reset=item.get('last_monthly_reset'),
                    monthly_image_requests_count=item.get('monthly_image_requests_count', 0),
                    monthly_requests_count=item.get('monthly_requests_count', 0),
                    monthly_tokens_used=item.get('monthly_tokens_used', 0),
                    purchased_images_remaining=item.get('purchased_images_remaining', 0),
                    purchased_tokens_remaining=item.get('purchased_tokens_remaining', 0),
                    profile_picture=item.get('profile_picture'),
                    default_collection_id=item.get('default_collection_id'),
                    date_joined=self.parse_datetime(item.get('date_joined')),
                    last_login=self.parse_datetime(item.get('last_login')),
                )
                users.append(user)
            
            # Créer le lot en une seule opération (beaucoup plus rapide)
            User.objects.bulk_create(users, ignore_conflicts=False, batch_size=create_batch_size)
            users_created += len(users)
            
            # Afficher la progression tous les 5000 utilisateurs
            if users_created % 5000 == 0 or users_created == total_users:
                self.stdout.write(f'  Progression: {users_created}/{total_users} utilisateurs importés...')
        
        self.stdout.write(self.style.SUCCESS(f'  {users_created} utilisateurs importés'))

    def import_user_progress(self, json_dir):
        """Importe la progression des utilisateurs"""
        self.stdout.write('Import de la progression des utilisateurs...')
        
        # Import des progressions
        progress_data = self.load_json(json_dir, 'api_userformationprogress.json')
        if progress_data:
            existing_ids = [item['id'] for item in progress_data]
            UserFormationProgress.objects.filter(id__in=existing_ids).delete()
            
            progressions = []
            for item in progress_data:
                try:
                    user = User.objects.get(id=item['user_id'])
                    formation = Formation.objects.get(id=item['formation_id'])
                    progressions.append(UserFormationProgress(
                        id=item['id'],
                        user=user,
                        formation=formation,
                        started_at=self.parse_datetime(item.get('started_at')),
                        last_activity=self.parse_datetime(item.get('last_activity')),
                    ))
                except (User.DoesNotExist, Formation.DoesNotExist):
                    self.stdout.write(self.style.WARNING(
                        f'  Progression ignorée: user_id={item["user_id"]}, '
                        f'formation_id={item["formation_id"]}'
                    ))
            
            UserFormationProgress.objects.bulk_create(progressions, ignore_conflicts=False)
        
        # Import des modules complétés
        completed_data = self.load_json(json_dir, 'api_userformationprogress_completed_modules.json')
        if completed_data:
            CompletedModule.objects.all().delete()
            
            completed = []
            for item in completed_data:
                try:
                    progress = UserFormationProgress.objects.get(id=item['userformationprogress_id'])
                    module = Module.objects.get(id=item['module_id'])
                    completed.append(CompletedModule(
                        user_formation_progress=progress,
                        module=module
                    ))
                except (UserFormationProgress.DoesNotExist, Module.DoesNotExist):
                    self.stdout.write(self.style.WARNING(
                        f'  Module complété ignoré: progress_id={item["userformationprogress_id"]}, '
                        f'module_id={item["module_id"]}'
                    ))
            
            CompletedModule.objects.bulk_create(completed, ignore_conflicts=True)
        
        self.stdout.write(self.style.SUCCESS(
            f'  {len(progress_data) if progress_data else 0} progressions, '
            f'{len(completed_data) if completed_data else 0} modules complétés importés'
        ))
