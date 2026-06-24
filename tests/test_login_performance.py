import sys
import os
# Add parent directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from utils.api_client import APIClient
from utils.statistics import calculate_stats
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

# API URLs
NEW_API_URL = os.getenv('NEW_API_URL', 'https://new.nextflag-api-backend.com/graphql')
PREV_API_URL = os.getenv('PREV_API_URL', 'http://nextflag-api-backend.com/graphql')

# Test credentials
TEST_EMAIL = os.getenv('TEST_EMAIL', 'test@example.com')
TEST_PASSWORD = os.getenv('TEST_PASSWORD', 'testpassword123')

class TestLoginPerformance:
    """Test class for comparing login API performance"""
    
    @pytest.fixture
    def prev_client(self):
        """Previous API client fixture"""
        return APIClient(PREV_API_URL, "Previous API")
    
    @pytest.fixture
    def new_client(self):
        """New API client fixture"""
        return APIClient(NEW_API_URL, "New API")
    
    def test_single_login_comparison(self, prev_client, new_client):
        """Test 1: Compare single login request performance"""
        print(f"\n{'='*70}")
        print(f"TEST 1: Single Login Request Comparison")
        print(f"{'='*70}")
        print(f"Time: {datetime.now()}")
        
        # Test Previous API
        print(f"\n📡 Testing Previous API...")
        prev_result = prev_client.send_login_request(TEST_EMAIL, TEST_PASSWORD)
        
        # Test New API
        print(f"📡 Testing New API...")
        new_result = new_client.send_login_request(TEST_EMAIL, TEST_PASSWORD)
        
        # Display results
        print(f"\n{'─'*50}")
        print(f"📊 RESULTS:")
        print(f"{'─'*50}")
        
        prev_time_ms = prev_result['response_time'] * 1000
        new_time_ms = new_result['response_time'] * 1000
        
        print(f"Previous API: {prev_time_ms:.2f}ms (Status: {prev_result['status_code']})")
        print(f"New API:     {new_time_ms:.2f}ms (Status: {new_result['status_code']})")
        
        # Calculate difference
        diff_ms = new_time_ms - prev_time_ms
        diff_percent = ((new_time_ms - prev_time_ms) / prev_time_ms) * 100 if prev_time_ms > 0 else 0
        
        print(f"\nDifference: {diff_ms:+.2f}ms ({diff_percent:+.1f}%)")
        
        # Assertions
        assert prev_result['success'], f"Previous API login failed: {prev_result.get('error')}"
        assert new_result['success'], f"New API login failed: {new_result.get('error')}"
        
        # Check if new API is not significantly slower (allow 20% slower)
        if diff_percent > 20:
            pytest.warn(f"New API is {diff_percent:.1f}% slower than previous API")
    
    @pytest.mark.parametrize("num_requests", [10, 20])
    def test_batch_login_performance(self, prev_client, new_client, num_requests):
        """Test 2: Batch login requests performance comparison"""
        print(f"\n{'='*70}")
        print(f"TEST 2: Batch Login Performance - {num_requests} requests each")
        print(f"{'='*70}")
        
        # Test Previous API
        print(f"\n🔄 Running {num_requests} login requests on PREVIOUS API...")
        prev_results = prev_client.send_batch_requests(TEST_EMAIL, TEST_PASSWORD, num_requests)
        prev_stats = calculate_stats(prev_results)
        
        # Test New API
        print(f"🔄 Running {num_requests} login requests on NEW API...")
        new_results = new_client.send_batch_requests(TEST_EMAIL, TEST_PASSWORD, num_requests)
        new_stats = calculate_stats(new_results)
        
        # Display comparative results
        print(f"\n{'─'*50}")
        print(f"📊 PERFORMANCE COMPARISON")
        print(f"{'─'*50}")
        
        if prev_stats and 'mean_time' in prev_stats:
            print(f"\n{'Metric':<25} {'Previous API':<20} {'New API':<20}")
            print(f"{'─'*80}")
            print(f"{'Mean Response Time':<25} {prev_stats['mean_time']:>8.2f} ms    {new_stats['mean_time']:>8.2f} ms")
            print(f"{'Median Response Time':<25} {prev_stats['median_time']:>8.2f} ms    {new_stats['median_time']:>8.2f} ms")
            print(f"{'Min Response Time':<25} {prev_stats['min_time']:>8.2f} ms    {new_stats['min_time']:>8.2f} ms")
            print(f"{'Max Response Time':<25} {prev_stats['max_time']:>8.2f} ms    {new_stats['max_time']:>8.2f} ms")
            print(f"{'Success Rate':<25} {prev_stats['success_rate']:>7.1f}%      {new_stats['success_rate']:>7.1f}%")
            
            # Calculate improvement
            improvement = ((prev_stats['mean_time'] - new_stats['mean_time']) / prev_stats['mean_time']) * 100
            print(f"\n{'─'*50}")
            if improvement > 0:
                print(f"✅ New API is {improvement:.1f}% FASTER than previous API")
            elif improvement < 0:
                print(f"⚠️  New API is {abs(improvement):.1f}% SLOWER than previous API")
            else:
                print(f"📊 Both APIs have similar performance")
            
            # Assertions
            assert prev_stats['success_rate'] > 90, f"Previous API success rate too low: {prev_stats['success_rate']}%"
            assert new_stats['success_rate'] > 90, f"New API success rate too low: {new_stats['success_rate']}%"
            assert improvement > -20, f"New API performance is {abs(improvement):.1f}% worse than threshold allows"
        else:
            print("❌ Could not calculate statistics - insufficient successful requests")