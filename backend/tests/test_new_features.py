"""
Test New Features - Settings API and US Scraping
Tests for iteration 10:
1. GET /api/settings/ - returns user settings with ai_config, automations, notifications, language
2. PUT /api/settings/ai-config - saves AI model configuration
3. PUT /api/settings/automations - saves automation settings
4. PUT /api/settings/preferences - saves notifications and language
5. GET /api/settings/automation-logs - returns automation logs
6. GET /api/assets/scrape-us - exists and requires admin
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


class TestSettingsAPI:
    """Test Settings API endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Login and get auth token before each test"""
        # Login as test user
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "test_sort@test.com",
            "password": "test123"
        })
        if login_response.status_code == 200:
            self.token = login_response.json().get("access_token")
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            # Register if user doesn't exist
            reg_response = requests.post(f"{BASE_URL}/api/auth/register", json={
                "email": "test_sort@test.com",
                "password": "test123",
                "name": "Test User"
            })
            if reg_response.status_code == 200:
                self.token = reg_response.json().get("access_token")
                self.headers = {"Authorization": f"Bearer {self.token}"}
            else:
                pytest.skip("Unable to authenticate")
    
    def test_get_settings_returns_200(self):
        """GET /api/settings/ should return 200 OK"""
        response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("GET /api/settings/ returns 200 - PASS")
    
    def test_get_settings_has_ai_config(self):
        """GET /api/settings/ should have ai_config field"""
        response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        data = response.json()
        assert "ai_config" in data, "ai_config field missing"
        assert isinstance(data["ai_config"], dict), "ai_config should be a dict"
        print(f"GET /api/settings/ has ai_config - PASS: {data['ai_config']}")
    
    def test_get_settings_ai_config_structure(self):
        """ai_config should have recherche, suggestions, secteurs with models and combiner"""
        response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        data = response.json()
        ai_config = data.get("ai_config", {})
        
        # Check all 3 features exist
        for feature in ["recherche", "suggestions", "secteurs"]:
            assert feature in ai_config, f"ai_config missing '{feature}'"
            assert "models" in ai_config[feature], f"{feature} missing 'models'"
            assert "combiner" in ai_config[feature], f"{feature} missing 'combiner'"
            assert isinstance(ai_config[feature]["models"], list), f"{feature}.models should be a list"
        
        print("ai_config has correct structure (recherche, suggestions, secteurs with models/combiner) - PASS")
    
    def test_get_settings_has_automations(self):
        """GET /api/settings/ should have automations field"""
        response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        data = response.json()
        assert "automations" in data, "automations field missing"
        assert isinstance(data["automations"], dict), "automations should be a dict"
        print(f"GET /api/settings/ has automations - PASS")
    
    def test_get_settings_automations_structure(self):
        """automations should have scan_assets, update_prices, sector_analysis with enabled, frequency"""
        response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        data = response.json()
        automations = data.get("automations", {})
        
        # Check all 3 automations exist
        for auto in ["scan_assets", "update_prices", "sector_analysis"]:
            assert auto in automations, f"automations missing '{auto}'"
            assert "enabled" in automations[auto], f"{auto} missing 'enabled'"
            assert "frequency" in automations[auto], f"{auto} missing 'frequency'"
        
        print("automations has correct structure (scan_assets, update_prices, sector_analysis) - PASS")
    
    def test_get_settings_has_notifications(self):
        """GET /api/settings/ should have notifications field"""
        response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        data = response.json()
        assert "notifications" in data, "notifications field missing"
        print(f"GET /api/settings/ has notifications: {data['notifications']} - PASS")
    
    def test_get_settings_has_language(self):
        """GET /api/settings/ should have language field"""
        response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        data = response.json()
        assert "language" in data, "language field missing"
        print(f"GET /api/settings/ has language: {data['language']} - PASS")
    
    def test_put_ai_config_saves_correctly(self):
        """PUT /api/settings/ai-config should save and return new config"""
        new_config = {
            "recherche": {"models": ["gpt-5.2", "gemini-3-flash"], "combiner": "gpt-5.2"},
            "suggestions": {"models": ["claude-sonnet-4.5"], "combiner": "claude-sonnet-4.5"},
            "secteurs": {"models": ["gpt-5.2", "gemini-3-flash", "claude-sonnet-4.5"], "combiner": "gpt-5.2"}
        }
        
        response = requests.put(f"{BASE_URL}/api/settings/ai-config", 
                               json=new_config, 
                               headers=self.headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "ai_config" in data, "Response should contain ai_config"
        
        # Verify by GET
        get_response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        get_data = get_response.json()
        assert get_data["ai_config"]["recherche"]["models"] == ["gpt-5.2", "gemini-3-flash"], "ai_config not persisted"
        
        print("PUT /api/settings/ai-config saves and persists correctly - PASS")
    
    def test_put_automations_saves_correctly(self):
        """PUT /api/settings/automations should save and return new automations"""
        new_automations = {
            "scan_assets": {"enabled": True, "frequency": "daily"},
            "update_prices": {"enabled": False, "frequency": "6h"},
            "sector_analysis": {"enabled": True, "frequency": "weekly"}
        }
        
        response = requests.put(f"{BASE_URL}/api/settings/automations", 
                               json=new_automations, 
                               headers=self.headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Verify by GET
        get_response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        get_data = get_response.json()
        assert get_data["automations"]["scan_assets"]["enabled"] == True, "scan_assets.enabled not persisted"
        assert get_data["automations"]["sector_analysis"]["frequency"] == "weekly", "sector_analysis.frequency not persisted"
        
        print("PUT /api/settings/automations saves and persists correctly - PASS")
    
    def test_put_preferences_saves_correctly(self):
        """PUT /api/settings/preferences should save notifications and language"""
        new_prefs = {
            "notifications": False,
            "language": "en"
        }
        
        response = requests.put(f"{BASE_URL}/api/settings/preferences", 
                               json=new_prefs, 
                               headers=self.headers)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Verify by GET
        get_response = requests.get(f"{BASE_URL}/api/settings/", headers=self.headers)
        get_data = get_response.json()
        assert get_data["notifications"] == False, "notifications not persisted"
        assert get_data["language"] == "en", "language not persisted"
        
        # Reset back to default
        requests.put(f"{BASE_URL}/api/settings/preferences", 
                    json={"notifications": True, "language": "fr"}, 
                    headers=self.headers)
        
        print("PUT /api/settings/preferences saves and persists correctly - PASS")
    
    def test_get_automation_logs_returns_200(self):
        """GET /api/settings/automation-logs should return 200"""
        response = requests.get(f"{BASE_URL}/api/settings/automation-logs", headers=self.headers)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "logs" in data, "Response should contain 'logs' field"
        print(f"GET /api/settings/automation-logs returns 200 with logs - PASS")
    
    def test_settings_requires_auth(self):
        """All settings endpoints should require authentication"""
        endpoints = [
            ("GET", f"{BASE_URL}/api/settings/"),
            ("PUT", f"{BASE_URL}/api/settings/ai-config"),
            ("PUT", f"{BASE_URL}/api/settings/automations"),
            ("PUT", f"{BASE_URL}/api/settings/preferences"),
            ("GET", f"{BASE_URL}/api/settings/automation-logs")
        ]
        
        for method, url in endpoints:
            if method == "GET":
                response = requests.get(url)
            else:
                response = requests.put(url, json={})
            
            assert response.status_code == 401, f"{method} {url} should return 401 without auth, got {response.status_code}"
        
        print("All settings endpoints require authentication - PASS")


class TestUSScraping:
    """Test US Scraping endpoint exists and requires admin"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Login as test user (non-admin)"""
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "test_sort@test.com",
            "password": "test123"
        })
        if login_response.status_code == 200:
            self.token = login_response.json().get("access_token")
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            # Register if user doesn't exist
            reg_response = requests.post(f"{BASE_URL}/api/auth/register", json={
                "email": "test_sort@test.com",
                "password": "test123",
                "name": "Test User"
            })
            if reg_response.status_code == 200:
                self.token = reg_response.json().get("access_token")
                self.headers = {"Authorization": f"Bearer {self.token}"}
            else:
                pytest.skip("Unable to authenticate")
    
    def test_scrape_us_endpoint_exists(self):
        """GET /api/assets/scrape-us endpoint should exist"""
        response = requests.get(f"{BASE_URL}/api/assets/scrape-us", headers=self.headers)
        # Should NOT be 404 - endpoint exists
        assert response.status_code != 404, f"Endpoint /api/assets/scrape-us does not exist"
        print(f"GET /api/assets/scrape-us endpoint exists (status: {response.status_code}) - PASS")
    
    def test_scrape_us_requires_admin(self):
        """GET /api/assets/scrape-us should require admin role"""
        response = requests.get(f"{BASE_URL}/api/assets/scrape-us", headers=self.headers)
        # Should return 403 for non-admin user
        assert response.status_code == 403, f"Expected 403 for non-admin, got {response.status_code}"
        print("GET /api/assets/scrape-us requires admin (403 for regular user) - PASS")
    
    def test_scrape_us_requires_auth(self):
        """GET /api/assets/scrape-us should require authentication"""
        response = requests.get(f"{BASE_URL}/api/assets/scrape-us")
        assert response.status_code == 401, f"Expected 401 without auth, got {response.status_code}"
        print("GET /api/assets/scrape-us requires authentication (401 without token) - PASS")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
