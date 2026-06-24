from django.db import models


class Project(models.Model):
    CATEGORY_CHOICES = [
        ('branding', 'Branding'),
        ('logo', 'Logos'),
        ('social', 'Social Media Flyers'),
        ('event', 'Events Flyers'),
        ('corporate', 'Corporate Flyers'),
        ('music', 'Covers Musique'),
        ('formation', 'Formation & Masterclass'),
        ('divers', 'Divers'),
    ]
    title = models.CharField('Titre', max_length=200)
    category = models.CharField('Catégorie', max_length=50, choices=CATEGORY_CHOICES)
    description = models.TextField('Description', blank=True)
    image = models.ImageField('Image', upload_to='projects/')
    width = models.PositiveIntegerField('Largeur (px)', default=0, editable=False)
    height = models.PositiveIntegerField('Hauteur (px)', default=0, editable=False)
    is_featured = models.BooleanField('Mis en avant', default=False)
    order = models.PositiveIntegerField('Ordre', default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Extrait automatiquement les dimensions de l'image.
        if self.image and hasattr(self.image, 'file'):
            try:
                self.width = self.image.width
                self.height = self.image.height
            except Exception:
                pass
        super().save(*args, **kwargs)

    @property
    def is_portrait(self):
        return self.height > self.width

    @property
    def aspect_ratio(self):
        if self.width and self.height:
            return round(self.width / self.height, 3)
        return 1

    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = 'Projet'
        verbose_name_plural = 'Projets'

    def __str__(self):
        return self.title


class Service(models.Model):
    title = models.CharField('Titre', max_length=100)
    description = models.TextField('Description')
    icon = models.CharField(
        'Icône', max_length=100, blank=True,
        help_text="Emoji ou symbole affiché (ex: ✦, ◆, ✎)",
    )
    order = models.PositiveIntegerField('Ordre', default=0)
    is_active = models.BooleanField('Actif', default=True)

    class Meta:
        ordering = ['order']
        verbose_name = 'Service'
        verbose_name_plural = 'Services'

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    client_name = models.CharField('Nom du client', max_length=100)
    client_role = models.CharField('Rôle / Entreprise', max_length=100, blank=True)
    content = models.TextField('Témoignage')
    avatar = models.ImageField('Photo', upload_to='testimonials/', blank=True)
    rating = models.PositiveSmallIntegerField('Note (sur 5)', default=5)
    is_active = models.BooleanField('Actif', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Témoignage'
        verbose_name_plural = 'Témoignages'

    def __str__(self):
        return f"{self.client_name} — {self.rating}★"


class FAQ(models.Model):
    question = models.CharField('Question', max_length=300)
    answer = models.TextField('Réponse')
    order = models.PositiveIntegerField('Ordre', default=0)

    class Meta:
        ordering = ['order']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQ'

    def __str__(self):
        return self.question


class Stat(models.Model):
    label = models.CharField('Libellé', max_length=100)
    value = models.PositiveIntegerField('Valeur')
    order = models.PositiveIntegerField('Ordre', default=0)
    is_active = models.BooleanField('Actif', default=True)

    class Meta:
        ordering = ['order']
        verbose_name = 'Statistique'
        verbose_name_plural = 'Statistiques'

    def __str__(self):
        return f"{self.label}: {self.value}"


class Partner(models.Model):
    name = models.CharField('Nom', max_length=120)
    logo = models.ImageField('Logo', upload_to='partners/')
    url = models.URLField('Site web', blank=True)
    order = models.PositiveIntegerField('Ordre', default=0)
    is_active = models.BooleanField('Actif', default=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name = 'Partenaire / Client'
        verbose_name_plural = 'Partenaires / Clients'

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    name = models.CharField('Nom', max_length=100)
    email = models.EmailField('Email')
    subject = models.CharField('Sujet', max_length=200, blank=True)
    service = models.CharField('Service', max_length=100, blank=True)
    message = models.TextField('Message')
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField('Lu', default=False)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Message de contact'
        verbose_name_plural = 'Messages de contact'

    def __str__(self):
        return f"{self.name} — {self.subject or 'Sans sujet'}"
