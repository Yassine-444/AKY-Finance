from django import forms
from .models import Compte, Ecriture, Journal, Exercice


class CompteForm(forms.ModelForm):
    class Meta:
        model = Compte
        fields = ['numero', 'libelle', 'type_compte', 'parent', 'solde_initial']
        widgets = {
            'numero': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 1000'}),
            'libelle': forms.TextInput(attrs={'class': 'form-control'}),
            'type_compte': forms.Select(attrs={'class': 'form-select'}),
            'parent': forms.Select(attrs={'class': 'form-select'}),
            'solde_initial': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class EcritureForm(forms.ModelForm):
    class Meta:
        model = Ecriture
        fields = ['date', 'compte', 'libelle', 'montant', 'type_ecriture', 'piece_jointe']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'compte': forms.Select(attrs={'class': 'form-select'}),
            'libelle': forms.TextInput(attrs={'class': 'form-control'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'type_ecriture': forms.Select(attrs={'class': 'form-select'}),
            'piece_jointe': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Référence pièce'}),
        }


class JournalForm(forms.ModelForm):
    class Meta:
        model = Journal
        fields = ['code', 'libelle', 'type_journal']
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: AC, VT, BQ'}),
            'libelle': forms.TextInput(attrs={'class': 'form-control'}),
            'type_journal': forms.Select(attrs={'class': 'form-select'}),
        }


class ExerciceForm(forms.ModelForm):
    class Meta:
        model = Exercice
        fields = ['annee', 'date_debut', 'date_fin', 'statut']
        widgets = {
            'annee': forms.NumberInput(attrs={'class': 'form-control'}),
            'date_debut': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_fin': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'statut': forms.Select(attrs={'class': 'form-select'}),
        }
