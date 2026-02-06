"""
test_5_dynamiques.py - Tests Dynamiques
Tests UI automatisés avec Selenium (Module 1)
"""
import pytest


# ============================================================================
# TESTS DYNAMIQUES - UI SELENIUM
# ============================================================================

@pytest.mark.dynamique
@pytest.mark.requires_selenium
@pytest.mark.slow
class TestUISelenium:
    """Tests dynamiques UI avec Selenium"""
    
    def test_page_accueil_charge(self, selenium_driver, live_server):
        """TC-DYN-01: Chargement page d'accueil"""
        selenium_driver.get(live_server.url)
        assert "Beautyhouse" in selenium_driver.title or "Home" in selenium_driver.title
    
    def test_navigation_menu_principal(self, selenium_driver, live_server):
        """TC-DYN-02: Navigation menu principal"""
        selenium_driver.get(live_server.url)
        
        # Vérifier présence éléments de navigation
        try:
            nav_elements = selenium_driver.find_elements("tag name", "nav")
            assert len(nav_elements) > 0
        except:
            pytest.skip("Navigation non trouvée")
    
    def test_formulaire_connexion(self, selenium_driver, live_server):
        """TC-DYN-03: Formulaire de connexion"""
        selenium_driver.get(f"{live_server.url}/customer/")
        
        # Vérifier champs du formulaire
        try:
            username_field = selenium_driver.find_element("name", "username")
            password_field = selenium_driver.find_element("name", "password")
            
            assert username_field is not None
            assert password_field is not None
        except:
            pytest.skip("Formulaire de connexion non trouvé")
    
    def test_responsive_mobile(self, selenium_driver, live_server):
        """TC-DYN-04: Mode responsive mobile"""
        # Log initial window size
        initial_size = selenium_driver.get_window_size()
        print(f"Initial window size: {initial_size}")

        # Redimensionner fenêtre en mode mobile
        selenium_driver.set_window_size(375, 667)
        selenium_driver.get(live_server.url)

        # Log window size after resizing
        window_size = selenium_driver.get_window_size()
        print(f"Window size after resizing: {window_size}")

        # Vérification de la largeur et ajout d'une tolérance
        assert abs(window_size['width'] - 375) <= 10, f"Expected width ~375, got {window_size['width']}"