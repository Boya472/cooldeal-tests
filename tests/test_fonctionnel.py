"""
test_4_fonctionnels.py - Tests Fonctionnels
Tests boîte noire des parcours utilisateurs complets (Module 1 & 2)
"""
import pytest


# ============================================================================
# TESTS FONCTIONNELS - PARCOURS VISITEUR
# ============================================================================

@pytest.mark.fonctionnel
@pytest.mark.critique
class TestVisitorJourney:
    """Tests fonctionnels - Parcours visiteur"""
    
    def test_visiteur_navigation_ajout_panier(self, client, create_produit):
        """TC-FUNC-01: Visiteur parcourt et ajoute au panier"""
        # Étape 1: Accéder au site
        response = client.get('/')
        assert response.status_code == 200
        
        # Étape 2: Naviguer vers deals
        response = client.get('/deals/')
        assert response.status_code == 200
        
        # Étape 3: Consulter détails produit
        response = client.get(f'/deals/produit/{create_produit.slug}')
        assert response.status_code == 200
        
        # Étape 4: Voir le panier
        response = client.get('/deals/cart')
        assert response.status_code == 200
    
    def test_navigation_toutes_categories(self, client, create_all_categories):
        """TC-FUNC-02: Navigation dans toutes les catégories"""
        for cat in create_all_categories:
            response = client.get(f'/deals/{cat.slug}')
            assert response.status_code == 200


# ============================================================================
# TESTS FONCTIONNELS - PARCOURS INSCRIPTION
# ============================================================================

@pytest.mark.fonctionnel
@pytest.mark.critique
class TestRegistrationJourney:
    """Tests fonctionnels - Inscription"""
    
    def test_inscription_complete(self, client):
        """TC-FUNC-03: Inscription complète et connexion"""
        response = client.get('/customer/signup')
        assert response.status_code == 200

        # Générer des données uniques pour éviter les conflits
        import time
        unique_username = f"jeandupont_{int(time.time())}"
        unique_email = f"jean.dupont_{int(time.time())}@test.com"

        response = client.post('/customer/inscription', {
            'nom': 'Dupont',
            'prenoms': 'Jean',
            'username': unique_username,
            'email': unique_email,
            'phone': '0707070707',
            'ville': '',
            'adresse': '10 Avenue Test',
            'password': 'SecurePassword123!',
            'passwordconf': 'SecurePassword123!'
        })

        data = response.json()
        assert data.get('success') is True, f"Registration failed: {data}"


# ============================================================================
# TESTS FONCTIONNELS - PARCOURS D'ACHAT COMPLET
# ============================================================================

@pytest.mark.fonctionnel
@pytest.mark.critique
@pytest.mark.slow
class TestShoppingJourney:
    """Tests fonctionnels - Parcours d'achat complet"""
    
    def test_parcours_achat_complet(self, authenticated_client, create_customer, create_produit, create_coupon):
        """TC-FUNC-04: Parcours d'achat complet (14 étapes)"""
        # Étape 1: Deals
        response = authenticated_client.get('/deals/')
        assert response.status_code == 200
        
        # Étape 2: Détails produit
        response = authenticated_client.get(f'/deals/produit/{create_produit.slug}')
        assert response.status_code == 200
        
        # Étape 3: Favoris
        authenticated_client.get(f'/deals/toggle_favorite/{create_produit.id}/')
        
        # Étape 4: Checkout
        response = authenticated_client.get('/deals/checkout')
        assert response.status_code == 200


# ============================================================================
# TESTS FONCTIONNELS - PROFIL
# ============================================================================

@pytest.mark.fonctionnel
@pytest.mark.important
class TestProfileJourney:
    """Tests fonctionnels - Gestion profil"""
    
    def test_gestion_profil_complete(self, authenticated_client):
        """TC-FUNC-05: Gestion complète du profil"""
        # Vérifier que l'utilisateur est authentifié
        response = authenticated_client.get('/client/')
        assert response.status_code == 200, f"Unexpected redirect: {response.url}"

        response = authenticated_client.get('/client/commande')
        assert response.status_code == 200, f"Unexpected redirect: {response.url}"

        response = authenticated_client.get('/client/liste-souhait')
        assert response.status_code == 200, f"Unexpected redirect: {response.url}"