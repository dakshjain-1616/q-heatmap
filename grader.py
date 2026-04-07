"""
OpenRouter grading logic using qwen/qwen3-14b:free as ground-truth grader.
"""

import os
import json
import requests
from typing import Optional, Dict, Any

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL_ID = "qwen/qwen3-14b:free"

class OpenRouterGrader:
    """Grader that uses OpenRouter API to evaluate model outputs."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize grader with API key."""
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not found. Set env var or pass api_key.")
        self.base_url = OPENROUTER_BASE_URL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def get_ground_truth(self, prompt: str) -> str:
        """Get ground-truth response from qwen3-14b:free model."""
        payload = {
            "model": MODEL_ID,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.0,  # Deterministic for ground truth
            "max_tokens": 512
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=self.headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code != 200:
            raise RuntimeError(f"OpenRouter API error: {response.status_code} - {response.text}")
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def evaluate_output(self, output: str, expected: Any, validation_type: str) -> Dict[str, Any]:
        """
        Evaluate model output against expected criteria.
        Returns accuracy score and detailed metrics.
        """
        metrics = {
            "output": output,
            "expected": expected,
            "validation_type": validation_type,
            "passed": False,
            "accuracy": 0.0,
            "details": {}
        }
        
        if validation_type == "regex_match":
            import re
            try:
                pattern = re.compile(expected, re.IGNORECASE)
                match = pattern.search(output)
                metrics["passed"] = match is not None
                metrics["accuracy"] = 1.0 if match else 0.0
                metrics["details"]["matched"] = match.group() if match else None
            except re.error as e:
                metrics["details"]["error"] = str(e)
                metrics["accuracy"] = 0.0
                
        elif validation_type == "json_parse":
            try:
                parsed = json.loads(output)
                if isinstance(parsed, dict):
                    has_keys = all(k in parsed for k in expected)
                    metrics["passed"] = has_keys
                    metrics["accuracy"] = sum(k in parsed for k in expected) / len(expected)
                    metrics["details"]["parsed_keys"] = list(parsed.keys())
                else:
                    metrics["accuracy"] = 0.0
            except json.JSONDecodeError:
                metrics["accuracy"] = 0.0
                metrics["details"]["error"] = "Invalid JSON"
                
        elif validation_type == "keyword_match":
            output_lower = output.lower()
            if isinstance(expected, str):
                expected_list = [expected.lower()]
            else:
                expected_list = [e.lower() for e in expected]
            
            matched_keywords = [k for k in expected_list if k in output_lower]
            metrics["passed"] = len(matched_keywords) > 0
            metrics["accuracy"] = len(matched_keywords) / len(expected_list) if expected_list else 0.0
            metrics["details"]["matched_keywords"] = matched_keywords
            
        elif validation_type == "code_contains":
            output_lower = output.lower()
            expected_lower = expected.lower() if isinstance(expected, str) else str(expected).lower()
            metrics["passed"] = expected_lower in output_lower
            metrics["accuracy"] = 1.0 if metrics["passed"] else 0.0
            
        return metrics

    def close(self):
        """Cleanup resources."""
        pass