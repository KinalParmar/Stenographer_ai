#!/usr/bin/env python3
"""
Backend API Testing for LexiScript Stenography System
Tests health check, audio upload validation, transcription workflow, and database operations
"""

import requests
import sys
import json
import io
import wave
import struct
import os
from datetime import datetime
from pathlib import Path

class LexiScriptAPITester:
    def __init__(self, base_url="https://parliament-scribe.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_result(self, test_name, success, details="", response_data=None):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        if response_data:
            result["response_data"] = response_data
            
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")
        if details:
            print(f"    {details}")
        if response_data and isinstance(response_data, dict):
            print(f"    Response: {json.dumps(response_data, indent=2)[:200]}...")
        print()

    def run_test(self, name, method, endpoint, expected_status=200, data=None, files=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if not endpoint.startswith('http') else endpoint
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                if files:
                    response = requests.post(url, files=files, data=data, headers=headers, timeout=120)
                else:
                    response = requests.post(url, json=data, headers=headers, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")

            success = response.status_code == expected_status
            
            try:
                response_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            except:
                response_data = response.text[:500] if response.text else "No response body"

            details = f"Status: {response.status_code}"
            if not success:
                details += f", Expected: {expected_status}"
                if hasattr(response, 'text') and response.text:
                    details += f", Error: {response.text[:200]}"

            self.log_result(name, success, details, response_data if success else None)
            return success, response_data

        except Exception as e:
            self.log_result(name, False, f"Request failed: {str(e)}")
            return False, {}

    def create_test_audio_file(self, filename="test_audio.wav", duration=2):
        """Create a simple test WAV file"""
        try:
            # Generate a simple sine wave audio file
            sample_rate = 44100
            frequency = 440  # A note
            frames = duration * sample_rate
            
            audio_data = []
            for i in range(frames):
                sample = int(32767 * 0.3 * (i % (sample_rate // frequency) < (sample_rate // frequency) // 2))
                audio_data.append(struct.pack('<h', sample))
            
            # Create WAV file in memory
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(b''.join(audio_data))
            
            wav_buffer.seek(0)
            return wav_buffer.getvalue()
            
        except Exception as e:
            print(f"Failed to create test audio: {str(e)}")
            return None

    def test_health_endpoint(self):
        """Test the health check endpoint"""
        return self.run_test("Health Check", "GET", "health", 200)

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        return self.run_test("Root Endpoint", "GET", "", 200)

    def test_file_validation(self):
        """Test file upload validation"""
        # Test invalid file type
        invalid_file = io.BytesIO(b"This is not an audio file")
        files = {'audio': ('test.txt', invalid_file, 'text/plain')}
        
        success, response = self.run_test(
            "Invalid File Type Validation", 
            "POST", 
            "transcribe", 
            400, 
            files=files
        )
        
        # Test large file (simulated)
        # Note: We can't easily test 25MB+ files in this context
        return success

    def test_transcribe_endpoint_with_audio(self):
        """Test the main transcription endpoint with actual audio"""
        audio_data = self.create_test_audio_file()
        if not audio_data:
            self.log_result("Audio Transcription", False, "Failed to create test audio file")
            return False, {}
            
        files = {'audio': ('test_audio.wav', io.BytesIO(audio_data), 'audio/wav')}
        
        return self.run_test(
            "Audio Transcription", 
            "POST", 
            "transcribe", 
            200, 
            files=files
        )

    def test_transcribe_endpoint_no_file(self):
        """Test transcription endpoint without file"""
        return self.run_test(
            "Transcription No File", 
            "POST", 
            "transcribe", 
            422  # Unprocessable Entity for missing file
        )

    def test_get_transcriptions(self):
        """Test retrieving transcription list"""
        return self.run_test("Get Transcriptions List", "GET", "transcriptions", 200)

    def test_get_transcription_by_id(self):
        """Test retrieving specific transcription (with non-existent ID)"""
        fake_id = "non-existent-id-12345"
        return self.run_test(
            "Get Transcription by ID (404)", 
            "GET", 
            f"transcriptions/{fake_id}", 
            404
        )

    def run_all_tests(self):
        """Run all backend tests"""
        print("🎯 Starting LexiScript Backend API Tests")
        print(f"Backend URL: {self.base_url}")
        print("=" * 60)
        print()

        # Core API tests
        self.test_health_endpoint()
        self.test_root_endpoint()
        
        # File validation tests
        self.test_file_validation()
        self.test_transcribe_endpoint_no_file()
        
        # Main functionality tests
        self.test_transcribe_endpoint_with_audio()
        
        # Database retrieval tests
        self.test_get_transcriptions()
        self.test_get_transcription_by_id()

        # Print summary
        print("=" * 60)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
        else:
            failed_tests = [r for r in self.test_results if not r['success']]
            print(f"❌ {len(failed_tests)} tests failed:")
            for test in failed_tests:
                print(f"   - {test['test']}: {test['details']}")
        
        print()
        return self.tests_passed / self.tests_run if self.tests_run > 0 else 0

def main():
    """Main test execution"""
    tester = LexiScriptAPITester()
    success_rate = tester.run_all_tests()
    
    # Save detailed results
    results_file = "/app/test_reports/backend_test_results.json"
    os.makedirs(os.path.dirname(results_file), exist_ok=True)
    
    with open(results_file, 'w') as f:
        json.dump({
            "summary": {
                "total_tests": tester.tests_run,
                "passed_tests": tester.tests_passed,
                "success_rate": success_rate,
                "timestamp": datetime.now().isoformat()
            },
            "test_results": tester.test_results
        }, f, indent=2)
    
    print(f"📄 Detailed results saved to: {results_file}")
    
    # Return exit code
    return 0 if success_rate >= 0.8 else 1

if __name__ == "__main__":
    sys.exit(main())