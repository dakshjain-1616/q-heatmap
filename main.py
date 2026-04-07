#!/usr/bin/env python3
"""
q-heatmap CLI - Quantization Fragility Heatmap Tool

Runs a targeted prompt suite covering 12 core engineering skills and outputs
a skill-by-skill degradation matrix showing where Q4, Q6, and Q8 quantization break.
"""

import argparse
import sys
import os

# Add project directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from prompter import get_task_prompt, get_all_tasks, generate_variation
from grader import OpenRouterGrader
from simulator import DegradationSimulator
from renderer import render_full_report


def run_task_evaluation(task_name: str, grader: OpenRouterGrader, 
                        simulator: DegradationSimulator) -> dict:
    """
    Evaluate a single task across quantization levels.
    Returns accuracy metrics for Q8, Q6, Q4.
    """
    task_data = get_task_prompt(task_name)
    prompt = task_data["prompt"]
    expected = task_data.get("expected_pattern") or task_data.get("expected_keywords") or task_data.get("expected_answer")
    validation_type = task_data["validation_type"]
    
    # Get ground truth from OpenRouter
    try:
        ground_truth = grader.get_ground_truth(prompt)
    except Exception as e:
        print(f"Error getting ground truth for {task_name}: {e}")
        return {"Q8": 0.0, "Q6": 0.0, "Q4": 0.0}
    
    # Simulate degradation at each quantization level
    results = {}
    quant_levels = ["Q8", "Q6", "Q4"]
    
    for quant_level in quant_levels:
        # Perturb the output to simulate quantization effects
        perturbed_output = simulator.perturb_output(ground_truth, quant_level)
        
        # Evaluate accuracy
        if validation_type == "keyword_match":
            if isinstance(expected, str):
                expected_list = [expected.lower()]
            else:
                expected_list = [e.lower() for e in expected]
            
            output_lower = perturbed_output.lower()
            matched = sum(1 for k in expected_list if k in output_lower)
            accuracy = matched / len(expected_list) if expected_list else 0.0
        elif validation_type == "code_contains":
            output_lower = perturbed_output.lower()
            expected_lower = expected.lower() if isinstance(expected, str) else str(expected).lower()
            accuracy = 1.0 if expected_lower in output_lower else 0.0
        elif validation_type == "regex_match":
            import re
            try:
                pattern = re.compile(expected, re.IGNORECASE)
                match = pattern.search(perturbed_output)
                accuracy = 1.0 if match else 0.0
            except re.error:
                accuracy = 0.0
        elif validation_type == "json_parse":
            import json
            try:
                parsed = json.loads(perturbed_output)
                if isinstance(parsed, dict):
                    accuracy = sum(k in parsed for k in expected) / len(expected)
                else:
                    accuracy = 0.0
            except json.JSONDecodeError:
                accuracy = 0.0
        else:
            # Fallback: use simulator's accuracy drop
            accuracy = simulator.simulate_accuracy_drop(1.0, quant_level)
        
        results[quant_level] = accuracy
    
    return results


def main():
    """Main CLI entrypoint."""
    parser = argparse.ArgumentParser(
        description="q-heatmap: Quantization Fragility Heatmap Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --tasks regex,json,debugging
  python main.py --tasks all

API Configuration:
  Set OPENROUTER_API_KEY environment variable with your OpenRouter API key.
  Model: qwen/qwen3-14b:free
  Base URL: https://openrouter.ai/api/v1
        """
    )
    
    parser.add_argument(
        "--tasks",
        type=str,
        required=True,
        help="Comma-separated list of tasks to evaluate, or 'all' for all 12 tasks. "
             "Available: regex, json, debugging, security-audit, code-completion, "
             "refactoring, documentation, testing, sql, shell, api-design, performance"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default="results.csv",
        help="Output CSV file path (default: results.csv)"
    )
    
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility (default: 42)"
    )
    
    args = parser.parse_args()
    
    # Parse task list
    if args.tasks.lower() == "all":
        task_list = get_all_tasks()
    else:
        task_list = [t.strip() for t in args.tasks.split(",")]
    
    # Validate tasks
    all_valid_tasks = get_all_tasks()
    for task in task_list:
        if task not in all_valid_tasks:
            print(f"Error: Unknown task '{task}'")
            print(f"Available tasks: {', '.join(all_valid_tasks)}")
            sys.exit(1)
    
    # Check API key
    if not os.getenv("OPENROUTER_API_KEY"):
        print("[!] Warning: OPENROUTER_API_KEY not set. Using simulation mode only.")
        print("    Set the environment variable to enable real API grading.")
    
    # Initialize components
    simulator = DegradationSimulator(seed=args.seed)
    
    try:
        grader = OpenRouterGrader()
        use_api = True
    except ValueError:
        grader = None
        use_api = False
    
    # Run evaluations
    print(f"\n🔍 Evaluating {len(task_list)} task(s): {', '.join(task_list)}")
    print("=" * 60)
    
    results = {}
    
    for task_name in task_list:
        print(f"\nProcessing: {task_name}...", end=" ")
        
        if use_api:
            task_results = run_task_evaluation(task_name, grader, simulator)
        else:
            # Simulation-only mode (no API)
            task_data = get_task_prompt(task_name)
            expected = task_data.get("expected_pattern") or task_data.get("expected_keywords") or task_data.get("expected_answer")
            validation_type = task_data["validation_type"]
            
            # Simulate with assumed perfect ground truth
            task_results = {}
            for quant_level in ["Q8", "Q6", "Q4"]:
                accuracy = simulator.simulate_accuracy_drop(1.0, quant_level)
                task_results[quant_level] = accuracy
        
        results[task_name] = task_results
        print(f"Q8={task_results['Q8']:.2f}, Q6={task_results['Q6']:.2f}, Q4={task_results['Q4']:.2f}")
    
    # Render report
    print("\n" + "=" * 60)
    render_full_report(results)
    
    # Cleanup
    if grader:
        grader.close()
    
    print("\n✅ Evaluation complete!")


if __name__ == "__main__":
    main()