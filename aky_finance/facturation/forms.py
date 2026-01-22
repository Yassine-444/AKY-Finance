from django import forms
from django.forms import inlineformset_factory
from .models import Facture, LigneFacture, Paiement, Devis


class FactureForm(forms.ModelForm):
    class Meta:
        model = Facture
        fields = ['client', 'date_emission', 'date_echeance', 'type_facture', 'taux_tva', 'notes', 'conditions_paiement']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'date_emission': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_echeance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'type_facture': forms.Select(attrs={'class': 'form-select'}),
            'taux_tva': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'conditions_paiement': forms.TextInput(attrs={'class': 'form-control'}),
        }


class LigneFactureForm(forms.ModelForm):
    class Meta:
        model = LigneFacture
        fields = ['description', 'quantite', 'prix_unitaire_ht', 'taux_tva', 'ordre']
        widgets = {
            'description': forms.TextInput(attrs={'class': 'form-control'}),
            'quantite': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'prix_unitaire_ht': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'taux_tva': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'ordre': forms.NumberInput(attrs={'class': 'form-control'}),
        }


LigneFactureFormSet = inlineformset_factory(
    Facture, 
    LigneFacture,
    form=LigneFactureForm,
    extra=3,
    can_delete=True
)


class PaiementForm(forms.ModelForm):
    class Meta:
        model = Paiement
        fields = ['date_paiement', 'montant', 'mode_paiement', 'reference', 'notes']
        widgets = {
            'date_paiement': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'mode_paiement': forms.Select(attrs={'class': 'form-select'}),
            'reference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numéro de chèque, ref. virement...'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class DevisForm(forms.ModelForm):
    class Meta:
        model = Devis
        fields = ['client', 'date_emission', 'date_validite', 'taux_tva', 'notes', 'conditions']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-select'}),
            'date_emission': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_validite': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'taux_tva': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'conditions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
