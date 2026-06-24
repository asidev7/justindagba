from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'service', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Justin Dagba'}),
            'email': forms.EmailInput(attrs={'placeholder': 'vous@exemple.com'}),
            'subject': forms.TextInput(attrs={'placeholder': 'Objet de votre demande'}),
            'message': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Décrivez votre projet...'}),
        }
