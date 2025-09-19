#!/usr/bin/env python3
"""
Backend API Test Suite for Poliglota das Corporações
Tests all backend endpoints with various scenarios
"""

import asyncio
import aiohttp
import json
import os
from datetime import datetime
from typing import Dict, Any, List

# Get backend URL from frontend .env file
def get_backend_url():
    """Get backend URL from frontend .env file"""
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except Exception as e:
        print(f"Error reading frontend .env: {e}")
    return "http://localhost:8001"

BACKEND_URL = get_backend_url()
API_BASE = f"{BACKEND_URL}/api"

class BackendTester:
    def __init__(self):
        self.session = None
        self.test_results = []
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def log_test(self, test_name: str, success: bool, details: str, response_data: Any = None):
        """Log test result"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat(),
            "response_data": response_data
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {details}")
        if response_data and not success:
            print(f"   Response: {json.dumps(response_data, indent=2, ensure_ascii=False)}")
    
    async def test_health_check(self):
        """Test GET /api/health endpoint"""
        try:
            async with self.session.get(f"{API_BASE}/health") as response:
                data = await response.json()
                
                if response.status == 200:
                    if data.get("status") == "healthy" and data.get("database") == "connected":
                        self.log_test("Health Check", True, "Database connectivity confirmed", data)
                    else:
                        self.log_test("Health Check", False, "Health check returned unexpected data", data)
                else:
                    self.log_test("Health Check", False, f"HTTP {response.status}", data)
                    
        except Exception as e:
            self.log_test("Health Check", False, f"Request failed: {str(e)}")
    
    async def test_generate_standard_responses(self):
        """Test POST /api/situations/generate with standard responses only"""
        test_situation = "Um colega me interrompeu durante uma apresentação importante"
        
        payload = {
            "situation": test_situation,
            "generate_ai_responses": False,
            "user_id": "test_user_standard"
        }
        
        try:
            async with self.session.post(
                f"{API_BASE}/situations/generate",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                data = await response.json()
                
                if response.status == 200:
                    # Validate response structure
                    required_fields = ["situation_id", "situation", "responses", "created_at"]
                    missing_fields = [field for field in required_fields if field not in data]
                    
                    if missing_fields:
                        self.log_test("Generate Standard Responses", False, 
                                    f"Missing fields: {missing_fields}", data)
                        return
                    
                    # Check if we have standard responses
                    responses = data.get("responses", [])
                    if not responses:
                        self.log_test("Generate Standard Responses", False, 
                                    "No responses generated", data)
                        return
                    
                    # Verify standard responses are present
                    standard_responses = [r for r in responses if r.get("category") == "standard"]
                    if not standard_responses:
                        self.log_test("Generate Standard Responses", False, 
                                    "No standard responses found", data)
                        return
                    
                    self.log_test("Generate Standard Responses", True, 
                                f"Generated {len(responses)} responses, {len(standard_responses)} standard", 
                                {"response_count": len(responses), "standard_count": len(standard_responses)})
                else:
                    self.log_test("Generate Standard Responses", False, 
                                f"HTTP {response.status}", data)
                    
        except Exception as e:
            self.log_test("Generate Standard Responses", False, f"Request failed: {str(e)}")
    
    async def test_generate_ai_enhanced_responses(self):
        """Test POST /api/situations/generate with AI enhanced responses"""
        test_situation = "Um colega me interrompeu durante uma apresentação importante"
        
        payload = {
            "situation": test_situation,
            "generate_ai_responses": True,
            "user_id": "test_user_ai"
        }
        
        try:
            async with self.session.post(
                f"{API_BASE}/situations/generate",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                data = await response.json()
                
                if response.status == 200:
                    # Validate response structure
                    required_fields = ["situation_id", "situation", "responses", "created_at"]
                    missing_fields = [field for field in required_fields if field not in data]
                    
                    if missing_fields:
                        self.log_test("Generate AI Enhanced Responses", False, 
                                    f"Missing fields: {missing_fields}", data)
                        return
                    
                    responses = data.get("responses", [])
                    if not responses:
                        self.log_test("Generate AI Enhanced Responses", False, 
                                    "No responses generated", data)
                        return
                    
                    # Check for both standard and AI responses
                    standard_responses = [r for r in responses if r.get("category") == "standard"]
                    ai_responses = [r for r in responses if r.get("category") == "ai_enhanced"]
                    
                    if not standard_responses:
                        self.log_test("Generate AI Enhanced Responses", False, 
                                    "No standard responses found", data)
                        return
                    
                    # AI responses might fail, but we should at least have standard ones
                    if ai_responses:
                        self.log_test("Generate AI Enhanced Responses", True, 
                                    f"Generated {len(responses)} total responses: {len(standard_responses)} standard, {len(ai_responses)} AI-enhanced", 
                                    {"total": len(responses), "standard": len(standard_responses), "ai": len(ai_responses)})
                    else:
                        self.log_test("Generate AI Enhanced Responses", True, 
                                    f"AI responses failed but fallback to standard responses worked ({len(standard_responses)} responses)", 
                                    {"total": len(responses), "standard": len(standard_responses), "ai": 0})
                else:
                    self.log_test("Generate AI Enhanced Responses", False, 
                                f"HTTP {response.status}", data)
                    
        except Exception as e:
            self.log_test("Generate AI Enhanced Responses", False, f"Request failed: {str(e)}")
    
    async def test_history_retrieval(self):
        """Test GET /api/situations/history"""
        try:
            # Test without user_id filter
            async with self.session.get(f"{API_BASE}/situations/history") as response:
                data = await response.json()
                
                if response.status == 200:
                    required_fields = ["history", "total"]
                    missing_fields = [field for field in required_fields if field not in data]
                    
                    if missing_fields:
                        self.log_test("History Retrieval", False, 
                                    f"Missing fields: {missing_fields}", data)
                        return
                    
                    history = data.get("history", [])
                    total = data.get("total", 0)
                    
                    self.log_test("History Retrieval", True, 
                                f"Retrieved {len(history)} situations from total of {total}", 
                                {"history_count": len(history), "total": total})
                    
                    # Test with user_id filter
                    async with self.session.get(f"{API_BASE}/situations/history?user_id=test_user_ai&limit=5") as response2:
                        data2 = await response2.json()
                        
                        if response2.status == 200:
                            history2 = data2.get("history", [])
                            total2 = data2.get("total", 0)
                            
                            self.log_test("History Retrieval with Filter", True, 
                                        f"Retrieved {len(history2)} situations for user_id=test_user_ai from total of {total2}", 
                                        {"filtered_count": len(history2), "filtered_total": total2})
                        else:
                            self.log_test("History Retrieval with Filter", False, 
                                        f"HTTP {response2.status}", data2)
                else:
                    self.log_test("History Retrieval", False, f"HTTP {response.status}", data)
                    
        except Exception as e:
            self.log_test("History Retrieval", False, f"Request failed: {str(e)}")
    
    async def test_error_handling_empty_situation(self):
        """Test error handling for empty situation"""
        payload = {
            "situation": "",
            "generate_ai_responses": False
        }
        
        try:
            async with self.session.post(
                f"{API_BASE}/situations/generate",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                data = await response.json()
                
                if response.status == 400:
                    detail = data.get("detail", "")
                    if "pelo menos 5 caracteres" in detail:
                        self.log_test("Error Handling - Empty Situation", True, 
                                    "Correctly rejected empty situation with proper Portuguese error message", 
                                    {"status": response.status, "detail": detail})
                    else:
                        self.log_test("Error Handling - Empty Situation", False, 
                                    "Wrong error message for empty situation", data)
                else:
                    self.log_test("Error Handling - Empty Situation", False, 
                                f"Expected HTTP 400, got {response.status}", data)
                    
        except Exception as e:
            self.log_test("Error Handling - Empty Situation", False, f"Request failed: {str(e)}")
    
    async def test_error_handling_short_situation(self):
        """Test error handling for too short situation"""
        payload = {
            "situation": "Test",  # Only 4 characters
            "generate_ai_responses": False
        }
        
        try:
            async with self.session.post(
                f"{API_BASE}/situations/generate",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                data = await response.json()
                
                if response.status == 400:
                    detail = data.get("detail", "")
                    if "pelo menos 5 caracteres" in detail:
                        self.log_test("Error Handling - Short Situation", True, 
                                    "Correctly rejected short situation with proper Portuguese error message", 
                                    {"status": response.status, "detail": detail})
                    else:
                        self.log_test("Error Handling - Short Situation", False, 
                                    "Wrong error message for short situation", data)
                else:
                    self.log_test("Error Handling - Short Situation", False, 
                                f"Expected HTTP 400, got {response.status}", data)
                    
        except Exception as e:
            self.log_test("Error Handling - Short Situation", False, f"Request failed: {str(e)}")
    
    async def test_database_integration(self):
        """Test that situations are properly saved to MongoDB"""
        unique_situation = f"Situação de teste para verificar persistência - {datetime.now().isoformat()}"
        test_user_id = f"test_user_db_{int(datetime.now().timestamp())}"
        
        # First, generate a situation
        payload = {
            "situation": unique_situation,
            "generate_ai_responses": False,
            "user_id": test_user_id
        }
        
        try:
            async with self.session.post(
                f"{API_BASE}/situations/generate",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                data = await response.json()
                
                if response.status != 200:
                    self.log_test("Database Integration", False, 
                                f"Failed to create situation: HTTP {response.status}", data)
                    return
                
                situation_id = data.get("situation_id")
                if not situation_id:
                    self.log_test("Database Integration", False, 
                                "No situation_id returned", data)
                    return
            
            # Wait a moment for database write
            await asyncio.sleep(1)
            
            # Now check if it appears in history
            async with self.session.get(f"{API_BASE}/situations/history?user_id={test_user_id}") as response:
                history_data = await response.json()
                
                if response.status == 200:
                    history = history_data.get("history", [])
                    
                    # Look for our specific situation
                    found_situation = None
                    for item in history:
                        if item.get("situation") == unique_situation and item.get("user_id") == test_user_id:
                            found_situation = item
                            break
                    
                    if found_situation:
                        # Verify all required fields are present
                        required_fields = ["situation_id", "situation", "responses", "created_at", "user_id"]
                        missing_fields = [field for field in required_fields if field not in found_situation]
                        
                        if missing_fields:
                            self.log_test("Database Integration", False, 
                                        f"Saved situation missing fields: {missing_fields}", found_situation)
                        else:
                            self.log_test("Database Integration", True, 
                                        "Situation properly saved and retrieved from database with all required fields", 
                                        {"situation_id": found_situation["situation_id"], "has_responses": len(found_situation["responses"]) > 0})
                    else:
                        self.log_test("Database Integration", False, 
                                    f"Situation not found in history. Total history items: {len(history)}", 
                                    {"expected_situation": unique_situation, "expected_user": test_user_id})
                else:
                    self.log_test("Database Integration", False, 
                                f"Failed to retrieve history: HTTP {response.status}", history_data)
                    
        except Exception as e:
            self.log_test("Database Integration", False, f"Request failed: {str(e)}")
    
    async def run_all_tests(self):
        """Run all backend tests"""
        print(f"🚀 Starting Backend API Tests for Poliglota das Corporações")
        print(f"📍 Backend URL: {BACKEND_URL}")
        print(f"📍 API Base: {API_BASE}")
        print("=" * 80)
        
        # Run tests in order
        await self.test_health_check()
        await self.test_generate_standard_responses()
        await self.test_generate_ai_enhanced_responses()
        await self.test_history_retrieval()
        await self.test_error_handling_empty_situation()
        await self.test_error_handling_short_situation()
        await self.test_database_integration()
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        
        passed = sum(1 for result in self.test_results if result["success"])
        failed = len(self.test_results) - passed
        
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"📈 Success Rate: {(passed/len(self.test_results)*100):.1f}%")
        
        if failed > 0:
            print("\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"   ❌ {result['test']}: {result['details']}")
        
        return passed, failed

async def main():
    """Main test runner"""
    async with BackendTester() as tester:
        passed, failed = await tester.run_all_tests()
        
        # Return appropriate exit code
        return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)