import os
import pandas as pd
from django.core.management.base import BaseCommand
from movies.models import Movie
from django.conf import settings

class Command(BaseCommand):
    help = "Load movies from Excel"

    def handle(self, *args, **kwargs):
        file_path = os.path.join(settings.BASE_DIR, 'movies', 'real_movies_sample (1).xlsx')

        df = pd.read_excel(file_path)

        for _, row in df.iterrows():
            Movie.objects.get_or_create(
                title=row['Title'],
                defaults={
                    'description': row['Description'],
                    'image_url': row['ImageUrl']
                }
            )

        self.stdout.write(self.style.SUCCESS("Movies imported successfully!"))
