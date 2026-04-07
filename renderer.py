"""
Rich terminal heatmap renderer + CSV export + recommendations table.
"""

import csv
import os
from typing import Dict, List, Any
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

console = Console()

def get_accuracy_color(accuracy: float) -> str:
    """Return color based on accuracy threshold."""
    if accuracy >= 0.89:
        return "green"
    elif accuracy >= 0.70:
        return "yellow"
    else:
        return "red"

def render_heatmap(results: Dict[str, Dict[str, float]]) -> None:
    """
    Render accuracy heatmap to terminal.
    results: {task_name: {quant_level: accuracy}}
    """
    console.print("\n", end="")
    
    # Create heatmap table
    table = Table(title="Quantization Fragility Heatmap", box=box.ROUNDED)
    
    # Add columns
    table.add_column("Task", style="cyan", no_wrap=True)
    table.add_column("Q8 (8-bit)", justify="center")
    table.add_column("Q6 (6-bit)", justify="center")
    table.add_column("Q4 (4-bit)", justify="center")
    table.add_column("Drop Δ", justify="center")
    
    # Sort tasks by Q4 accuracy (most fragile first)
    sorted_tasks = sorted(
        results.keys(),
        key=lambda t: results[t].get("Q4", 0.0)
    )
    
    for task in sorted_tasks:
        task_results = results[task]
        q8_acc = task_results.get("Q8", 0.0)
        q6_acc = task_results.get("Q6", 0.0)
        q4_acc = task_results.get("Q4", 0.0)
        drop = q8_acc - q4_acc
        
        # Color-coded cells
        q8_text = Text(f"{q8_acc:.2f}", style=get_accuracy_color(q8_acc))
        q6_text = Text(f"{q6_acc:.2f}", style=get_accuracy_color(q6_acc))
        q4_text = Text(f"{q4_acc:.2f}", style=get_accuracy_color(q4_acc))
        drop_text = Text(f"{drop:.2f}", style="magenta" if drop > 0.3 else "dim")
        
        table.add_row(task, q8_text, q6_text, q4_text, drop_text)
    
    console.print(table)

def render_recommendations(results: Dict[str, Dict[str, float]]) -> None:
    """Render top-3 safe-to-quantize vs keep-at-8bit recommendations."""
    console.print("\n", end="")
    
    # Calculate fragility score (Q8 - Q4 drop)
    fragility_scores = {}
    for task, task_results in results.items():
        q8_acc = task_results.get("Q8", 0.0)
        q4_acc = task_results.get("Q4", 0.0)
        fragility_scores[task] = q8_acc - q4_acc
    
    # Sort by fragility (lowest drop = safest to quantize)
    sorted_by_fragility = sorted(fragility_scores.items(), key=lambda x: x[1])

    # Split into safe (drop < 0.3) and fragile (drop >= 0.3) using a threshold.
    # If no task meets the threshold, fall back to the natural split at the midpoint.
    FRAGILE_THRESHOLD = 0.30
    safe_candidates = [(t, d) for t, d in sorted_by_fragility if d < FRAGILE_THRESHOLD]
    fragile_candidates = [(t, d) for t, d in sorted_by_fragility if d >= FRAGILE_THRESHOLD]

    if not safe_candidates or not fragile_candidates:
        # Fallback: split at midpoint so the two tables never overlap
        mid = max(1, len(sorted_by_fragility) // 2)
        safe_candidates = sorted_by_fragility[:mid]
        fragile_candidates = sorted_by_fragility[mid:][::-1]
    else:
        fragile_candidates = fragile_candidates[::-1]  # most fragile first

    safe_tasks = safe_candidates[:3]
    fragile_tasks = fragile_candidates[:3]
    
    # Safe to quantize panel
    safe_table = Table(title="✅ Safe to Quantize (Top 3)", box=box.SIMPLE)
    safe_table.add_column("Task", style="green")
    safe_table.add_column("Q8 Accuracy", justify="center")
    safe_table.add_column("Q4 Accuracy", justify="center")
    safe_table.add_column("Drop Δ", justify="center")
    
    for task, drop in safe_tasks:
        task_results = results[task]
        q8_acc = task_results.get("Q8", 0.0)
        q4_acc = task_results.get("Q4", 0.0)
        safe_table.add_row(
            task,
            f"{q8_acc:.2f}",
            f"{q4_acc:.2f}",
            f"{drop:.2f}"
        )
    
    # Keep at 8-bit panel
    fragile_table = Table(title="⚠️ Keep at 8-bit (Top 3 Most Fragile)", box=box.SIMPLE)
    fragile_table.add_column("Task", style="red")
    fragile_table.add_column("Q8 Accuracy", justify="center")
    fragile_table.add_column("Q4 Accuracy", justify="center")
    fragile_table.add_column("Drop Δ", justify="center")
    
    for task, drop in fragile_tasks:
        task_results = results[task]
        q8_acc = task_results.get("Q8", 0.0)
        q4_acc = task_results.get("Q4", 0.0)
        fragile_table.add_row(
            task,
            f"{q8_acc:.2f}",
            f"{q4_acc:.2f}",
            f"{drop:.2f}"
        )
    
    console.print(safe_table)
    console.print(fragile_table)

def render_security_warning(results: Dict[str, Dict[str, float]]) -> None:
    """Render security audit warning if accuracy drops below threshold."""
    security_results = results.get("security-audit", {})
    q6_acc = security_results.get("Q6", 0.0)
    
    if q6_acc < 0.70:
        warning_panel = Panel(
            Text("[!] CRITICAL: security tasks unsafe below Q6", style="bold red"),
            title="Security Warning",
            border_style="red"
        )
        console.print(warning_panel)

def export_csv(results: Dict[str, Dict[str, float]], filepath: str = "results.csv") -> None:
    """Export results to CSV file."""
    with open(filepath, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        
        # Header
        writer.writerow(["Task", "Q8_Accuracy", "Q6_Accuracy", "Q4_Accuracy", "Drop_Delta"])
        
        # Data
        for task, task_results in results.items():
            q8_acc = task_results.get("Q8", 0.0)
            q6_acc = task_results.get("Q6", 0.0)
            q4_acc = task_results.get("Q4", 0.0)
            drop = q8_acc - q4_acc
            
            writer.writerow([task, f"{q8_acc:.4f}", f"{q6_acc:.4f}", f"{q4_acc:.4f}", f"{drop:.4f}"])
    
    console.print(f"\n📊 Results exported to: {os.path.abspath(filepath)}")

def render_full_report(results: Dict[str, Dict[str, float]]) -> None:
    """Render complete report with heatmap, recommendations, and warnings."""
    render_heatmap(results)
    render_recommendations(results)
    render_security_warning(results)
    export_csv(results)