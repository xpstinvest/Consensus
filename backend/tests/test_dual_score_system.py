"""
Tests for Dual Score System Feature
Tests the NEW dual-score system with separate score_market and score_technical fields.

Features tested:
1. POST /api/consensus/search returns both score_market (AI) and score_technical (algorithmic)
2. POST /api/consensus/compare returns score_market per model + shared score_technical
3. POST /api/consensus/suggestions returns score_market, score_technical, and technical data for each ticker
4. Technical analysis panel data (RSI, MACD, SMA, Bollinger) returned correctly
5. Watchlist refresh returns both scores
"""

import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestDualScoreSearch:
    """Tests for dual score in /api/consensus/search endpoint"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup auth token for all tests"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "testuser@example.com", "password": "testpass123"},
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

    def test_search_returns_dual_scores(self):
        """POST /api/consensus/search returns both score_market and score_technical"""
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
        
        # Verify score_market field exists (AI-based score)
        assert "score_market" in data, f"'score_market' field missing. Keys: {data.keys()}"
        score_market = data["score_market"]
        if score_market is not None:
            assert isinstance(score_market, int), f"score_market should be int, got {type(score_market)}"
            assert 1 <= score_market <= 10, f"score_market should be 1-10, got {score_market}"
            print(f"PASS: score_market = {score_market}")
        else:
            print("INFO: score_market is None (AI did not provide)")
        
        # Verify score_technical field exists (algorithmic score)
        assert "score_technical" in data, f"'score_technical' field missing. Keys: {data.keys()}"
        score_technical = data["score_technical"]
        if score_technical is not None:
            assert isinstance(score_technical, int), f"score_technical should be int, got {type(score_technical)}"
            assert 1 <= score_technical <= 10, f"score_technical should be 1-10, got {score_technical}"
            print(f"PASS: score_technical = {score_technical}")
        else:
            print("INFO: score_technical is None")
        
        # Verify technical indicators are present
        assert "technical" in data, f"'technical' field missing. Keys: {data.keys()}"
        tech = data.get("technical")
        if tech:
            print(f"PASS: Technical data present with fields: {list(tech.keys())[:5]}...")
        
        print(f"PASS: Search returns AAPL with score_market={score_market}, score_technical={score_technical}")
        return data

    def test_search_returns_technical_indicators(self):
        """POST /api/consensus/search returns technical analysis data (RSI, MACD, SMA, Bollinger)"""
        response = requests.post(
            f"{BASE_URL}/api/consensus/search",
            json={
                "ticker": "MSFT",
                "asset_type": "action",
                "timeframe": "court_terme",
                "model": "gemini-3-flash"
            },
            headers=self.headers,
            timeout=90
        )
        
        assert response.status_code == 200, f"Search failed: {response.text}"
        data = response.json()
        
        # Verify technical field
        assert "technical" in data, f"'technical' field missing"
        tech = data.get("technical")
        
        if tech:
            # RSI
            if tech.get("rsi_14") is not None:
                assert 0 <= tech["rsi_14"] <= 100, f"RSI should be 0-100, got {tech['rsi_14']}"
                print(f"PASS: RSI(14) = {tech['rsi_14']}")
            
            # MACD
            if tech.get("macd") is not None:
                print(f"PASS: MACD = {tech['macd']}, Signal = {tech.get('macd_signal')}, Histogram = {tech.get('macd_histogram')}")
            
            # SMA
            sma_fields = ["sma_20", "sma_50", "sma_200"]
            for field in sma_fields:
                if tech.get(field) is not None:
                    assert tech[field] > 0, f"{field} should be positive"
            print(f"PASS: SMA values - 20={tech.get('sma_20')}, 50={tech.get('sma_50')}, 200={tech.get('sma_200')}")
            
            # Bollinger Bands
            if tech.get("bollinger_upper") is not None:
                assert tech["bollinger_upper"] > tech["bollinger_lower"], "Bollinger upper > lower"
                print(f"PASS: Bollinger Bands - Upper={tech['bollinger_upper']}, Middle={tech.get('bollinger_middle')}, Lower={tech['bollinger_lower']}")
            
            # Current price
            if tech.get("current_price") is not None:
                assert tech["current_price"] > 0
                print(f"PASS: Current price = {tech['current_price']}")
            
            # Support/Resistance
            if tech.get("support") and tech.get("resistance"):
                print(f"PASS: Support = {tech['support']}, Resistance = {tech['resistance']}")
        
        print(f"PASS: MSFT technical analysis data returned successfully")
        return data


class TestDualScoreCompare:
    """Tests for dual score in /api/consensus/compare endpoint"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup auth token"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "testuser@example.com", "password": "testpass123"},
            headers={"Content-Type": "application/json"}
        )
        assert login_response.status_code == 200
        self.token = login_response.json()["access_token"]
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def test_compare_returns_score_market_per_model(self):
        """POST /api/consensus/compare returns score_market for each of 3 models"""
        response = requests.post(
            f"{BASE_URL}/api/consensus/compare",
            json={
                "ticker": "NVDA",
                "asset_type": "action",
                "timeframe": "moyen_terme"
            },
            headers=self.headers,
            timeout=180  # Compare calls 3 models in parallel, can take time
        )
        
        assert response.status_code == 200, f"Compare failed: {response.text}"
        data = response.json()
        
        # Verify results array with 3 models
        assert "results" in data, f"'results' field missing"
        results = data["results"]
        assert len(results) == 3, f"Expected 3 model results, got {len(results)}"
        
        models_checked = []
        for result in results:
            model_name = result.get("model", "unknown")
            
            # Each model result should have score_market
            assert "score_market" in result, f"'score_market' missing from {model_name}"
            score_market = result["score_market"]
            if score_market is not None:
                assert isinstance(score_market, int), f"{model_name}: score_market should be int"
                assert 1 <= score_market <= 10, f"{model_name}: score_market should be 1-10, got {score_market}"
                models_checked.append(f"{model_name}={score_market}")
            else:
                models_checked.append(f"{model_name}=None")
        
        print(f"PASS: Compare returns score_market for all 3 models: {', '.join(models_checked)}")
        return data

    def test_compare_returns_shared_technical_score(self):
        """POST /api/consensus/compare returns shared score_technical (same for all models)"""
        response = requests.post(
            f"{BASE_URL}/api/consensus/compare",
            json={
                "ticker": "GOOG",
                "asset_type": "action",
                "timeframe": "long_terme"
            },
            headers=self.headers,
            timeout=180
        )
        
        assert response.status_code == 200, f"Compare failed: {response.text}"
        data = response.json()
        
        # Verify shared score_technical at top level
        assert "score_technical" in data, f"'score_technical' missing at top level. Keys: {data.keys()}"
        score_technical = data["score_technical"]
        if score_technical is not None:
            assert isinstance(score_technical, int), f"score_technical should be int, got {type(score_technical)}"
            assert 1 <= score_technical <= 10, f"score_technical should be 1-10, got {score_technical}"
        print(f"PASS: Shared score_technical = {score_technical}")
        
        # Verify technical data at top level
        assert "technical" in data, f"'technical' missing at top level"
        tech = data.get("technical")
        if tech:
            print(f"PASS: Technical data present at compare level: {list(tech.keys())[:5]}...")
        
        return data


class TestDualScoreSuggestions:
    """Tests for dual score in /api/consensus/suggestions endpoint"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup auth token"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "testuser@example.com", "password": "testpass123"},
            headers={"Content-Type": "application/json"}
        )
        assert login_response.status_code == 200
        self.token = login_response.json()["access_token"]
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def test_suggestions_returns_dual_scores_per_ticker(self):
        """POST /api/consensus/suggestions returns score_market and score_technical for each ticker"""
        response = requests.post(
            f"{BASE_URL}/api/consensus/suggestions",
            json={
                "asset_type": "action",
                "regulation": "us",
                "horizon": "1_an",
                "model": "gemini-3-flash"  # Using Gemini as GPT-5.2 can be flaky
            },
            headers=self.headers,
            timeout=120  # Suggestions can take 60+ seconds
        )
        
        assert response.status_code == 200, f"Suggestions failed: {response.text}"
        data = response.json()
        
        # Verify suggestions array
        assert "suggestions" in data, f"'suggestions' field missing"
        suggestions = data["suggestions"]
        assert len(suggestions) > 0, "No suggestions returned"
        
        market_scores = []
        tech_scores = []
        
        for i, item in enumerate(suggestions):
            ticker = item.get("ticker", "unknown")
            
            # Verify score_market
            assert "score_market" in item, f"'score_market' missing from suggestion #{i+1} ({ticker})"
            score_market = item["score_market"]
            if score_market is not None:
                assert 1 <= score_market <= 10, f"{ticker}: score_market should be 1-10"
                market_scores.append(score_market)
            
            # Verify score_technical
            assert "score_technical" in item, f"'score_technical' missing from suggestion #{i+1} ({ticker})"
            score_technical = item["score_technical"]
            if score_technical is not None:
                assert 1 <= score_technical <= 10, f"{ticker}: score_technical should be 1-10"
                tech_scores.append(score_technical)
        
        print(f"PASS: {len(suggestions)} suggestions returned")
        print(f"PASS: Market scores (first 5): {market_scores[:5]}")
        print(f"PASS: Technical scores (first 5): {tech_scores[:5]}")
        return data

    def test_suggestions_returns_technical_data_per_ticker(self):
        """POST /api/consensus/suggestions returns technical analysis data for each ticker"""
        response = requests.post(
            f"{BASE_URL}/api/consensus/suggestions",
            json={
                "asset_type": "etf",
                "regulation": "tout",
                "horizon": "6_mois",
                "model": "claude-sonnet-4.5"
            },
            headers=self.headers,
            timeout=120
        )
        
        assert response.status_code == 200, f"Suggestions failed: {response.text}"
        data = response.json()
        
        suggestions = data.get("suggestions", [])
        assert len(suggestions) > 0, "No suggestions returned"
        
        tickers_with_tech = []
        
        for i, item in enumerate(suggestions[:5]):  # Check first 5
            ticker = item.get("ticker", "unknown")
            
            # Verify technical field exists
            assert "technical" in item, f"'technical' missing from {ticker}"
            tech = item.get("technical")
            
            if tech:
                tickers_with_tech.append(ticker)
                # Verify key indicators present
                assert "rsi_14" in tech or "sma_20" in tech or "current_price" in tech, f"No technical indicators for {ticker}"
        
        print(f"PASS: {len(tickers_with_tech)} tickers have technical data: {tickers_with_tech}")
        return data


class TestDualScoreWatchlist:
    """Tests for dual score in watchlist refresh endpoint"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup auth token"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "testuser@example.com", "password": "testpass123"},
            headers={"Content-Type": "application/json"}
        )
        assert login_response.status_code == 200
        self.token = login_response.json()["access_token"]
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def test_watchlist_refresh_returns_dual_scores(self):
        """POST /api/consensus/watchlist/{id}/refresh returns both score_market and score_technical"""
        # First add to watchlist
        add_response = requests.post(
            f"{BASE_URL}/api/consensus/watchlist",
            json={
                "ticker": "TSLA",
                "asset_type": "action",
                "timeframe": "court_terme"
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
            tsla_item = next((w for w in watchlist if w["ticker"] == "TSLA"), None)
            if not tsla_item:
                # Try adding with different ticker
                add_response = requests.post(
                    f"{BASE_URL}/api/consensus/watchlist",
                    json={
                        "ticker": "META",
                        "asset_type": "action",
                        "timeframe": "court_terme"
                    },
                    headers=self.headers,
                    timeout=30
                )
                if add_response.status_code != 200:
                    pytest.skip("Could not add test ticker to watchlist")
                watchlist_id = add_response.json()["id"]
            else:
                watchlist_id = tsla_item["id"]
        else:
            assert add_response.status_code in [200, 201], f"Add to watchlist failed: {add_response.text}"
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
        
        # Verify score_market
        assert "score_market" in data, f"'score_market' missing from refresh response"
        score_market = data.get("score_market")
        if score_market is not None:
            assert 1 <= score_market <= 10
        print(f"PASS: Refresh score_market = {score_market}")
        
        # Verify score_technical
        assert "score_technical" in data, f"'score_technical' missing from refresh response"
        score_technical = data.get("score_technical")
        if score_technical is not None:
            assert 1 <= score_technical <= 10
        print(f"PASS: Refresh score_technical = {score_technical}")
        
        # Verify technical data
        assert "technical" in data, f"'technical' missing from refresh response"
        print(f"PASS: Watchlist refresh returns both scores")
        return data


class TestDualScoreHistory:
    """Tests for dual score in history endpoints"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup auth token"""
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "testuser@example.com", "password": "testpass123"},
            headers={"Content-Type": "application/json"}
        )
        assert login_response.status_code == 200
        self.token = login_response.json()["access_token"]
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def test_history_returns_dual_scores(self):
        """GET /api/consensus/history returns both score_market and score_technical"""
        response = requests.get(
            f"{BASE_URL}/api/consensus/history",
            headers=self.headers,
            timeout=30
        )
        
        assert response.status_code == 200, f"History failed: {response.text}"
        data = response.json()
        
        assert isinstance(data, list), f"History should be list, got {type(data)}"
        
        if len(data) > 0:
            item = data[0]  # Check first item
            
            # Verify score_market (may also be 'score' for backward compat)
            has_market_score = "score_market" in item or "score" in item
            assert has_market_score, f"Neither 'score_market' nor 'score' in history item. Keys: {item.keys()}"
            
            # Verify score_technical
            assert "score_technical" in item, f"'score_technical' missing from history item"
            
            print(f"PASS: History item has score_market={item.get('score_market', item.get('score'))}, score_technical={item.get('score_technical')}")
        else:
            print("INFO: History is empty, will be populated by other tests")
        
        return data


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
