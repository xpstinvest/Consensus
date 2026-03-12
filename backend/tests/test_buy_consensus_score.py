"""
Tests for Buy Consensus Score Feature (Score 1-10)
This tests the new scoring system added to evaluate buy consensus strength.

Features tested:
1. POST /api/consensus/search returns 'score' field (integer 1-10)
2. POST /api/consensus/compare returns 'score' field for each of 3 models
3. POST /api/consensus/suggestions returns 'score' field for each ticker, ranked by score
4. GET /api/consensus/history returns 'score' field for history items
"""

import pytest
import requests
import os
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestBuyConsensusScore:
    """Tests for the new buy consensus scoring feature"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup auth token for all tests"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test30415@designtest.com", "password": "test123456"},
            headers={"Content-Type": "application/json"}
        )
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        self.token = login_response.json()["access_token"]
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def test_api_health(self):
        """Test API health endpoint"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
        print("PASS: API health check")

    def test_search_returns_score_field(self):
        """POST /api/consensus/search returns 'score' field (integer 1-10)"""
        response = requests.post(
            f"{BASE_URL}/api/consensus/search",
            json={
                "ticker": "AAPL",
                "asset_type": "action",
                "timeframe": "moyen_terme",
                "model": "gpt-5.2"
            },
            headers=self.headers,
            timeout=90
        )
        
        assert response.status_code == 200, f"Search failed: {response.text}"
        data = response.json()
        
        # Verify score field exists
        assert "score" in data, f"'score' field missing from response. Keys: {data.keys()}"
        
        # Verify score is an integer between 1-10 (or None)
        score = data["score"]
        if score is not None:
            assert isinstance(score, int), f"Score should be integer, got {type(score)}"
            assert 1 <= score <= 10, f"Score should be 1-10, got {score}"
            print(f"PASS: Search returns score={score} for AAPL")
        else:
            print("PASS: Search returns score=None (AI did not provide score)")
        
        # Verify other required fields still present
        assert "ticker" in data
        assert "recommendation" in data
        assert "confidence" in data
        assert "consensus" in data
        
        return data
    
    def test_compare_returns_score_for_each_model(self):
        """POST /api/consensus/compare returns 'score' field for each of 3 models"""
        response = requests.post(
            f"{BASE_URL}/api/consensus/compare",
            json={
                "ticker": "MSFT",
                "asset_type": "action",
                "timeframe": "moyen_terme"
            },
            headers=self.headers,
            timeout=120  # Compare calls 3 models in parallel
        )
        
        assert response.status_code == 200, f"Compare failed: {response.text}"
        data = response.json()
        
        # Verify results array with 3 models
        assert "results" in data, f"'results' field missing. Keys: {data.keys()}"
        results = data["results"]
        assert len(results) == 3, f"Expected 3 model results, got {len(results)}"
        
        models_with_score = []
        for result in results:
            model_name = result.get("model", "unknown")
            
            # Verify score field exists in each result
            assert "score" in result, f"'score' field missing from {model_name}. Keys: {result.keys()}"
            
            score = result["score"]
            if score is not None:
                assert isinstance(score, int), f"{model_name}: Score should be integer, got {type(score)}"
                assert 1 <= score <= 10, f"{model_name}: Score should be 1-10, got {score}"
                models_with_score.append(f"{model_name}={score}")
            else:
                models_with_score.append(f"{model_name}=None")
        
        print(f"PASS: Compare returns scores for all 3 models: {', '.join(models_with_score)}")
        return data
    
    def test_suggestions_returns_score_for_each_ticker(self):
        """POST /api/consensus/suggestions returns 'score' field for each suggested ticker"""
        response = requests.post(
            f"{BASE_URL}/api/consensus/suggestions",
            json={
                "asset_type": "action",
                "regulation": "us",
                "horizon": "1_an",
                "model": "gpt-5.2"
            },
            headers=self.headers,
            timeout=90
        )
        
        assert response.status_code == 200, f"Suggestions failed: {response.text}"
        data = response.json()
        
        # Verify suggestions array
        assert "suggestions" in data, f"'suggestions' field missing. Keys: {data.keys()}"
        suggestions = data["suggestions"]
        assert len(suggestions) > 0, "No suggestions returned"
        
        scores_found = []
        for i, item in enumerate(suggestions):
            ticker = item.get("ticker", "unknown")
            
            # Verify score field exists
            assert "score" in item, f"'score' field missing from suggestion #{i+1} ({ticker}). Keys: {item.keys()}"
            
            score = item["score"]
            if score is not None:
                assert isinstance(score, int), f"{ticker}: Score should be integer, got {type(score)}"
                assert 1 <= score <= 10, f"{ticker}: Score should be 1-10, got {score}"
                scores_found.append(score)
        
        print(f"PASS: Suggestions returns {len(suggestions)} items with scores: {scores_found[:5]}...")
        
        # Verify suggestions are sorted by score (highest first)
        non_null_scores = [s for s in scores_found if s is not None]
        if len(non_null_scores) >= 2:
            # Allow for ties and small variance, just check first score >= last score
            assert non_null_scores[0] >= non_null_scores[-1], f"Suggestions should be ranked by score. Got: {non_null_scores}"
            print(f"PASS: Suggestions ranked by score (first={non_null_scores[0]}, last={non_null_scores[-1]})")
        
        return data
    
    def test_history_returns_score_field(self):
        """GET /api/consensus/history returns 'score' field for history items"""
        # First ensure there's data in history by doing a search
        search_response = requests.post(
            f"{BASE_URL}/api/consensus/search",
            json={
                "ticker": "GOOG",
                "asset_type": "action",
                "timeframe": "court_terme",
                "model": "gpt-5.2"
            },
            headers=self.headers,
            timeout=90
        )
        assert search_response.status_code == 200, f"Search failed: {search_response.text}"
        
        # Now fetch history
        response = requests.get(
            f"{BASE_URL}/api/consensus/history",
            headers=self.headers,
            timeout=30
        )
        
        assert response.status_code == 200, f"History failed: {response.text}"
        data = response.json()
        
        assert isinstance(data, list), f"History should be a list, got {type(data)}"
        assert len(data) > 0, "History is empty"
        
        # Check first few items have score field
        for i, item in enumerate(data[:5]):
            ticker = item.get("ticker", "unknown")
            assert "score" in item, f"'score' field missing from history item #{i+1} ({ticker}). Keys: {item.keys()}"
            
            score = item.get("score")
            if score is not None:
                assert isinstance(score, int), f"History {ticker}: Score should be integer, got {type(score)}"
                assert 1 <= score <= 10, f"History {ticker}: Score should be 1-10, got {score}"
        
        print(f"PASS: History returns {len(data)} items with 'score' field")
        return data


class TestScoreSchemaValidation:
    """Tests for score field schema in Pydantic models"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup auth token"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "test30415@designtest.com", "password": "test123456"},
            headers={"Content-Type": "application/json"}
        )
        assert login_response.status_code == 200
        self.token = login_response.json()["access_token"]
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def test_search_detail_returns_score(self):
        """GET /api/consensus/search/{id} returns 'score' field"""
        # First do a search to get an ID
        search_response = requests.post(
            f"{BASE_URL}/api/consensus/search",
            json={
                "ticker": "NVDA",
                "asset_type": "action",
                "timeframe": "long_terme",
                "model": "claude-sonnet-4.5"
            },
            headers=self.headers,
            timeout=90
        )
        assert search_response.status_code == 200
        search_data = search_response.json()
        search_id = search_data["id"]
        
        # Fetch the detail
        response = requests.get(
            f"{BASE_URL}/api/consensus/search/{search_id}",
            headers=self.headers,
            timeout=30
        )
        
        assert response.status_code == 200, f"Search detail failed: {response.text}"
        data = response.json()
        
        assert "score" in data, f"'score' field missing from search detail. Keys: {data.keys()}"
        print(f"PASS: Search detail for {search_id} returns score={data.get('score')}")
    
    def test_watchlist_refresh_returns_score(self):
        """POST /api/consensus/watchlist/{id}/refresh returns 'score' field"""
        # First add to watchlist
        add_response = requests.post(
            f"{BASE_URL}/api/consensus/watchlist",
            json={
                "ticker": "AMZN",
                "asset_type": "action",
                "timeframe": "moyen_terme"
            },
            headers=self.headers,
            timeout=30
        )
        
        if add_response.status_code == 400:
            # Already in watchlist, get existing
            watchlist_response = requests.get(
                f"{BASE_URL}/api/consensus/watchlist",
                headers=self.headers,
                timeout=30
            )
            assert watchlist_response.status_code == 200
            watchlist = watchlist_response.json()
            amzn_item = next((w for w in watchlist if w["ticker"] == "AMZN"), None)
            if not amzn_item:
                pytest.skip("AMZN not in watchlist and couldn't add")
            watchlist_id = amzn_item["id"]
        else:
            assert add_response.status_code == 200 or add_response.status_code == 201
            watchlist_id = add_response.json()["id"]
        
        # Refresh the watchlist item
        response = requests.post(
            f"{BASE_URL}/api/consensus/watchlist/{watchlist_id}/refresh?model=gpt-5.2",
            json={},
            headers=self.headers,
            timeout=90
        )
        
        assert response.status_code == 200, f"Watchlist refresh failed: {response.text}"
        data = response.json()
        
        assert "score" in data, f"'score' field missing from watchlist refresh. Keys: {data.keys()}"
        score = data.get("score")
        if score is not None:
            assert 1 <= score <= 10, f"Score should be 1-10, got {score}"
        print(f"PASS: Watchlist refresh returns score={score}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
