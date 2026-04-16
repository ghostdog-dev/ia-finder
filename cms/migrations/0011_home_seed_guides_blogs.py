"""
Seed : sélectionne 3 articles de blog publiés pour la section « Guides »
de la page d'accueil (au lieu des cartes HomeGuideCard hardcodées).
"""
from django.db import migrations


def seed_guides_blogs(apps, schema_editor):
    HomePageContent = apps.get_model("cms", "HomePageContent")
    Blog = apps.get_model("api", "Blog")

    page, _ = HomePageContent.objects.get_or_create(pk=1)
    if page.guides_featured_blogs.exists():
        return

    blogs = list(Blog.objects.filter(is_published=True).order_by("-id")[:3])
    if blogs:
        page.guides_featured_blogs.set(blogs)


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [("cms", "0010_home_guides_featured_blogs")]
    operations = [migrations.RunPython(seed_guides_blogs, reverse_code=noop)]
