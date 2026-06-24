from django.core.management.base import BaseCommand

from core.models import FAQ, Service, Stat

SERVICES = [
    ('Branding & Identité visuelle', "Logos, chartes graphiques et univers de marque qui marquent les esprits.", '◆'),
    ('Création de Logos', "Des logos uniques, mémorables et adaptés à tous les supports.", '✎'),
    ('Social Media Flyers', "Des visuels percutants pensés pour engager sur Instagram, Facebook et au-delà.", '✦'),
    ('Events Flyers', "Affiches et flyers d'événements qui donnent envie d'y être.", '◈'),
    ('Corporate Flyers', "Une communication professionnelle, claire et élégante pour votre entreprise.", '▲'),
    ('Covers Musique', "Pochettes d'albums et covers qui habillent votre son.", '♪'),
    ('Formation & Masterclass', "J'enseigne le design et la création de contenu aux futurs créatifs.", '✸'),
    ('Community Management', "Stratégie de contenu et gestion de communauté pour faire grandir votre marque.", '✺'),
]

FAQS = [
    ("Quels types de projets réalisez-vous ?", "Je couvre l'ensemble de la chaîne visuelle : branding, logos, flyers (social media, événements, corporate), covers musicales, et formation. Si votre projet touche à l'identité visuelle, je peux vous accompagner."),
    ("Quels sont vos délais de livraison ?", "Cela dépend de la complexité du projet. Un logo prend généralement 3 à 5 jours, une charte graphique complète 1 à 2 semaines. Je vous communique toujours un délai précis avant de démarrer."),
    ("Comment se déroule la collaboration ?", "On commence par un échange pour cerner votre vision, puis je propose une direction créative, je conçois, on affine ensemble, et je livre les fichiers finaux prêts à l'emploi."),
    ("Combien coûte une prestation ?", "Chaque projet est unique. Contactez-moi avec votre brief et je vous établis un devis personnalisé, transparent et sans engagement."),
    ("Proposez-vous des formations ?", "Oui ! J'anime des masterclass et formations en design graphique et création de contenu. Plus de 50 étudiants formés à ce jour."),
    ("Dans quels formats livrez-vous les fichiers ?", "Vous recevez vos fichiers dans tous les formats utiles : PNG, JPG, PDF haute résolution, et les fichiers sources (AI, PSD) selon la prestation."),
]

STATS = [
    ('Projets réalisés', 200, 1),
    ("Années d'expérience", 5, 2),
    ('Clients satisfaits', 100, 3),
    ('Étudiants formés', 50, 4),
    ('Projets pilotés', 20, 5),
]


class Command(BaseCommand):
    help = "Remplit la base avec des données de démonstration (services, témoignages, FAQ, stats)."

    def handle(self, *args, **options):
        for i, (title, desc, icon) in enumerate(SERVICES, 1):
            Service.objects.get_or_create(
                title=title,
                defaults={'description': desc, 'icon': icon, 'order': i},
            )
        for i, (q, a) in enumerate(FAQS, 1):
            FAQ.objects.get_or_create(question=q, defaults={'answer': a, 'order': i})
        for label, value, order in STATS:
            Stat.objects.get_or_create(label=label, defaults={'value': value, 'order': order})

        self.stdout.write(self.style.SUCCESS(
            f"Seed terminé : {Service.objects.count()} services, "
            f"{FAQ.objects.count()} FAQ, {Stat.objects.count()} stats. "
            "(Témoignages, projets et partenaires : utilisez import_assets.)"
        ))
