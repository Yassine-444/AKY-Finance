# core/forms.py

from django import forms
from .models import Client


class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Sample@gmail.com'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••'
        })
    )
    remember_me = forms.BooleanField(required=False, initial=True)


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = [
            'nom', 'prenom', 'email', 'telephone', 'adresse', 'ville', 'code_postal', 'statut',
            'date_naissance', 'notes',
            'salaire', 'prime', 'commission', 'revenus_interets', 'dividendes', 'autre_revenu',
            'loyer', 'taxes', 'electricite', 'eau', 'transport', 'telephone_fee', 'internet',
            'fournitures', 'fournitures_perso', 'assurance', 'divertissements', 'abonnements', 'investissement'
        ]
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'ville': forms.TextInput(attrs={'class': 'form-control'}),
            'code_postal': forms.TextInput(attrs={'class': 'form-control'}),
            'statut': forms.Select(attrs={'class': 'form-select'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'salaire': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'prime': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'commission': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'revenus_interets': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'dividendes': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'autre_revenu': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'loyer': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'taxes': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'electricite': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'eau': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'transport': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'telephone_fee': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'internet': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'fournitures': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'fournitures_perso': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'assurance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'divertissements': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'abonnements': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'investissement': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }