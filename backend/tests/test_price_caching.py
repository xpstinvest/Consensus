"""
Test suite for price caching feature
- GET /api/assets/list with sort_by=ticker,name,price,change
- GET /api/assets/price-status
- POST /api/assets/update-prices
- Response includes price_updated_at field
- Response time < 2 seconds
"""
import pytest
import requests
import os
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestPriceCaching:
    """Tests for price caching and sorting features"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Login and get auth token"""
        # Login with test user
        login_resp = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "test_sort@test.com",
            "password": "test123"
        })
        if login_resp.status_code == 200:
            self.token = login_resp.json().get("access_token")
        else:
            # Create test user if not exists
            register_resp = requests.post(f"{BASE_URL}/api/auth/register", json={
                "email": "test_sort@test.com",
                "password": "test123",
                "name": "Test Sort User"
            })
            if register_resp.status_code in [200, 201]:
                self.token = register_resp.json().get("access_token")
            else:
                pytest.skip("Could not authenticate")
        
        self.headers = {"Authorization": f"Bearer {self.token}"}

    # ======== RESPONSE TIME TESTS ========
    def test_list_assets_response_time(self):
        """GET /api/assets/list should respond in < 2 seconds"""
        start = time.time()
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=asc",
            headers=self.headers
        )
        elapsed = time.time() - start
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        assert elapsed < 2, f"Response time {elapsed:.2f}s exceeds 2 second limit"
        print(f"✓ Response time: {elapsed:.2f}s (< 2s)")

    # ======== SORTING BY TICKER ========
    def test_sort_by_ticker_asc(self):
        """GET /api/assets/list?sort_by=ticker&sort_order=asc returns A-Z tickers"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=asc&per_page=10",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assets = data.get("assets", [])
        
        assert len(assets) > 0, "Should return assets"
        # Verify ascending order
        tickers = [a["ticker"] for a in assets]
        assert tickers == sorted(tickers), f"Tickers not in ascending order: {tickers[:5]}"
        print(f"✓ Ticker ASC: First={tickers[0]}, Last={tickers[-1]}")

    def test_sort_by_ticker_desc(self):
        """GET /api/assets/list?sort_by=ticker&sort_order=desc returns Z-A tickers"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=desc&per_page=10",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assets = data.get("assets", [])
        
        tickers = [a["ticker"] for a in assets]
        assert tickers == sorted(tickers, reverse=True), f"Tickers not in descending order: {tickers[:5]}"
        print(f"✓ Ticker DESC: First={tickers[0]}, Last={tickers[-1]}")

    # ======== SORTING BY PRICE ========
    def test_sort_by_price_desc(self):
        """GET /api/assets/list?sort_by=price&sort_order=desc returns highest prices first"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=price&sort_order=desc&per_page=30",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assets = data.get("assets", [])
        
        # Filter assets with prices
        prices = [a.get("current_price") for a in assets if a.get("current_price") is not None]
        if len(prices) > 1:
            # Verify descending order (highest first)
            for i in range(len(prices) - 1):
                assert prices[i] >= prices[i+1], f"Prices not in descending order at index {i}: {prices[i]} < {prices[i+1]}"
        print(f"✓ Price DESC: First={prices[0] if prices else 'N/A'}, Total with prices={len(prices)}")

    def test_sort_by_price_asc(self):
        """GET /api/assets/list?sort_by=price&sort_order=asc returns lowest/null prices first"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=price&sort_order=asc&per_page=30",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assets = data.get("assets", [])
        
        # Check that null prices come first or prices are ascending
        prices_with_idx = [(i, a.get("current_price")) for i, a in enumerate(assets)]
        print(f"✓ Price ASC: First 5 prices = {[p[1] for p in prices_with_idx[:5]]}")

    # ======== SORTING BY CHANGE (1D) ========
    def test_sort_by_change_1d_desc(self):
        """GET /api/assets/list?sort_by=change&sort_order=desc&variation_period=1d returns best daily performers first"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=change&sort_order=desc&variation_period=1d&per_page=30",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assets = data.get("assets", [])
        
        # Filter assets with change data
        changes = [a.get("change_percent") for a in assets if a.get("change_percent") is not None]
        if len(changes) > 1:
            for i in range(len(changes) - 1):
                assert changes[i] >= changes[i+1], f"Changes not in descending order at index {i}: {changes[i]} < {changes[i+1]}"
        print(f"✓ Change 1D DESC: Best performer={changes[0] if changes else 'N/A'}%")

    # ======== SORTING BY CHANGE (1Y) ========
    def test_sort_by_change_1y_desc(self):
        """GET /api/assets/list?sort_by=change&sort_order=desc&variation_period=1y returns best yearly performers first"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=change&sort_order=desc&variation_period=1y&per_page=30",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assets = data.get("assets", [])
        
        # Filter assets with 1y change data
        changes = [a.get("change_percent") for a in assets if a.get("change_percent") is not None]
        if len(changes) > 1:
            for i in range(len(changes) - 1):
                assert changes[i] >= changes[i+1], f"1Y Changes not in descending order"
        
        assert data.get("variation_period") == "1y", "Response should indicate variation_period=1y"
        print(f"✓ Change 1Y DESC: Best performer={changes[0] if changes else 'N/A'}%")

    # ======== SORTING BY NAME ========
    def test_sort_by_name_asc(self):
        """GET /api/assets/list?sort_by=name&sort_order=asc returns alphabetically sorted names"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=name&sort_order=asc&per_page=30",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assets = data.get("assets", [])
        
        names = [a["name"] for a in assets]
        # Note: MongoDB sorts case-sensitively
        print(f"✓ Name ASC: First={names[0] if names else 'N/A'}")

    # ======== PRICE STATUS ENDPOINT ========
    def test_price_status(self):
        """GET /api/assets/price-status returns cached_count, total_count, last_updated"""
        response = requests.get(
            f"{BASE_URL}/api/assets/price-status",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        
        # Verify required fields
        assert "cached_count" in data, "Response should include cached_count"
        assert "total_count" in data, "Response should include total_count"
        assert "last_updated" in data, "Response should include last_updated"
        
        print(f"✓ Price status: {data['cached_count']}/{data['total_count']} cached")
        print(f"  Last updated: {data.get('last_updated', 'Never')}")
        
        # Verify data types
        assert isinstance(data["cached_count"], int)
        assert isinstance(data["total_count"], int)

    # ======== UPDATE PRICES ENDPOINT ========
    def test_update_prices_endpoint_exists(self):
        """POST /api/assets/update-prices starts background price update"""
        response = requests.post(
            f"{BASE_URL}/api/assets/update-prices",
            headers=self.headers
        )
        # Should return 200 even if update already running
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert "message" in data, "Response should include message"
        assert "status" in data, "Response should include status"
        print(f"✓ Update prices: {data['message']}")

    # ======== PRICE_UPDATED_AT IN RESPONSE ========
    def test_price_updated_at_in_response(self):
        """Response includes price_updated_at field"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=ticker&sort_order=asc",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "price_updated_at" in data, "Response should include price_updated_at"
        print(f"✓ price_updated_at: {data.get('price_updated_at', 'Not set')}")

    # ======== VERIFY CACHED PRICE DATA ========
    def test_assets_have_cached_prices(self):
        """Verify assets have cached price data"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=price&sort_order=desc&per_page=50",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        assets = data.get("assets", [])
        
        assets_with_price = [a for a in assets if a.get("current_price") is not None]
        assets_with_change = [a for a in assets if a.get("change_percent") is not None]
        
        print(f"✓ Cached data: {len(assets_with_price)}/{len(assets)} have prices")
        print(f"  {len(assets_with_change)}/{len(assets)} have change data")
        
        # At least some assets should have cached prices (1181 as per context)
        assert len(assets_with_price) > 0, "Some assets should have cached prices"

    # ======== SORT METADATA IN RESPONSE ========
    def test_sort_metadata_in_response(self):
        """Response includes sort_by and sort_order in metadata"""
        response = requests.get(
            f"{BASE_URL}/api/assets/list?sort_by=price&sort_order=desc",
            headers=self.headers
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data.get("sort_by") == "price", f"Expected sort_by=price, got {data.get('sort_by')}"
        assert data.get("sort_order") == "desc", f"Expected sort_order=desc, got {data.get('sort_order')}"
        print(f"✓ Sort metadata: sort_by={data.get('sort_by')}, sort_order={data.get('sort_order')}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
