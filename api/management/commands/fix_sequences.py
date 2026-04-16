"""
Commande Django pour réinitialiser toutes les séquences PostgreSQL.

Cette commande est utile après avoir importé des données avec des IDs fixes
(via SQL dump ou scripts) sans mettre à jour les séquences.

Usage:
    python manage.py fix_sequences
    
L'erreur typique que cela résout:
    psycopg2.errors.UniqueViolation: duplicate key value violates unique constraint "xxx_pkey"
    DETAIL: Key (id)=(X) already exists.
"""

from django.core.management.base import BaseCommand
from django.db import connection
import os


class Command(BaseCommand):
    help = 'Réinitialise toutes les séquences PostgreSQL pour éviter les erreurs de contrainte unique'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Affiche les commandes SQL sans les exécuter',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        # Chemin vers le script SQL
        sql_file_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
            'fix_sequences.sql'
        )
        
        if not os.path.exists(sql_file_path):
            self.stdout.write(self.style.ERROR(f'Fichier SQL introuvable: {sql_file_path}'))
            return
        
        # Lire le script SQL
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        if dry_run:
            self.stdout.write(self.style.WARNING('=== MODE DRY RUN - Aucune modification ne sera effectuée ===\n'))
            self.stdout.write(sql_content)
            return
        
        # Exécuter le script SQL
        self.stdout.write(self.style.SUCCESS('Réinitialisation des séquences PostgreSQL...'))
        
        try:
            with connection.cursor() as cursor:
                # Diviser le script en commandes individuelles
                # et exécuter chaque SELECT setval() séparément
                commands = [cmd.strip() for cmd in sql_content.split(';') if cmd.strip() and not cmd.strip().startswith('--')]
                
                success_count = 0
                for cmd in commands:
                    if cmd.startswith('SELECT'):
                        try:
                            cursor.execute(cmd)
                            result = cursor.fetchone()
                            if result:
                                success_count += 1
                                # Extraire le nom de la table de la commande
                                if 'FROM' in cmd:
                                    table_name = cmd.split('FROM')[1].strip().split()[0]
                                    self.stdout.write(f'  ✓ Séquence réinitialisée pour: {table_name}')
                        except Exception as e:
                            # Ignorer les erreurs pour les tables qui n'existent pas
                            if 'does not exist' not in str(e):
                                self.stdout.write(self.style.WARNING(f'  ⚠ Avertissement: {str(e)[:100]}'))
                
                self.stdout.write(self.style.SUCCESS(f'\n✓ {success_count} séquences réinitialisées avec succès!'))
                self.stdout.write(self.style.SUCCESS('Les modifications dans l\'admin Django devraient maintenant fonctionner.'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Erreur lors de l\'exécution du script SQL: {str(e)}'))
            raise
