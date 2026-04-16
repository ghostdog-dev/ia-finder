"""
Management command to list images in Google Cloud Storage bucket.

Usage:
    python manage.py list_gcs_images --credentials=path/to/service-account.json
"""

import os
from django.core.management.base import BaseCommand, CommandError
from google.cloud import storage


class Command(BaseCommand):
    help = 'List images in Google Cloud Storage bucket'

    def add_arguments(self, parser):
        parser.add_argument(
            '--credentials',
            type=str,
            default='aliengpt-project-9c6653e0c238.json',
            help='Path to Google Cloud service account JSON file'
        )
        parser.add_argument(
            '--bucket',
            type=str,
            default='aliengpt-media',
            help='GCS bucket name'
        )
        parser.add_argument(
            '--prefix',
            type=str,
            default='media/',
            help='Prefix to filter blobs'
        )

    def handle(self, *args, **options):
        credentials_path = options['credentials']
        bucket_name = options['bucket']
        prefix = options['prefix']

        if not os.path.exists(credentials_path):
            raise CommandError(f'Credentials file not found: {credentials_path}')

        self.stdout.write(self.style.NOTICE(f'Connecting to GCS bucket: {bucket_name}'))
        
        # Initialize GCS client
        client = storage.Client.from_service_account_json(credentials_path)
        bucket = client.bucket(bucket_name)

        # List blobs
        self.stdout.write(self.style.NOTICE(f'\nListing blobs with prefix: {prefix}'))
        
        blobs = bucket.list_blobs(prefix=prefix)
        
        folders = {}
        total_files = 0
        total_size = 0
        
        for blob in blobs:
            # Skip "folders" (blobs ending with /)
            if blob.name.endswith('/'):
                continue
                
            total_files += 1
            total_size += blob.size or 0
            
            # Get folder
            parts = blob.name.split('/')
            if len(parts) > 1:
                folder = '/'.join(parts[:-1])
                if folder not in folders:
                    folders[folder] = {'count': 0, 'size': 0}
                folders[folder]['count'] += 1
                folders[folder]['size'] += blob.size or 0

        # Print summary by folder
        self.stdout.write(self.style.SUCCESS('\n=== Folders Summary ==='))
        for folder, data in sorted(folders.items()):
            size_mb = data['size'] / (1024 * 1024)
            self.stdout.write(f'  {folder}: {data["count"]} files ({size_mb:.2f} MB)')

        total_size_mb = total_size / (1024 * 1024)
        self.stdout.write(self.style.SUCCESS(f'\nTotal: {total_files} files ({total_size_mb:.2f} MB)'))
