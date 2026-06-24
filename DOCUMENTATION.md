# 🪄 Magik Factory Studio — Documentation complète & Prompt de reproduction

> Site vitrine / portfolio officiel de **Justin Dagba** (*The Magik Finger*) — Creative Strategist, Graphiste, Content Creator & Community Manager.
> **En ligne :** https://magikfactorystudio.com · **Repo :** https://github.com/asidev7/justindagba

Ce document décrit le projet **tel qu'il a été réellement construit et déployé** (il diffère du prompt initial : Django 6 au lieu de 5, Tailwind via CDN au lieu de django-tailwind, ajout du modèle `Partner`, extraction des dimensions d'images, import de contenu réel, déploiement VPS + SSL).

---

## 1. Stack technique réelle

| Élément | Choix | Pourquoi |
|---|---|---|
| Backend | **Django 6** | Version installée ; compatible avec le code |
| CSS | **Tailwind via CDN** (config inline dans `base.html`) | Tourne sans build Node ; garde palette + polices + animations custom |
| Interactivité | **Alpine.js** (CDN) | Menu, filtres portfolio, accordéon FAQ, slider témoignages |
| Animations | **GSAP + ScrollTrigger + AOS** (CDN) | Reveals au scroll, parallax, curseur custom, compteurs |
| Admin | **django-jazzmin** (thème *darkly*, accent violet) | Dashboard soigné |
| Statique prod | **WhiteNoise** (`CompressedStaticFilesStorage`) | Sert/compresse les statiques ; **pas** le Manifest (jazzmin référence un `.map` absent qui casse le manifest strict) |
| Images | **Pillow** | Redimensionnement, optimisation, extraction des dimensions |
| Config | **python-decouple** (`.env`) | Secrets hors du code |
| Serveur | **Gunicorn + nginx + Certbot** sur VPS Ubuntu | Voir §8 |

---

## 2. Identité visuelle

```
--color-primary:   #643FA7   /* Violet royal — principal */
--color-secondary: #69548E   /* Violet grisé — profondeur */
--color-accent:    #8A6FD4   /* Violet lumineux — hover / glows */
--color-light:     #E6E6E6   /* Gris clair — textes secondaires */
--color-dark:      #000000   /* Noir profond — fond */
--color-surface:   #0D0D0D   /* Noir relevé — cards / sections */
--color-border:    #1A1A1A   /* Bordures subtiles */
```

- **Polices :** Sora (display) · Inter (corps, à la place de « Connect ») · JetBrains Mono (stats/labels)
- **Ambiance :** dark mode exclusif, premium, dramatique. Glassmorphism léger, gradients violets, texture grain, curseur personnalisé (desktop), halos lumineux.
- **Logo :** logo officiel « magik finger studio » (empreinte digitale gradient + étincelle ✦), version blanche détourée → `static/img/logo-white.png`. Favicons générés depuis l'empreinte seule.

---

## 3. Architecture du projet

```
magik_factory/
├── manage.py
├── requirements.txt          # Django, Pillow, python-decouple, whitenoise, gunicorn, django-jazzmin
├── .env / .env.example       # .env ignoré par git
├── Procfile
├── DOCUMENTATION.md           # ce fichier
├── README.md
├── deploy/
│   ├── deploy.sh              # script serveur vierge (NON utilisé sur VPS partagé)
│   ├── gunicorn.service
│   └── nginx-magikfactorystudio.conf
├── magik_factory/
│   ├── settings.py           # decouple, whitenoise, jazzmin, ALLOWED_HOSTS + CSRF domaine
│   ├── urls.py               # core + media/static en DEBUG
│   ├── wsgi.py / asgi.py
├── core/
│   ├── models.py             # Project, Service, Testimonial, FAQ, Stat, Partner, ContactMessage
│   ├── views.py              # home, about, services, portfolio, contact, faq
│   ├── urls.py
│   ├── admin.py              # jazzmin + aperçus images
│   ├── forms.py              # ContactForm (ModelForm)
│   ├── context_processors.py # site_globals : coordonnées + SOCIALS (SVG inline)
│   ├── fixtures/content.json # 147 objets (contenu réel) → loaddata
│   └── management/commands/
│       ├── seed.py           # services / FAQ / stats
│       └── import_assets.py  # import réalisations + avis + partenaires + photos
├── templates/
│   ├── base.html             # Tailwind config inline, fonts, favicons, OG
│   ├── partials/ _navbar _footer _cursor _whatsapp
│   └── pages/ home about services portfolio contact faq
├── static/{css,js,img}/      # main.css, main.js, logo, photos, favicons
└── media/{projects,testimonials,partners}/   # images optimisées (suivies par git)
```

---

## 4. Modèles (`core/models.py`)

- **Project** — `title, category (8 choix), description, image, width, height (auto via save()+Pillow), is_featured, order, created_at`. Propriétés `is_portrait`, `aspect_ratio`. Catégories : branding, logo, social, event, corporate, music, formation, divers.
- **Service** — `title, description, icon (emoji), order, is_active`.
- **Testimonial** — `client_name, client_role, content, avatar, rating, is_active`.
- **FAQ** — `question, answer, order`.
- **Stat** — `label, value, order, is_active` (fallback codé si vide).
- **Partner** — `name, logo, url, order, is_active` (logos clients/partenaires).
- **ContactMessage** — `name, email, subject, service, message, is_read, created_at`.

> Les dimensions des images `Project` sont **extraites automatiquement** (`save()` lit `image.width/height`) — utilisé pour le masonry et le badge « L × H px ».

---

## 5. Pages & fonctionnalités

| URL | Contenu |
|---|---|
| `/` | Hero (texte + **photo de Justin** + halo), stats animées, aperçu services, portfolio featured, processus, **partenaires (marquee défilant)**, témoignages (slider Alpine), CTA |
| `/a-propos/` | Bio, **photo**, stats, atouts, outils, processus |
| `/services/` | Grille de tous les services + CTA devis |
| `/portfolio/` | Filtres par catégorie (Alpine), **masonry au ratio réel** + badge dimensions |
| `/contact/` | Infos + réseaux (SVG) + formulaire → `ContactMessage` (messages Django) |
| `/faq/` | Accordéon Alpine |

Transverse : navbar sticky + blur au scroll, menu mobile hamburger, curseur custom (desktop), bouton WhatsApp flottant, footer (logo + réseaux SVG + crédit Asitech), SEO/OG, favicons.

---

## 6. Commandes de gestion

```bash
python manage.py seed            # services, FAQ, stats (données de base)
python manage.py import_assets --reset
#   ↳ importe depuis les dossiers frères :
#     MES REALISATIONS/        → 98 projets (8 catégories), images optimisées + dimensions
#     CLIENTS/AVIS CLIENTS/     → 7 témoignages réels + avatars (texte du .docx)
#     CLIENTS/LOGOS PARTENAIRES → 23 partenaires
#     RESSOURCES/PHOTOS DE MOI  → photos hero + about → static/img/
```

Pour redéployer le contenu sans les dossiers sources : `python manage.py loaddata core/fixtures/content.json` (147 objets) + le dossier `media/` (versionné).

---

## 7. Installation locale

```bash
cd magik_factory
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # éditer SECRET_KEY (DEBUG=True en local)
python manage.py migrate
python manage.py loaddata core/fixtures/content.json   # ou seed + import_assets
python manage.py createsuperuser
python manage.py runserver
```

`.env` minimal :
```env
SECRET_KEY=...
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

---

## 8. Déploiement production (réel)

**Serveur :** VPS Ubuntu 25.10 partagé (~25 sites nginx). Déployé **manuellement** (pas via `deploy.sh`, trop intrusif sur serveur partagé), sur le modèle des autres apps Django de l'hôte.

```
/var/www/justindagba/                      # git clone + venv + .env + staticfiles + media
systemd  : justindagba.service             # gunicorn, socket /run/justindagba/justindagba.sock
nginx    : /etc/nginx/sites-available/justindagba   # reverse proxy + /static/ + /media/
SSL      : Certbot (Let's Encrypt) magikfactorystudio.com + www, renouvellement auto
```

Runbook résumé :
```bash
git clone https://github.com/asidev7/justindagba.git /var/www/justindagba
cd /var/www/justindagba && python3 -m venv venv
./venv/bin/pip install -r requirements.txt
# .env prod : DEBUG=False, SECRET_KEY généré, ALLOWED_HOSTS + CSRF_TRUSTED_ORIGINS du domaine, SMTP
./venv/bin/python manage.py migrate
./venv/bin/python manage.py loaddata core/fixtures/content.json
./venv/bin/python manage.py collectstatic --noinput
chown -R www-data:www-data /var/www/justindagba
# service systemd (gunicorn socket) → enable --now
# nginx site (HTTP) → ln -s, nginx -t, reload
certbot --nginx -d magikfactorystudio.com -d www.magikfactorystudio.com --redirect
```

**Mise à jour :**
```bash
cd /var/www/justindagba && git pull
./venv/bin/python manage.py migrate
./venv/bin/python manage.py collectstatic --noinput
systemctl restart justindagba
```

`.env` prod — clés importantes : `DEBUG=False`, `ALLOWED_HOSTS=magikfactorystudio.com,www…`, `CSRF_TRUSTED_ORIGINS=https://magikfactorystudio.com,…`, bloc SMTP `mail.magikfactorystudio.com`.

---

## 9. Checklist (état réel)

- [x] Logo officiel (empreinte) en navbar + footer, favicons
- [x] Palette violet royal respectée, dark mode exclusif
- [x] Polices Sora / Inter / JetBrains Mono
- [x] Curseur custom violet (desktop), grain, halos
- [x] Animations AOS/GSAP au scroll, compteurs animés
- [x] Portfolio : filtres Alpine + **masonry ratio réel + dimensions**
- [x] FAQ accordéon, slider témoignages
- [x] Formulaire contact → base de données (CSRF OK en HTTPS)
- [x] Navbar sticky+blur, menu mobile, WhatsApp flottant
- [x] Footer réseaux (SVG), SEO/OG
- [x] Admin jazzmin (Project, Service, Testimonial, FAQ, Stat, Partner, Messages)
- [x] **Contenu réel** : 98 projets, 7 avis, 23 partenaires, photos de Justin
- [x] **Déployé + SSL** sur https://magikfactorystudio.com
- [x] Responsive mobile-first

---

*Magik Factory Studio · Justin Dagba · The Magik Finger ✦ — site conçu & développé par Asitech Solution.*
