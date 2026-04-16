from django.db import migrations


def seed_data(apps, schema_editor):
    # =========================================================================
    # Home Page seed data
    # =========================================================================

    HomeTestimonial = apps.get_model("cms", "HomeTestimonial")
    if not HomeTestimonial.objects.exists():
        HomeTestimonial.objects.bulk_create([
            HomeTestimonial(
                name="Sarah", role="Freelance \u00b7 contenus",
                quote="Je pensais d\u00e9j\u00e0 'conna\u00eetre' ChatGPT... en fait je faisais n'importe quoi. La, j'ai une m\u00e9thode et des prompts qui collent \u00e0 mon business.",
                stars=5, order=1,
            ),
            HomeTestimonial(
                name="Mehdi", role="Ind\u00e9pendant \u00b7 services",
                quote="Le bloc leads/tunnel m'a d\u00e9bloqu\u00e9. J'ai structur\u00e9 mon offre, cr\u00e9\u00e9 un lead magnet, et j'ai enfin des demandes qualifi\u00e9es.",
                stars=5, order=2,
            ),
            HomeTestimonial(
                name="Julie", role="Cr\u00e9atrice",
                quote="C'est concret. Chaque jour je fais 20-30 min et j'applique. R\u00e9sultat : j'\u00e9cris plus vite + je publie plus r\u00e9guli\u00e8rement.",
                stars=5, order=3,
            ),
            HomeTestimonial(
                name="Thomas", role="Salari\u00e9 \u00b7 marketing",
                quote="J'ai aim\u00e9 que \u00e7a marche avec Gemini et Claude aussi. Pas besoin d'\u00eatre 'tech', c'est juste bien expliqu\u00e9.",
                stars=5, order=4,
            ),
            HomeTestimonial(
                name="Ines", role="E-commerce",
                quote="La partie vente/copywriting est sous-cot\u00e9e. J'ai repris mes arguments, mes objections, et mes pages \u2014 conversion en hausse.",
                stars=5, order=5,
            ),
            HomeTestimonial(
                name="Romain", role="Entrepreneur",
                quote="Les mod\u00e8les + checklists font gagner un temps \u00e9norme. Et IA Finder m'aide \u00e0 garder une 'biblioth\u00e8que' propre.",
                stars=5, order=6,
            ),
        ])

    HomeGuideCard = apps.get_model("cms", "HomeGuideCard")
    if not HomeGuideCard.objects.exists():
        HomeGuideCard.objects.bulk_create([
            HomeGuideCard(
                category="Prompting",
                title="Comment briefer une IA pour obtenir de vrais r\u00e9sultats ?",
                description="Une m\u00e9thode simple pour \u00e9viter les r\u00e9ponses floues : contexte, objectif, contraintes, format, exemples.",
                read_time="6 min", link="/blog", order=1,
            ),
            HomeGuideCard(
                category="Business",
                title="Lead magnet + s\u00e9quence email : le combo qui convertit",
                description="Structure, exemples et checklist pour mettre en place un syst\u00e8me simple qui transforme le trafic en contacts qualifi\u00e9s.",
                read_time="8 min", link="/blog", order=2,
            ),
            HomeGuideCard(
                category="Productivit\u00e9",
                title="Organiser ses outils IA : biblioth\u00e8que, favoris, workflows",
                description="La m\u00e9thode pour ne plus se disperser : trier, enregistrer, r\u00e9utiliser et standardiser les meilleurs prompts.",
                read_time="7 min", link="/blog", order=3,
            ),
        ])

    HomeHowItWorksStep = apps.get_model("cms", "HomeHowItWorksStep")
    if not HomeHowItWorksStep.objects.exists():
        HomeHowItWorksStep.objects.bulk_create([
            HomeHowItWorksStep(
                title="Choisissez le bon outil",
                description="IA Finder vous aide \u00e0 comparer rapidement (texte, image, audio, productivit\u00e9, business) et \u00e0 trouver le meilleur outil qui s'adapte \u00e0 votre besoin.",
                order=1,
            ),
            HomeHowItWorksStep(
                title="Appliquez la m\u00e9thode 30 jours",
                description="Un module court et actionnable pour int\u00e9grer les Prompts, classification et mise en \u0153uvre pratique dans vos projets.",
                order=2,
            ),
            HomeHowItWorksStep(
                title="Obtenez des r\u00e9sultats mesurables",
                description="Plus de productivit\u00e9, plus de ventes, des outils tels que les mails, les offres, un syst\u00e8me optimis\u00e9 gr\u00e2ce \u00e0 l'IA.",
                order=3,
            ),
        ])

    # =========================================================================
    # Formation Page seed data
    # =========================================================================

    FormationTargetAudience = apps.get_model("cms", "FormationTargetAudience")
    if not FormationTargetAudience.objects.exists():
        FormationTargetAudience.objects.bulk_create([
            FormationTargetAudience(
                icon_name="Briefcase",
                title="Freelances & ind\u00e9pendants",
                description="Vous voulez aller plus vite, produire du contenu en continu, automatiser la prospection et vos t\u00e2ches clients.",
                order=1,
            ),
            FormationTargetAudience(
                icon_name="Building2",
                title="Entrepreneurs & dirigeants",
                description="Vous cherchez \u00e0 int\u00e9grer l'IA pour scaler vos process, cr\u00e9er des offres, documenter vos process et d\u00e9l\u00e9guer \u00e0 l'IA.",
                order=2,
            ),
            FormationTargetAudience(
                icon_name="Palette",
                title="Salari\u00e9s & cr\u00e9ateurs",
                description="Vous \u00eates cr\u00e9ateur, artiste, sc\u00e9nariste, r\u00e9dacteur, d\u00e9veloppeur, coach \u2014 vous voulez l'IA pour cr\u00e9er mieux, plus vite.",
                order=3,
            ),
        ])

    FormationTimelinePhase = apps.get_model("cms", "FormationTimelinePhase")
    if not FormationTimelinePhase.objects.exists():
        FormationTimelinePhase.objects.bulk_create([
            FormationTimelinePhase(
                days="J1-7",
                title="Bases solides + productivit\u00e9 explosive",
                description="On pose les fondations et on installe le \"setup IA\" qu'il te faut.",
                color="border-blue-500/30", dot_color="bg-blue-500",
                badges=[
                    {"label": "Prompts", "detail": "Structures"},
                    {"label": "Setup IA", "detail": "Optimis\u00e9"},
                ],
                bullets=[
                    "Comprendre et te faire comprendre par l'IA sans confusion inutile.",
                    "Cr\u00e9er des prompts \"parfaits\" pour des r\u00e9ponses actionnables.",
                    "Mettre en place une organisation (templates, docs, checklists).",
                    "Utiliser l'IA pour id\u00e9er, prioriser et ex\u00e9cuter.",
                ],
                link_label="Comp\u00e9tences valid\u00e9es", order=1,
            ),
            FormationTimelinePhase(
                days="J8-14",
                title="Cr\u00e9ation de contenu ultra-rapide & multicanal",
                description="Transformer une id\u00e9e en contenus adapt\u00e9s \u00e0 LinkedIn, TikTok, YouTube, newsletters...",
                color="border-cyan-500/30", dot_color="bg-cyan-500",
                badges=[
                    {"label": "Posts", "detail": "Scripts courts"},
                    {"label": "Emails", "detail": "S\u00e9quences"},
                    {"label": "Vid\u00e9os", "detail": "Scripts long"},
                    {"label": "Visuels", "detail": "IA images"},
                ],
                bullets=[
                    "R\u00e9diger, filmer et rep\u00e9rer du contenu diff\u00e9renciant.",
                    "Scripts vid\u00e9o (TikTok/Reel/YouTube) en quelques minutes.",
                    "S\u00e9quences email & newsletters sans prise de t\u00eate.",
                    "Visuels IA : canva/midj, infographies, carrousels.",
                ],
                link_label="Livrables pr\u00eats", order=2,
            ),
            FormationTimelinePhase(
                days="J15-21",
                title="G\u00e9n\u00e9ration de leads & tunnels qui convertissent",
                description="Connecter ton offre au march\u00e9, qualifier les leads.",
                color="border-indigo-500/30", dot_color="bg-indigo-500",
                badges=[
                    {"label": "Lead magnet", "detail": "Templates"},
                    {"label": "Page capture", "detail": "Optimis\u00e9e"},
                    {"label": "Emails", "detail": "S\u00e9quences"},
                ],
                bullets=[
                    "Cr\u00e9er des lead magnets (guides, checklists, mini formations).",
                    "Pages de capture + copywriting orient\u00e9 conversion.",
                    "S\u00e9quences emails de bienvenue & d'offre exclusive.",
                    "Prospection froide : scripts + variantes + relances.",
                ],
                link_label="Tunnel en place", order=3,
            ),
            FormationTimelinePhase(
                days="J22-27",
                title="Ventes & closing",
                description="Optimiser ton offre, tes messages et tes pages.",
                color="border-emerald-500/30", dot_color="bg-emerald-500",
                badges=[
                    {"label": "Arguments", "detail": "Structur\u00e9s"},
                    {"label": "Objections", "detail": "Trait\u00e9es"},
                    {"label": "Ads", "detail": "Scripts"},
                    {"label": "Scripts", "detail": "Closing"},
                ],
                bullets=[
                    "Argumentaires b\u00e9ton : Cr\u00e9ation / FABA / angles + variantes.",
                    "Scripts de closing & r\u00e9ponses aux objections.",
                    "Identifier les frictions et corriger ton offre.",
                ],
                link_label="Conversions", order=4,
            ),
            FormationTimelinePhase(
                days="J28-30",
                title="Scaling & automatisation",
                description="Mettre en place un syst\u00e8me scalable.",
                color="border-green-500/30", dot_color="bg-green-500",
                badges=[
                    {"label": "CRM", "detail": "Centralis\u00e9"},
                    {"label": "Tracking", "detail": "KPI"},
                    {"label": "Automatisations", "detail": "Workflows"},
                ],
                bullets=[
                    "CRM + suivi conversions/leads/pipelines en auto.",
                    "Tracking revenus, chiffre, marges & finances.",
                    "Workflows IA pour aff\u00fbter le suivi automatique.",
                    "Plan 90 jours pour garder le rythme apr\u00e8s la formation.",
                ],
                link_label="Syst\u00e8me en place", order=5,
            ),
        ])

    FormationTestimonial = apps.get_model("cms", "FormationTestimonial")
    if not FormationTestimonial.objects.exists():
        FormationTestimonial.objects.bulk_create([
            FormationTestimonial(
                name="Mathieu R.", role="Freelance SEO / copywriter",
                quote="Franchement, la formation m'a ouvert les yeux. Je structure mes prompts autrement, le contenu part 4x plus vite.",
                stars=5, order=1,
            ),
            FormationTestimonial(
                name="Lucie M.", role="Consultante marketing digital",
                quote="J'avais d\u00e9j\u00e0 test\u00e9 ChatGPT mais sans m\u00e9thode. Cette formation m'a donn\u00e9 un vrai cadre. J'ai trouv\u00e9 des leads en 3 jours.",
                stars=5, order=2,
            ),
            FormationTestimonial(
                name="Karim B.", role="Fondateur d'une agence e-commerce",
                quote="En tant que dirigeant, je n'avais pas le temps de me former. L\u00e0, 30 minutes par jour, c'est net et pr\u00e9cis.",
                stars=5, order=3,
            ),
            FormationTestimonial(
                name="Sandra L.", role="Coach bien-\u00eatre",
                quote="Je partais de z\u00e9ro. En 1 semaine j'avais d\u00e9j\u00e0 une newsletter, un lead magnet et une page de capture.",
                stars=5, order=4,
            ),
            FormationTestimonial(
                name="Thomas D.", role="D\u00e9veloppeur freelance",
                quote="J'ai tout test\u00e9. Udemy, YouTube gratos... Rien \u00e0 voir. Ici c'est actionnable d\u00e8s la fin du module.",
                stars=5, order=5,
            ),
            FormationTestimonial(
                name="\u00c9lodie P.", role="Cr\u00e9atrice de contenu",
                quote="Ma plus grande claque. J'utilisais l'IA comme un jouet, maintenant c'est mon assistant business.",
                stars=5, order=6,
            ),
        ])

    FormationFAQ = apps.get_model("cms", "FormationFAQ")
    if not FormationFAQ.objects.exists():
        FormationFAQ.objects.bulk_create([
            FormationFAQ(
                question="Je suis d\u00e9butant(e) avec l'IA, c'est pour moi ?",
                answer="Oui. On part de z\u00e9ro, sans code, sans jargon, avec des exercices et des prompts pr\u00eats \u00e0 l'emploi.",
                order=1,
            ),
            FormationFAQ(
                question="Combien de temps par jour ?",
                answer="En 20-30 minutes par jour, vous avancez \u00e0 un rythme efficace. Les modules sont courts et con\u00e7us pour aller droit au but.",
                order=2,
            ),
            FormationFAQ(
                question="Je dois payer ChatGPT Plus ou Gemini Pro ?",
                answer="Non. Toutes les applications fonctionnent avec les versions gratuites de ChatGPT/Gemini.",
                order=3,
            ),
            FormationFAQ(
                question="Il y a un abonnement ?",
                answer="Non. Paiement unique de 49,90 euros. Vous acc\u00e9dez \u00e0 la formation \u00e0 vie, y compris les mises \u00e0 jour.",
                order=4,
            ),
            FormationFAQ(
                question="Et si je n'ai pas encore d'id\u00e9e business ?",
                answer="La formation marche \u00e0 outiller et \u00e0 objectifs. M\u00eame ind\u00e9cis(e), tu gagnes en efficacit\u00e9.",
                order=5,
            ),
        ])

    FormationWhatYouGetCard = apps.get_model("cms", "FormationWhatYouGetCard")
    if not FormationWhatYouGetCard.objects.exists():
        FormationWhatYouGetCard.objects.bulk_create([
            FormationWhatYouGetCard(
                number="1",
                title="30 modules courts & actionnables",
                description="Objectif pr\u00e9cis + exemples + prompts \u00e0 copier-coller. Tu peux suivre jour par jour ou \u00e0 ton rythme.",
                order=1,
            ),
            FormationWhatYouGetCard(
                number="2",
                title="Bo\u00eete \u00e0 outils IA organis\u00e9e",
                description="Prompts, checklists, mod\u00e8les et templates rang\u00e9s pour retrouver vite ce qui marche et le r\u00e9utiliser.",
                order=2,
            ),
            FormationWhatYouGetCard(
                number="3",
                title="Plan d'action (90 jours)",
                description="Tu termines avec une roadmap pour continuer : contenus, leads, ventes, automatisations, sans dispersion.",
                order=3,
            ),
        ])


def reverse_seed(apps, schema_editor):
    """Delete seed data on reverse migration."""
    for model_name in [
        "HomeTestimonial", "HomeGuideCard", "HomeHowItWorksStep",
        "FormationTargetAudience", "FormationTimelinePhase",
        "FormationTestimonial", "FormationFAQ", "FormationWhatYouGetCard",
    ]:
        Model = apps.get_model("cms", model_name)
        Model.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("cms", "0002_homepagecontent_alternatives_preview_tools_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_data, reverse_seed),
    ]
