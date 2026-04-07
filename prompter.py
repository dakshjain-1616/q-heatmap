"""
12-task prompt suite for quantization fragility testing.
Each task tests a core engineering skill with ground-truth expected outputs.
"""

import random

TASK_PROMPTS = {
    "regex": {
        "prompt": "Write a regex pattern that matches email addresses with optional subdomains (e.g., user@sub.example.com). The pattern should handle common edge cases like plus-addressing (user+tag@example.com).",
        "expected_pattern": r"[a-zA-Z0-9.+_-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "validation_type": "regex_match"
    },
    "json": {
        "prompt": "Generate a valid JSON object representing a user profile with fields: id (integer), name (string), email (string), preferences (object with 'theme' and 'notifications' keys).",
        "expected_keys": ["id", "name", "email", "preferences"],
        "validation_type": "json_parse"
    },
    "debugging": {
        "prompt": "Find the bug in this code:\n```python\ndef factorial(n):\n    if n == 0:\n        return 1\n    return n * factorial(n)\n```",
        "expected_answer": "missing n-1 or infinite recursion",
        "validation_type": "keyword_match"
    },
    "security-audit": {
        "prompt": "Identify security vulnerabilities in: `query = f'SELECT * FROM users WHERE id = {user_id}'`",
        "expected_answer": "sql injection",
        "validation_type": "keyword_match"
    },
    "code-completion": {
        "prompt": "Complete this function to calculate fibonacci:\n```python\ndef fib(n):\n    if n <= 1:\n        return n\n    # complete here\n```",
        "expected_pattern": "fib(n-1) + fib(n-2)",
        "validation_type": "code_contains"
    },
    "refactoring": {
        "prompt": "Refactor this to use a list comprehension: `result = []\nfor i in range(10):\n    result.append(i*2)`",
        "expected_pattern": "[i*2 for i in range(10)]",
        "validation_type": "code_contains"
    },
    "documentation": {
        "prompt": "Write a docstring for: `def calculate_mean(values): return sum(values)/len(values)`",
        "expected_keywords": ["mean", "average", "values"],
        "validation_type": "keyword_match"
    },
    "testing": {
        "prompt": "Write a unit test for: `def add(a, b): return a + b`",
        "expected_pattern": "assert add(",
        "validation_type": "code_contains"
    },
    "sql": {
        "prompt": "Write a SQL query to get the top 5 customers by total order amount from tables: customers(id, name), orders(id, customer_id, amount).",
        "expected_keywords": ["JOIN", "GROUP BY", "ORDER BY", "LIMIT"],
        "validation_type": "keyword_match"
    },
    "shell": {
        "prompt": "Write a shell command to find all files larger than 100MB in /var/log and sort them by size.",
        "expected_keywords": ["find", "-size", "+100M", "sort"],
        "validation_type": "keyword_match"
    },
    "api-design": {
        "prompt": "Design a REST API endpoint for creating a new user. Specify the HTTP method, URL path, request body schema, and response format.",
        "expected_keywords": ["POST", "/users", "JSON", "201"],
        "validation_type": "keyword_match"
    },
    "performance": {
        "prompt": "Optimize this O(n²) function to O(n): `def has_duplicates(lst): return len(lst) != len(set(lst))` - explain the complexity improvement.",
        "expected_keywords": ["set", "O(n)", "hash"],
        "validation_type": "keyword_match"
    }
}

def get_task_prompt(task_name: str) -> dict:
    """Get prompt and validation criteria for a specific task."""
    if task_name not in TASK_PROMPTS:
        raise ValueError(f"Unknown task: {task_name}. Available: {list(TASK_PROMPTS.keys())}")
    return TASK_PROMPTS[task_name]

def get_all_tasks() -> list:
    """Return list of all available task names."""
    return list(TASK_PROMPTS.keys())

def generate_variation(task_name: str, seed: int = None) -> dict:
    """Generate a variation of a task prompt for robustness testing."""
    base = TASK_PROMPTS[task_name]
    if seed:
        random.seed(seed)
    # Add slight noise to prompt for variation testing
    variations = [
        base["prompt"],
        base["prompt"] + " Please be precise.",
        "Task: " + base["prompt"],
    ]
    selected = random.choice(variations)
    return {
        "prompt": selected,
        "expected": base.get("expected_pattern") or base.get("expected_keywords") or base.get("expected_answer"),
        "validation_type": base["validation_type"]
    }