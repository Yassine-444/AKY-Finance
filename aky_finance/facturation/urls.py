from django.urls import path
from . import views

app_name = 'facturation'

urlpatterns = [
    # Factures
    path('factures/', views.liste_factures, name='factures'),
    path('factures/create/', views.facture_create, name='facture_create'),
    path('factures/<int:pk>/', views.facture_detail, name='facture_detail'),
    path('factures/<int:pk>/edit/', views.facture_edit, name='facture_edit'),
    path('factures/<int:pk>/delete/', views.facture_delete, name='facture_delete'),
    
    # Paiements
    path('factures/<int:pk>/paiement/', views.paiement_create, name='paiement_create'),
    path('paiements/', views.liste_paiements, name='paiements'),
    
    # Devis
    path('devis/', views.liste_devis, name='devis'),
    path('devis/create/', views.devis_create, name='devis_create'),
    path('devis/<int:pk>/', views.devis_detail, name='devis_detail'),
    path('devis/<int:pk>/to_facture/', views.devis_to_facture, name='devis_to_facture'),
]
