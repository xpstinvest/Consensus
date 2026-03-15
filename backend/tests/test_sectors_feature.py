"""
Tests for Sector Analysis Feature
- GET /api/sectors/latest returns cached analysis with bullish/bearish arrays
- GET /api/sectors/status returns running status
- POST /api/sectors/analyze returns immediately with status=started
NOTE: POST /api/sectors/analyze is NOT triggered in these tests to save API credits
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestSectorsFeature:
    """Test sector analysis endpoints"""

    @pytest.fixture(scope="class")
    def auth_token(self):
        """Get authentication token for test user"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test_sort@test.com", "password": "test123"},
            timeout=30
        )
        assert response.status_code == 200, f"Login failed: {response.text}"
        return response.json()["access_token"]

    def test_sectors_latest_returns_200(self, auth_token):
        """GET /api/sectors/latest returns 200 status code"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        print("PASS: GET /api/sectors/latest returns 200")

    def test_sectors_latest_has_data_field(self, auth_token):
        """GET /api/sectors/latest returns data field"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()
        assert "data" in data, "Response missing 'data' field"
        print("PASS: Response has 'data' field")

    def test_sectors_latest_bullish_array(self, auth_token):
        """GET /api/sectors/latest data contains bullish array"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()["data"]
        if data is None:
            pytest.skip("No sector analysis cached yet")
        assert "bullish" in data, "Missing 'bullish' array"
        assert isinstance(data["bullish"], list), "'bullish' should be a list"
        print(f"PASS: bullish array present with {len(data['bullish'])} sectors")

    def test_sectors_latest_bearish_array(self, auth_token):
        """GET /api/sectors/latest data contains bearish array"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()["data"]
        if data is None:
            pytest.skip("No sector analysis cached yet")
        assert "bearish" in data, "Missing 'bearish' array"
        assert isinstance(data["bearish"], list), "'bearish' should be a list"
        print(f"PASS: bearish array present with {len(data['bearish'])} sectors")

    def test_sectors_latest_bullish_item_structure(self, auth_token):
        """Bullish items have sector, score, reason, sources_count fields"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()["data"]
        if data is None or not data.get("bullish"):
            pytest.skip("No bullish sector data")
        
        item = data["bullish"][0]
        assert "sector" in item, "Bullish item missing 'sector'"
        assert "score" in item, "Bullish item missing 'score'"
        assert "reason" in item, "Bullish item missing 'reason'"
        assert "sources_count" in item, "Bullish item missing 'sources_count'"
        
        # Validate types
        assert isinstance(item["sector"], str), "'sector' should be string"
        assert isinstance(item["score"], int), "'score' should be integer"
        assert isinstance(item["reason"], str), "'reason' should be string"
        assert isinstance(item["sources_count"], int), "'sources_count' should be integer"
        
        print(f"PASS: Bullish item has correct structure: {item['sector']} (score: {item['score']}, sources: {item['sources_count']})")

    def test_sectors_latest_bearish_item_structure(self, auth_token):
        """Bearish items have sector, score, reason, sources_count fields"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()["data"]
        if data is None or not data.get("bearish"):
            pytest.skip("No bearish sector data")
        
        item = data["bearish"][0]
        assert "sector" in item, "Bearish item missing 'sector'"
        assert "score" in item, "Bearish item missing 'score'"
        assert "reason" in item, "Bearish item missing 'reason'"
        assert "sources_count" in item, "Bearish item missing 'sources_count'"
        
        # Validate types
        assert isinstance(item["sector"], str), "'sector' should be string"
        assert isinstance(item["score"], int), "'score' should be integer"
        assert isinstance(item["reason"], str), "'reason' should be string"
        assert isinstance(item["sources_count"], int), "'sources_count' should be integer"
        
        print(f"PASS: Bearish item has correct structure: {item['sector']} (score: {item['score']}, sources: {item['sources_count']})")

    def test_sectors_latest_summary_field(self, auth_token):
        """GET /api/sectors/latest data contains summary field"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()["data"]
        if data is None:
            pytest.skip("No sector analysis cached yet")
        assert "summary" in data, "Missing 'summary' field"
        assert isinstance(data["summary"], str), "'summary' should be string"
        assert len(data["summary"]) > 50, "'summary' should have meaningful content"
        print(f"PASS: summary field present ({len(data['summary'])} chars)")

    def test_sectors_latest_models_used_field(self, auth_token):
        """GET /api/sectors/latest data contains models_used field"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()["data"]
        if data is None:
            pytest.skip("No sector analysis cached yet")
        assert "models_used" in data, "Missing 'models_used' field"
        assert isinstance(data["models_used"], list), "'models_used' should be list"
        # Should contain the 3 AI models
        expected_models = ["gpt-5.2", "gemini-3-flash", "claude-sonnet-4.5"]
        for model in expected_models:
            assert model in data["models_used"], f"Missing model: {model}"
        print(f"PASS: models_used field present: {data['models_used']}")

    def test_sectors_latest_created_at_field(self, auth_token):
        """GET /api/sectors/latest data contains created_at field"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()["data"]
        if data is None:
            pytest.skip("No sector analysis cached yet")
        assert "created_at" in data, "Missing 'created_at' field"
        assert isinstance(data["created_at"], str), "'created_at' should be string"
        print(f"PASS: created_at field present: {data['created_at']}")

    def test_sectors_status_returns_200(self, auth_token):
        """GET /api/sectors/status returns 200 status code"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/status",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        print("PASS: GET /api/sectors/status returns 200")

    def test_sectors_status_has_running_field(self, auth_token):
        """GET /api/sectors/status returns running field"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/status",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()
        assert "running" in data, "Missing 'running' field"
        assert isinstance(data["running"], bool), "'running' should be boolean"
        print(f"PASS: running field present: {data['running']}")

    def test_sectors_latest_requires_auth(self):
        """GET /api/sectors/latest requires authentication"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            timeout=30
        )
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
        print("PASS: /api/sectors/latest requires authentication")

    def test_sectors_status_requires_auth(self):
        """GET /api/sectors/status requires authentication"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/status",
            timeout=30
        )
        assert response.status_code == 401, f"Expected 401, got {response.status_code}"
        print("PASS: /api/sectors/status requires authentication")

    def test_sectors_bullish_scores_above_threshold(self, auth_token):
        """Bullish sectors should have scores >= 6"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()["data"]
        if data is None or not data.get("bullish"):
            pytest.skip("No bullish sector data")
        
        for item in data["bullish"]:
            assert item["score"] >= 6, f"Bullish sector '{item['sector']}' has score {item['score']} < 6"
        print(f"PASS: All {len(data['bullish'])} bullish sectors have score >= 6")

    def test_sectors_bearish_scores_below_threshold(self, auth_token):
        """Bearish sectors should have scores <= 4"""
        response = requests.get(
            f"{BASE_URL}/api/sectors/latest",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=30
        )
        data = response.json()["data"]
        if data is None or not data.get("bearish"):
            pytest.skip("No bearish sector data")
        
        for item in data["bearish"]:
            assert item["score"] <= 4, f"Bearish sector '{item['sector']}' has score {item['score']} > 4"
        print(f"PASS: All {len(data['bearish'])} bearish sectors have score <= 4")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
