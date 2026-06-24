import requests
import time
import json
from datetime import datetime
from typing import Dict, Any, Optional

class APIClient:
    def __init__(self, url: str, name: str):
        self.url = url
        self.name = name
        self.headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    def send_login_request(self, email: str, password: str, login_service: str = "email") -> Dict[str, Any]:
        """Send login request and measure response time"""
        payload = {
            "query": """
            mutation Login($email: String!, $password: String, $loginService: String) {
                login(input: {
                    email: $email
                    password: $password
                    loginService: $loginService
                }) {
                    clientMutationId
                }
            }
            """,
            "variables": {
                "email": email,
                "password": password,
                "loginService": login_service
            }
        }
        
        start_time = time.time()
        
        try:
            response = requests.post(
                self.url,
                json=payload,
                headers=self.headers,
                timeout=30
            )
            
            elapsed_time = time.time() - start_time
            
            return {
                'success': response.status_code == 200,
                'status_code': response.status_code,
                'response_time': elapsed_time,
                'response': response.json() if response.text else None,
                'error': None
            }
            
        except requests.exceptions.Timeout:
            elapsed_time = time.time() - start_time
            return {
                'success': False,
                'status_code': None,
                'response_time': elapsed_time,
                'response': None,
                'error': 'Timeout'
            }
        except Exception as e:
            elapsed_time = time.time() - start_time
            return {
                'success': False,
                'status_code': None,
                'response_time': elapsed_time,
                'response': None,
                'error': str(e)
            }
    
    def send_batch_requests(self, email: str, password: str, num_requests: int = 10) -> list:
        """Send multiple login requests"""
        results = []
        
        for i in range(num_requests):
            result = self.send_login_request(email, password)
            result['request_num'] = i + 1
            results.append(result)
            
        return results