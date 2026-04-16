from django.urls import path
from . import views

urlpatterns = [
    path("all/", views.cms_all, name="cms-all"),
    path("home/", views.home_content, name="cms-home"),
    path("formation/", views.formation_content, name="cms-formation"),
    path("blog/", views.blog_content, name="cms-blog"),
    path("partners/", views.partners_content, name="cms-partners"),
    path("alternatives/", views.alternatives_content, name="cms-alternatives"),
    path("ia-finder/", views.ia_finder_content, name="cms-ia-finder"),
    path("globals/", views.globals_content, name="cms-globals"),
]
