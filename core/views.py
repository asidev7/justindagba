from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ContactForm
from .models import FAQ, Partner, Project, Service, Stat, Testimonial

PROCESS_STEPS = [
    {'title': 'Découverte', 'description': "On échange sur votre vision, vos objectifs et votre univers."},
    {'title': 'Stratégie', 'description': "Je définis l'angle créatif et la direction artistique adaptée."},
    {'title': 'Création', 'description': "Je conçois les visuels avec exigence et personnalité."},
    {'title': 'Révisions', 'description': "On affine ensemble jusqu'au rendu parfait."},
    {'title': 'Livraison', 'description': "Vous recevez vos fichiers prêts à l'emploi, partout."},
]

TOOLS = [
    'Adobe Photoshop', 'Adobe Illustrator', 'Adobe InDesign',
    'Adobe Premiere Pro', 'After Effects', 'Figma', 'Canva', 'CapCut',
]

STRENGTHS = [
    {'title': 'Créativité stratégique', 'description': "Chaque visuel sert un objectif, pas seulement l'esthétique."},
    {'title': 'Sens du détail', 'description': "Un pixel mal placé, ça se voit. Je ne laisse rien au hasard."},
    {'title': 'Réactivité', 'description': "Des délais respectés et une communication fluide."},
    {'title': 'Polyvalence', 'description': "Du logo au montage vidéo, je couvre toute la chaîne visuelle."},
]


def _stats():
    qs = Stat.objects.filter(is_active=True)
    if qs.exists():
        return list(qs.values('label', 'value'))
    return [
        {'value': 200, 'label': 'Projets réalisés'},
        {'value': 5, 'label': "Années d'expérience"},
        {'value': 100, 'label': 'Clients satisfaits'},
        {'value': 50, 'label': 'Étudiants formés'},
        {'value': 20, 'label': 'Projets pilotés'},
    ]


def home(request):
    featured = Project.objects.filter(is_featured=True)[:6]
    if not featured:
        featured = Project.objects.all()[:6]
    context = {
        'stats': _stats(),
        'services': Service.objects.filter(is_active=True),
        'featured_projects': featured,
        'testimonials': Testimonial.objects.filter(is_active=True),
        'partners': Partner.objects.filter(is_active=True),
        'process_steps': PROCESS_STEPS,
    }
    return render(request, 'pages/home.html', context)


def about(request):
    context = {
        'process_steps': PROCESS_STEPS,
        'tools': TOOLS,
        'strengths': STRENGTHS,
        'stats': _stats(),
    }
    return render(request, 'pages/about.html', context)


def services(request):
    return render(request, 'pages/services.html', {
        'services': Service.objects.filter(is_active=True),
    })


def portfolio(request):
    return render(request, 'pages/portfolio.html', {
        'projects': Project.objects.all(),
        'categories': Project.CATEGORY_CHOICES,
    })


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Merci ! Votre message a bien été envoyé. Je vous réponds très vite.",
            )
            return redirect('contact')
        messages.error(request, "Veuillez corriger les erreurs du formulaire.")
    else:
        initial = {}
        service_param = request.GET.get('service')
        if service_param:
            initial['service'] = service_param
        form = ContactForm(initial=initial)

    return render(request, 'pages/contact.html', {
        'form': form,
        'service_choices': Project.CATEGORY_CHOICES,
    })


def faq(request):
    return render(request, 'pages/faq.html', {
        'faqs': FAQ.objects.all(),
    })
