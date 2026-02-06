"""
test_3_integration.py - Tests d'Intégration
Tests de l'interaction entre composants (Module 1 & 2)
"""
import pytest
from django.test import Client
from django.core import mail
import time
import random

from shop.models import Favorite
from customer.models import Panier, ProduitPanier, PasswordResetToken


# ============================================================================
# TESTS INTÉGRATION - AUTHENTIFICATION
# ============================================================================

@pytest.mark.integration
@pytest.mark.critique
class TestAuthenticationIntegration:
    """Tests d'intégration - Flux d'authentification"""
    
    def test_flux_inscription_complet(self, client):
        """TC-INT-01: Inscription → BD → Connexion auto"""
        unique_username = f"user_{int(time.time())}_{random.randint(1000, 9999)}"
        unique_email = f"{unique_username}@test.com"

        response = client.post('/customer/inscription', {
            'nom': 'TestNom',
            'prenoms': 'TestPrenom',
            'username': unique_username,
            'email': unique_email,
            'phone': '0102030405',
            'ville': '',
            'adresse': '123 Rue Test',
            'password': 'SecurePass123!',
            'passwordconf': 'SecurePass123!'
        })

        data = response.json()
        assert data.get('success') is True

        # Vérifier création utilisateur en BD
        from django.contrib.auth.models import User
        assert User.objects.filter(username=unique_username, email=unique_email).exists()

        # Vérifier connexion auto
        assert '_auth_user_id' in client.session
    
    def test_login_session_persistance(self, client, create_user, user_data):
        """TC-INT-02: Connexion → Session → Persistance"""
        response = client.post('/customer/post', 
            f'{{"username": "{user_data["username"]}", "password": "{user_data["password"]}"}}',
            content_type='application/json'
        )
        
        data = response.json()
        assert data.get('success') is True
        assert '_auth_user_id' in client.session
    
    def test_password_reset_flow(self, client, create_user):
        """TC-INT-03: Réinitialisation MDP → Email → Token"""
        response = client.post('/customer/reset-password/', {
            'email': 'test@cooldeal.com'
        })
        
        # Vérifier email envoyé
        assert len(mail.outbox) == 1
        assert 'test@cooldeal.com' in mail.outbox[0].to
        
        # Vérifier token créé
        assert PasswordResetToken.objects.filter(user=create_user).exists()


# ============================================================================
# TESTS INTÉGRATION - PANIER
# ============================================================================

@pytest.mark.integration
@pytest.mark.critique
class TestCartIntegration:
    """Tests d'intégration - Panier"""
    
    def test_ajout_panier_session_bd(self, authenticated_client, create_customer, create_panier, create_produit):
        """TC-INT-04: Ajout produit → Panier → Session/BD"""
        response = authenticated_client.post('/customer/cart/add/product',
            f'{{"panier": {create_panier.id}, "produit": {create_produit.id}, "quantite": 2}}',
            content_type='application/json'
        )
        
        data = response.json()
        assert data.get('success') is True
        
        # Vérifier en BD
        assert ProduitPanier.objects.filter(
            panier=create_panier,
            produit=create_produit
        ).exists()
    
    def test_application_coupon_integration(self, authenticated_client, create_customer, create_panier, create_produit, create_coupon):
        """TC-INT-05: Coupon → Validation → Réduction"""
        ProduitPanier.objects.create(
            panier=create_panier,
            produit=create_produit,
            quantite=1
        )
        
        response = authenticated_client.post('/customer/cart/add/coupon',
            f'{{"panier": {create_panier.id}, "coupon": "{create_coupon.code_promo}"}}',
            content_type='application/json'
        )
        
        data = response.json()
        assert data.get('success') is True
        
        create_panier.refresh_from_db()
        assert create_panier.coupon is not None
    
    def test_modification_quantite_recalcul(self, authenticated_client, create_customer, create_panier, create_produit):
        """TC-INT-06: Modification quantité → Recalcul auto"""
        ProduitPanier.objects.create(
            panier=create_panier,
            produit=create_produit,
            quantite=1
        )
        
        response = authenticated_client.post('/customer/cart/udpate/product',
            f'{{"panier": {create_panier.id}, "produit": {create_produit.id}, "quantite": 3}}',
            content_type='application/json'
        )
        
        data = response.json()
        assert data.get('success') is True
        
        create_panier.refresh_from_db()
        assert create_panier.total == 15000  # 5000 * 3


# ============================================================================
# TESTS INTÉGRATION - FAVORIS
# ============================================================================

@pytest.mark.integration
@pytest.mark.normal
class TestFavoritesIntegration:
    """Tests d'intégration - Favoris"""
    
    def test_ajout_favoris_bd_affichage(self, authenticated_client, create_user, create_produit):
        """TC-INT-07: Ajout favoris → BD → Affichage"""
        response = authenticated_client.get(
            f'/deals/toggle_favorite/{create_produit.id}/',
            follow=True
        )
        
        # Vérifier en BD
        assert Favorite.objects.filter(
            user=create_user,
            produit=create_produit
        ).exists()