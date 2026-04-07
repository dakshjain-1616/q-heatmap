"""
Q4/Q6/Q8 degradation simulation via temperature/noise perturbation.
Simulates quantization effects on model outputs.
"""

import numpy as np
from typing import Dict, Any, List

QUANTIZATION_LEVELS = {
    "Q8": {"bits": 8, "temperature_base": 0.1, "noise_scale": 0.03},
    "Q6": {"bits": 6, "temperature_base": 0.5, "noise_scale": 0.15},
    "Q4": {"bits": 4, "temperature_base": 0.8, "noise_scale": 0.35}
}

class DegradationSimulator:
    """Simulates quantization degradation effects on model outputs."""
    
    def __init__(self, seed: int = None):
        """Initialize simulator with optional random seed."""
        if seed is not None:
            np.random.seed(seed)
        self.seed = seed
    
    def perturb_output(self, ground_truth: str, quant_level: str = "Q4") -> str:
        """
        Simulate quantization degradation by adding noise to the output.
        Lower quantization = more noise/temperature effects.
        """
        if quant_level not in QUANTIZATION_LEVELS:
            raise ValueError(f"Unknown quantization level: {quant_level}")
        
        config = QUANTIZATION_LEVELS[quant_level]
        noise_scale = config["noise_scale"]
        
        # Simulate degradation through character-level noise
        chars = list(ground_truth)
        perturbed_chars = []
        
        for char in chars:
            # Probability of corruption increases with lower quantization
            corruption_prob = noise_scale
            
            if np.random.random() < corruption_prob:
                # Replace with similar character or add noise
                if char.isalpha():
                    # Swap to nearby letter or add typo
                    perturbed_chars.append(char.swapcase() if np.random.random() < 0.5 else char)
                elif char.isdigit():
                    perturbed_chars.append(str((int(char) + np.random.randint(-1, 2)) % 10))
                else:
                    perturbed_chars.append(char)
            else:
                perturbed_chars.append(char)
        
        return ''.join(perturbed_chars)
    
    def simulate_accuracy_drop(self, base_accuracy: float, quant_level: str) -> float:
        """
        Simulate accuracy degradation based on quantization level.
        Returns degraded accuracy score.
        """
        if quant_level not in QUANTIZATION_LEVELS:
            raise ValueError(f"Unknown quantization level: {quant_level}")
        
        config = QUANTIZATION_LEVELS[quant_level]
        noise_scale = config["noise_scale"]
        
        # Accuracy drops more at lower quantization
        # Q4: significant drop, Q6: moderate, Q8: minimal
        degradation_factor = 1.0 - (noise_scale * 2.0)
        
        # Add some randomness to simulation
        random_factor = np.random.uniform(0.9, 1.0)
        
        degraded_accuracy = base_accuracy * degradation_factor * random_factor
        
        return max(0.0, min(1.0, degraded_accuracy))
    
    def get_quantization_config(self, quant_level: str) -> Dict[str, Any]:
        """Get configuration for a quantization level."""
        if quant_level not in QUANTIZATION_LEVELS:
            raise ValueError(f"Unknown quantization level: {quant_level}")
        return QUANTIZATION_LEVELS[quant_level].copy()
    
    def run_simulation(self, ground_truth: str, expected: Any, 
                       validation_type: str, quant_levels: List[str] = None) -> Dict[str, Dict[str, Any]]:
        """
        Run full degradation simulation across quantization levels.
        Returns accuracy metrics for each level.
        """
        if quant_levels is None:
            quant_levels = ["Q8", "Q6", "Q4"]
        
        results = {}
        
        for quant_level in quant_levels:
            perturbed_output = self.perturb_output(ground_truth, quant_level)
            
            # Simple evaluation: check if key content preserved
            if validation_type == "keyword_match":
                if isinstance(expected, str):
                    expected_list = [expected.lower()]
                else:
                    expected_list = [e.lower() for e in expected]
                
                output_lower = perturbed_output.lower()
                matched = sum(1 for k in expected_list if k in output_lower)
                accuracy = matched / len(expected_list) if expected_list else 0.0
            else:
                # For other types, use degradation formula
                base_accuracy = 1.0  # Assume ground truth is perfect
                accuracy = self.simulate_accuracy_drop(base_accuracy, quant_level)
            
            results[quant_level] = {
                "perturbed_output": perturbed_output,
                "accuracy": accuracy,
                "config": self.get_quantization_config(quant_level)
            }
        
        return results