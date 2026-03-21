#!/usr/bin/env python3
import requests
import sys
from datetime import datetime
import json
import time

class ConsensusAPITester:
    def __init__(self, base_url="https://financial-consensus.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_data = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=None):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name}")
        else:
            print(f"❌ {name} - {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        # Add auth token if available
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
            
        # Add additional headers
        if headers:
            test_headers.update(headers)

        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers)

            success = response.status_code == expected_status
            
            if success:
                self.log_test(name, True)
                try:
                    return response.json()
                except:
                    return response.text
            else:
                details = f"Expected {expected_status}, got {response.status_code}"
                if response.text:
                    try:
                        error_data = response.json()
                        details += f" - {error_data.get('detail', response.text)}"
                    except:
                        details += f" - {response.text}"
                self.log_test(name, False, details)
                return None

        except Exception as e:
            self.log_test(name, False, f"Error: {str(e)}")
            return None

    def test_health_endpoints(self):
        """Test basic health endpoints"""
        print("\n=== TESTING HEALTH ENDPOINTS ===")
        
        # Test root endpoint
        self.run_test("API Root", "GET", "", 200)
        
        # Test health endpoint
        self.run_test("Health Check", "GET", "health", 200)

    def test_user_registration(self, email, password, name):
        """Test user registration"""
        print("\n=== TESTING USER REGISTRATION ===")
        
        response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data={
                "email": email,
                "password": password,
                "name": name
            }
        )
        
        if response:
            self.token = response.get('access_token')
            self.user_data = response.get('user')
            if self.token:
                self.log_test("Token Received in Registration", True)
            else:
                self.log_test("Token Received in Registration", False, "No token in response")
        
        return response is not None

    def test_user_login(self, email, password):
        """Test user login"""
        print("\n=== TESTING USER LOGIN ===")
        
        response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data={
                "email": email,
                "password": password
            }
        )
        
        if response:
            self.token = response.get('access_token')
            self.user_data = response.get('user')
            if self.token:
                self.log_test("Token Received in Login", True)
            else:
                self.log_test("Token Received in Login", False, "No token in response")
        
        return response is not None

    def test_user_profile(self):
        """Test getting user profile"""
        print("\n=== TESTING USER PROFILE ===")
        
        if not self.token:
            self.log_test("User Profile", False, "No auth token available")
            return False
            
        response = self.run_test("Get User Profile", "GET", "auth/me", 200)
        return response is not None

    def test_consensus_search(self):
        """Test consensus search functionality"""
        print("\n=== TESTING CONSENSUS SEARCH ===")
        
        if not self.token:
            self.log_test("Consensus Search", False, "No auth token available")
            return None
            
        search_data = {
            "ticker": "AAPL",
            "asset_type": "action",
            "timeframe": "moyen_terme", 
            "model": "gpt-5.2"
        }
        
        print("   This may take 10-30 seconds as AI generates the consensus...")
        response = self.run_test(
            "Consensus Search - AAPL",
            "POST",
            "consensus/search",
            200,
            data=search_data
        )
        
        if response:
            # Verify response structure
            required_fields = ['id', 'ticker', 'consensus', 'recommendation', 'confidence']
            missing_fields = [field for field in required_fields if field not in response]
            
            if not missing_fields:
                self.log_test("Consensus Response Structure", True)
            else:
                self.log_test("Consensus Response Structure", False, f"Missing fields: {missing_fields}")
                
            # Test specific response content
            if response.get('ticker') == 'AAPL':
                self.log_test("Ticker Match", True)
            else:
                self.log_test("Ticker Match", False, f"Expected AAPL, got {response.get('ticker')}")
        
        return response

    def test_search_history(self):
        """Test search history functionality"""
        print("\n=== TESTING SEARCH HISTORY ===")
        
        if not self.token:
            self.log_test("Search History", False, "No auth token available")
            return None
            
        response = self.run_test("Get Search History", "GET", "consensus/history", 200)
        
        if response is not None:
            if isinstance(response, list):
                self.log_test("History Response Format", True)
                if len(response) > 0:
                    self.log_test("History Contains Items", True)
                    
                    # Check first item structure
                    first_item = response[0]
                    required_fields = ['id', 'ticker', 'recommendation', 'created_at']
                    missing_fields = [field for field in required_fields if field not in first_item]
                    
                    if not missing_fields:
                        self.log_test("History Item Structure", True)
                    else:
                        self.log_test("History Item Structure", False, f"Missing fields: {missing_fields}")
                else:
                    self.log_test("History Contains Items", False, "History is empty")
            else:
                self.log_test("History Response Format", False, "Response is not a list")
        
        return response

    def test_search_detail(self, search_id):
        """Test getting detailed search result"""
        print("\n=== TESTING SEARCH DETAIL ===")
        
        if not self.token:
            self.log_test("Search Detail", False, "No auth token available")
            return None
            
        if not search_id:
            self.log_test("Search Detail", False, "No search ID provided")
            return None
            
        response = self.run_test(
            f"Get Search Detail - {search_id}",
            "GET",
            f"consensus/search/{search_id}",
            200
        )
        
        if response:
            # Verify detailed response has more fields than history
            detailed_fields = ['consensus', 'key_points', 'sources']
            missing_fields = [field for field in detailed_fields if field not in response]
            
            if not missing_fields:
                self.log_test("Detailed Search Structure", True)
            else:
                self.log_test("Detailed Search Structure", False, f"Missing fields: {missing_fields}")
        
        return response

    def test_delete_search(self, search_id):
        """Test deleting a search from history"""
        print("\n=== TESTING SEARCH DELETION ===")
        
        if not self.token:
            self.log_test("Delete Search", False, "No auth token available")
            return False
            
        if not search_id:
            self.log_test("Delete Search", False, "No search ID provided")
            return False
            
        response = self.run_test(
            f"Delete Search - {search_id}",
            "DELETE",
            f"consensus/search/{search_id}",
            200
        )
        
        return response is not None

    def test_unauthorized_access(self):
        """Test unauthorized access to protected endpoints"""
        print("\n=== TESTING UNAUTHORIZED ACCESS ===")
        
        # Temporarily remove token
        temp_token = self.token
        self.token = None
        
        # Test protected endpoints without token
        self.run_test("Unauthorized Profile Access", "GET", "auth/me", 401)
        self.run_test("Unauthorized History Access", "GET", "consensus/history", 401)
        self.run_test("Unauthorized Search Access", "POST", "consensus/search", 401, data={"ticker": "TEST"})
        
        # Restore token
        self.token = temp_token

    def test_invalid_inputs(self):
        """Test API with invalid inputs"""
        print("\n=== TESTING INVALID INPUTS ===")
        
        # Test registration with invalid email
        self.run_test(
            "Registration Invalid Email",
            "POST",
            "auth/register",
            422,
            data={
                "email": "invalid-email",
                "password": "testpass123",
                "name": "Test User"
            }
        )
        
        # Test login with invalid credentials
        self.run_test(
            "Login Invalid Credentials",
            "POST",
            "auth/login",
            401,
            data={
                "email": "nonexistent@test.com",
                "password": "wrongpassword"
            }
        )
        
        if self.token:
            # Test consensus search with missing fields
            self.run_test(
                "Consensus Search Missing Fields",
                "POST",
                "consensus/search",
                422,
                data={
                    "ticker": "AAPL"
                    # Missing required fields
                }
            )

    def generate_report(self):
        """Generate test report"""
        print(f"\n{'='*50}")
        print(f"🔍 CONSENSUS AI API TEST REPORT")
        print(f"{'='*50}")
        print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎯 Base URL: {self.base_url}")
        print(f"📊 Tests Run: {self.tests_run}")
        print(f"✅ Tests Passed: {self.tests_passed}")
        print(f"❌ Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"📈 Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Show failed tests
        failed_tests = [test for test in self.test_results if not test['success']]
        if failed_tests:
            print(f"\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"   - {test['test']}: {test['details']}")
        
        return {
            "tests_run": self.tests_run,
            "tests_passed": self.tests_passed,
            "success_rate": (self.tests_passed/self.tests_run)*100,
            "failed_tests": failed_tests
        }

def main():
    print("🚀 Starting Consensus AI API Tests...")
    
    # Initialize tester
    tester = ConsensusAPITester()
    
    # Generate unique test credentials
    timestamp = datetime.now().strftime('%H%M%S')
    test_email = f"test_user_{timestamp}@test.com"
    test_password = "TestPass123!"
    test_name = f"Test User {timestamp}"
    
    try:
        # 1. Test health endpoints
        tester.test_health_endpoints()
        
        # 2. Test user registration
        if tester.test_user_registration(test_email, test_password, test_name):
            
            # 3. Test user profile
            tester.test_user_profile()
            
            # 4. Test consensus search (this will take some time)
            search_result = tester.test_consensus_search()
            search_id = search_result.get('id') if search_result else None
            
            # 5. Test search history
            tester.test_search_history()
            
            # 6. Test search detail
            if search_id:
                tester.test_search_detail(search_id)
                
                # 7. Test search deletion
                tester.test_delete_search(search_id)
        
        # 8. Test unauthorized access
        tester.test_unauthorized_access()
        
        # 9. Test invalid inputs
        tester.test_invalid_inputs()
        
        # Generate final report
        report = tester.generate_report()
        
        # Return appropriate exit code
        if report['success_rate'] >= 80:
            print(f"\n🎉 Tests mostly successful! ({report['success_rate']:.1f}% pass rate)")
            return 0
        else:
            print(f"\n⚠️  Many tests failed. ({report['success_rate']:.1f}% pass rate)")
            return 1
            
    except KeyboardInterrupt:
        print("\n⚠️  Tests interrupted by user")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error: {str(e)}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)