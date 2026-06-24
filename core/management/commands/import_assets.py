"""
Importe les vrais contenus de Justin Dagba :
- Réalisations (MES REALISATIONS/*)        -> Project (+ dimensions extraites)
- Avis clients (CLIENTS/AVIS CLIENTS/*)    -> Testimonial (+ avatars)
- Logos partenaires (CLIENTS/LOGOS ...)    -> Partner
- Photos de Justin (RESSOURCES/PHOTOS ...) -> static/img (hero + about)

Les images sont redimensionnées / optimisées au passage.
Usage : python manage.py import_assets [--reset]
"""
import io
import re
import unicodedata
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from PIL import Image, ImageOps

from core.models import Partner, Project, Testimonial

SRC = settings.BASE_DIR.parent  # .../justin_dagba

# Dossier de réalisation -> (clé catégorie, libellé pour le titre)
CATEGORY_MAP = {
    'Branding': 'branding',
    'Logos': 'logo',
    'Social Media': 'social',
    'Events': 'event',
    'Coorporate Design': 'corporate',
    'Sortie de Musique': 'music',
    'Formations & Masterclass': 'formation',
    'Divers': 'divers',
}

# Combien de projets « featured » par catégorie pour la home
FEATURED_PER_CAT = {'branding': 1, 'logo': 1, 'social': 1, 'event': 1, 'corporate': 1, 'music': 1}

IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp')

TESTIMONIALS = [
    ("IDOHOU Sandé Augustin", "Développeur Full Stack",
     "Justin est un graphiste avec qui j'ai eu un réel plaisir de collaborer. Créatif, réactif et toujours à l'écoute, il comprend rapidement les besoins et livre un travail soigné, professionnel et efficace. Je le recommande sans hésitation pour tout projet nécessitant rigueur et créativité.",
     "Augustin IDOHOU.jpeg"),
    ("Princélu GBÈNONVI", "Entrepreneur",
     "J'ai fait appel à Justin à plusieurs reprises, notamment pour des montages vidéo et des affiches publicitaires, et le résultat a toujours été impeccable. Au-delà de sa créativité et de sa perspicacité, il s'investit pleinement dans chaque projet et apporte des recommandations stratégiques pertinentes qui font réellement la différence.",
     "Princelu GBENONVI.jpeg"),
    ("Secondine Mayenne AGOSSOU", "Journaliste & CEO, Naya Produits",
     "Justin a réalisé le montage vidéo de contenus pour mon entreprise spécialisée dans la vente de farines et packs de bouillies. Il a su mettre en valeur mes produits avec créativité et professionnalisme. J'ai particulièrement apprécié sa capacité à comprendre l'univers de la marque et à le traduire visuellement. Je le recommande vivement.",
     "Secondine AGOSSOU.jpeg"),
    ("Gilles ADJAÏ", "Créateur de Contenus & Spécialiste en Valorisation Digitale",
     "Justin est un créatif d'exception. Que ce soit en graphisme ou en montage vidéo, il m'a véritablement impressionné par la qualité de son travail, sa maîtrise et son sens du détail. Son approche artistique apporte une réelle valeur ajoutée aux projets.",
     "Gilles ADJAI.jpeg"),
    ("Nadjim MALADE", "Ledanko Media Inc",
     "Nous collaborons régulièrement avec Justin sur des projets de branding et de design visuel. Son sens stratégique, sa capacité d'adaptation et son respect rigoureux des délais font de lui un partenaire de confiance. Il comprend rapidement les enjeux et apporte des solutions créatives parfaitement alignées avec nos standards professionnels.",
     "Nandjim MALADE 4.jpg"),
    ("Véronique KINTOSSOU", "Chef Projet Marketing & Events",
     "Dans le cadre de l'exposition du festival COTONOU BARBECUE 2025, Justin s'est distingué par son dynamisme, sa réactivité et son professionnalisme exemplaire. Son sens des responsabilités, sa ponctualité et sa loyauté font de lui un collaborateur fiable et précieux. Des qualités devenues rares dans le milieu professionnel.",
     "Véronique KINTOSSOU.jpeg"),
    ("Mohamed Idriss Ibrahim", "Digital Manager MTN Bénin · RM Social Media Room Africa",
     "Nous avons eu le plaisir de collaborer avec Justin Dagba en tant que créateur de contenus, et son professionnalisme a été remarquable. Créatif, réactif et rigoureux, il a su traduire nos objectifs en contenus authentiques et engageants, parfaitement alignés avec notre identité de marque. Un créateur impliqué, fiable et résolument orienté résultats.",
     "Mohamed Idiss Ibrahim.jpg"),
]

PARTNER_NAMES = {
    'Logo ASI TECH.png': 'ASI Tech',
    'LOGO De LVB.png': 'LVB',
    'Logo club des CM.jpg': 'Club des CM',
    'royal bbq logo transparent v5.png': 'Royal BBQ',
    'logo_of_zegriot-removebg-preview.png': 'Zegriot',
    'MOA LOGO BLANC-02.png': 'MOA',
}

# Photos de Justin -> fichiers statiques
JUSTIN_PHOTOS = [
    ('0Y1A1833.JPG', 'justin-hero.jpg', 1500),
    ('j_2-01.jpeg', 'justin-about.jpg', 1100),
]


def _open(path):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    return im


def _to_jpeg(im, max_size):
    im = im.convert('RGB') if im.mode != 'RGB' else im
    im.thumbnail((max_size, max_size), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format='JPEG', quality=82, optimize=True, progressive=True)
    return buf.getvalue(), im.width, im.height


def _square_jpeg(im, size):
    im = ImageOps.exif_transpose(im)
    im = ImageOps.fit(im.convert('RGB'), (size, size), Image.LANCZOS, centering=(0.5, 0.35))
    buf = io.BytesIO()
    im.save(buf, format='JPEG', quality=85, optimize=True)
    return buf.getvalue()


def _logo_png(im, max_size):
    im.thumbnail((max_size, max_size), Image.LANCZOS)
    if im.mode not in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
    buf = io.BytesIO()
    im.save(buf, format='PNG', optimize=True)
    return buf.getvalue()


def slugify_ascii(value):
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode()
    value = re.sub(r'[^\w]+', '-', value).strip('-').lower()
    return value or 'img'


class Command(BaseCommand):
    help = "Importe les réalisations, avis clients, partenaires et photos de Justin."

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true',
                            help="Supprime les projets/témoignages/partenaires existants avant import.")

    def handle(self, *args, **opts):
        if opts['reset']:
            Project.objects.all().delete()
            Testimonial.objects.all().delete()
            Partner.objects.all().delete()
            self.stdout.write(self.style.WARNING("Données existantes supprimées."))

        self.import_projects()
        self.import_testimonials()
        self.import_partners()
        self.import_justin_photos()
        self.stdout.write(self.style.SUCCESS("Import terminé."))

    # ---- Réalisations ----
    def import_projects(self):
        base = SRC / 'MES REALISATIONS'
        total = 0
        for folder, cat in CATEGORY_MAP.items():
            d = base / folder
            if not d.is_dir():
                continue
            files = sorted(p for p in d.iterdir()
                           if p.is_file() and p.suffix.lower() in IMG_EXT)
            featured_left = FEATURED_PER_CAT.get(cat, 0)
            for i, src in enumerate(files, 1):
                title = f"{folder} {i:02d}"
                if Project.objects.filter(title=title).exists():
                    continue
                try:
                    data, w, h = _to_jpeg(_open(src), 1400)
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f"  skip {src.name}: {e}"))
                    continue
                proj = Project(title=title, category=cat, order=i,
                               is_featured=(i <= featured_left))
                proj.image.save(f"{cat}-{slugify_ascii(src.stem)}.jpg",
                                ContentFile(data), save=False)
                proj.save()
                total += 1
            self.stdout.write(f"  {folder}: {len(files)} images -> {cat}")
        self.stdout.write(self.style.SUCCESS(f"Projets importés : {total} (total en base {Project.objects.count()})"))

    # ---- Témoignages ----
    def import_testimonials(self):
        base = SRC / 'CLIENTS' / 'AVIS CLIENTS'
        n = 0
        for order, (name, role, content, photo) in enumerate(TESTIMONIALS, 1):
            obj, _ = Testimonial.objects.update_or_create(
                client_name=name,
                defaults={'client_role': role, 'content': content,
                          'rating': 5, 'is_active': True},
            )
            src = base / photo
            if src.exists() and not obj.avatar:
                try:
                    data = _square_jpeg(_open(src), 500)
                    obj.avatar.save(f"{slugify_ascii(name)}.jpg", ContentFile(data), save=True)
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f"  avatar {photo}: {e}"))
            n += 1
        self.stdout.write(self.style.SUCCESS(f"Témoignages : {n}"))

    # ---- Partenaires ----
    def import_partners(self):
        base = SRC / 'CLIENTS' / 'LOGOS PARTENAIRES'
        if not base.is_dir():
            return
        files = sorted(p for p in base.iterdir()
                       if p.is_file() and p.suffix.lower() in IMG_EXT)
        n = 0
        for order, src in enumerate(files, 1):
            name = PARTNER_NAMES.get(src.name)
            if not name:
                raw = re.sub(r'(logo|transparent|removebg|preview|blanc|final|v\d+)', '',
                             src.stem, flags=re.I)
                raw = re.sub(r'[_\-]+', ' ', raw)
                raw = re.sub(r'\d{4,}', '', raw).strip()
                name = raw.title() if raw else f"Partenaire {order}"
            if Partner.objects.filter(name=name, order=order).exists():
                continue
            try:
                data = _logo_png(_open(src), 360)
            except Exception as e:
                self.stdout.write(self.style.WARNING(f"  skip logo {src.name}: {e}"))
                continue
            p = Partner(name=name, order=order)
            p.logo.save(f"{slugify_ascii(src.stem)}.png", ContentFile(data), save=False)
            p.save()
            n += 1
        self.stdout.write(self.style.SUCCESS(f"Partenaires : {n} (total {Partner.objects.count()})"))

    # ---- Photos de Justin (statiques) ----
    def import_justin_photos(self):
        base = SRC / 'RESSOURCES' / 'PHOTOS DE MOI'
        dest = settings.BASE_DIR / 'static' / 'img'
        dest.mkdir(parents=True, exist_ok=True)
        for srcname, outname, maxsize in JUSTIN_PHOTOS:
            src = base / srcname
            if not src.exists():
                self.stdout.write(self.style.WARNING(f"  photo introuvable : {srcname}"))
                continue
            data, w, h = _to_jpeg(_open(src), maxsize)
            (dest / outname).write_bytes(data)
            self.stdout.write(f"  {outname}: {w}x{h}")
        self.stdout.write(self.style.SUCCESS("Photos de Justin enregistrées dans static/img/"))
