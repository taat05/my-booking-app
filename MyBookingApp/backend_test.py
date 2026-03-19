#!/usr/bin/env python3

import requests
import json
import sys
from datetime import datetime, timedelta

class AppointmentBookingSystemTester:
    def __init__(self, base_url="https://slot-embed.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.service_id = None
        self.appointment_id = None
        
    def log(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}
        
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        self.log(f"Testing {name} - {method} {endpoint}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=data)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                self.log(f"✅ PASSED - Status: {response.status_code}")
                try:
                    return success, response.json() if response.text else {}
                except:
                    return success, {}
            else:
                self.log(f"❌ FAILED - Expected {expected_status}, got {response.status_code}")
                self.log(f"   Response: {response.text[:200]}")
                return False, {}

        except Exception as e:
            self.log(f"❌ FAILED - Exception: {str(e)}", "ERROR")
            return False, {}

    # Auth Tests
    def test_register(self):
        """Test user registration"""
        timestamp = datetime.now().strftime("%H%M%S")
        data = {
            "name": f"Test Business {timestamp}",
            "email": f"test{timestamp}@example.com",
            "password": "test123456"
        }
        success, response = self.run_test("User Registration", "POST", "auth/register", 200, data)
        if success and 'token' in response:
            self.token = response['token']
        return success

    def test_login(self):
        """Test user login with admin credentials"""
        data = {
            "email": "admin@test.com",
            "password": "test123"
        }
        success, response = self.run_test("User Login", "POST", "auth/login", 200, data)
        if success and 'token' in response:
            self.token = response['token']
            self.log(f"✅ Token obtained: {self.token[:20]}...")
        return success

    def test_get_me(self):
        """Test get current user endpoint"""
        success, response = self.run_test("Get Current User", "GET", "auth/me", 200)
        return success

    # Services Tests
    def test_create_service(self):
        """Test service creation"""
        data = {
            "name": "Test Haircut Service",
            "description": "A professional haircut service for testing",
            "duration": 45,
            "price": 35.00,
            "buffer_time": 15,
            "is_active": True,
            "color": "#6366f1"
        }
        success, response = self.run_test("Create Service", "POST", "services", 200, data)
        if success and 'id' in response:
            self.service_id = response['id']
            self.log(f"✅ Service created with ID: {self.service_id}")
        return success

    def test_get_services(self):
        """Test list services"""
        success, response = self.run_test("List Services", "GET", "services", 200)
        return success

    def test_get_service_by_id(self):
        """Test get specific service"""
        if not self.service_id:
            self.log("❌ No service_id available for testing", "ERROR")
            return False
        success, response = self.run_test("Get Service by ID", "GET", f"services/{self.service_id}", 200)
        return success

    def test_update_service(self):
        """Test service update"""
        if not self.service_id:
            self.log("❌ No service_id available for testing", "ERROR")
            return False
        data = {
            "name": "Updated Test Haircut Service",
            "price": 40.00
        }
        success, response = self.run_test("Update Service", "PUT", f"services/{self.service_id}", 200, data)
        return success

    # Appointments Tests
    def test_create_appointment(self):
        """Test appointment creation"""
        if not self.service_id:
            self.log("❌ No service_id available for testing", "ERROR")
            return False
        
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        data = {
            "service_id": self.service_id,
            "customer_name": "John Doe",
            "customer_email": "john.doe@example.com",
            "customer_phone": "555-123-4567",
            "date": tomorrow,
            "start_time": "10:00",
            "notes": "Test appointment"
        }
        success, response = self.run_test("Create Appointment", "POST", "appointments", 200, data)
        if success and 'id' in response:
            self.appointment_id = response['id']
            self.log(f"✅ Appointment created with ID: {self.appointment_id}")
        return success

    def test_get_appointments(self):
        """Test list appointments"""
        success, response = self.run_test("List Appointments", "GET", "appointments", 200)
        return success

    def test_update_appointment(self):
        """Test appointment update"""
        if not self.appointment_id:
            self.log("❌ No appointment_id available for testing", "ERROR")
            return False
        data = {
            "notes": "Updated test appointment notes"
        }
        success, response = self.run_test("Update Appointment", "PUT", f"appointments/{self.appointment_id}", 200, data)
        return success

    def test_update_appointment_status(self):
        """Test appointment status update"""
        if not self.appointment_id:
            self.log("❌ No appointment_id available for testing", "ERROR")
            return False
        data = {
            "status": "pending"
        }
        success, response = self.run_test("Update Appointment Status", "PATCH", f"appointments/{self.appointment_id}/status", 200, data)
        return success

    # Settings Tests
    def test_get_settings(self):
        """Test get settings"""
        success, response = self.run_test("Get Settings", "GET", "settings", 200)
        return success

    def test_update_settings(self):
        """Test settings update"""
        data = {
            "business_name": "Test Appointment System",
            "business_description": "A test booking system"
        }
        success, response = self.run_test("Update Settings", "PUT", "settings", 200, data)
        return success

    # Widget Public API Tests (no auth required)
    def test_widget_services(self):
        """Test widget services endpoint (public)"""
        success, response = self.run_test("Widget Get Services", "GET", "widget/services", 200, headers={'Content-Type': 'application/json'})
        return success

    def test_widget_settings(self):
        """Test widget settings endpoint (public)"""
        success, response = self.run_test("Widget Get Settings", "GET", "widget/settings", 200, headers={'Content-Type': 'application/json'})
        return success

    def test_widget_slots(self):
        """Test widget available slots endpoint (public)"""
        if not self.service_id:
            self.log("❌ No service_id available for testing", "ERROR")
            return False
        
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        params = {"service_id": self.service_id, "date": tomorrow}
        success, response = self.run_test("Widget Get Available Slots", "GET", "widget/slots", 200, data=params, headers={'Content-Type': 'application/json'})
        return success

    def test_widget_book(self):
        """Test widget booking endpoint (public)"""
        if not self.service_id:
            self.log("❌ No service_id available for testing", "ERROR")
            return False
        
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        data = {
            "service_id": self.service_id,
            "customer_name": "Jane Smith",
            "customer_email": "jane.smith@example.com",
            "customer_phone": "555-987-6543",
            "date": tomorrow,
            "start_time": "14:00",
            "notes": "Widget booking test"
        }
        success, response = self.run_test("Widget Create Booking", "POST", "widget/book", 200, data, headers={'Content-Type': 'application/json'})
        return success

    # Dashboard Tests
    def test_dashboard_stats(self):
        """Test dashboard stats"""
        success, response = self.run_test("Dashboard Stats", "GET", "dashboard/stats", 200)
        return success

    # Cleanup Tests
    def test_delete_appointment(self):
        """Test appointment deletion"""
        if not self.appointment_id:
            self.log("❌ No appointment_id available for testing", "ERROR")
            return False
        success, response = self.run_test("Delete Appointment", "DELETE", f"appointments/{self.appointment_id}", 200)
        return success

    def test_delete_service(self):
        """Test service deletion"""
        if not self.service_id:
            self.log("❌ No service_id available for testing", "ERROR")
            return False
        success, response = self.run_test("Delete Service", "DELETE", f"services/{self.service_id}", 200)
        return success

    def run_all_tests(self):
        """Run all tests in sequence"""
        self.log("🚀 Starting Appointment Booking System API Tests")
        self.log(f"📍 Testing against: {self.base_url}")
        
        # Authentication Tests
        self.log("\n--- AUTHENTICATION TESTS ---")
        if not self.test_login():
            self.log("❌ Login failed, stopping tests", "ERROR")
            return False
        
        self.test_get_me()
        self.test_register()

        # Services CRUD Tests  
        self.log("\n--- SERVICES CRUD TESTS ---")
        self.test_create_service()
        self.test_get_services()
        self.test_get_service_by_id()
        self.test_update_service()

        # Appointments CRUD Tests
        self.log("\n--- APPOINTMENTS CRUD TESTS ---")
        self.test_create_appointment()
        self.test_get_appointments()
        self.test_update_appointment()
        self.test_update_appointment_status()

        # Settings Tests
        self.log("\n--- SETTINGS TESTS ---")
        self.test_get_settings()
        self.test_update_settings()

        # Widget Public API Tests
        self.log("\n--- WIDGET PUBLIC API TESTS ---")
        self.test_widget_services()
        self.test_widget_settings()
        self.test_widget_slots()
        self.test_widget_book()

        # Dashboard Tests
        self.log("\n--- DASHBOARD TESTS ---")
        self.test_dashboard_stats()

        # Cleanup Tests
        self.log("\n--- CLEANUP TESTS ---")
        self.test_delete_appointment()
        self.test_delete_service()

        # Results Summary
        self.log(f"\n📊 TEST RESULTS:")
        self.log(f"Tests Run: {self.tests_run}")
        self.log(f"Tests Passed: {self.tests_passed}")
        self.log(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.tests_passed == self.tests_run:
            self.log("🎉 All tests passed!")
            return True
        else:
            self.log(f"⚠️ {self.tests_run - self.tests_passed} tests failed")
            return False

def main():
    tester = AppointmentBookingSystemTester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())