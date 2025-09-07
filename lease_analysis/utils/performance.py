import time
from functools import wraps
import logging
import streamlit as st
from .state_manager import AppState

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app_performance.log'),
        logging.StreamHandler()
    ]
)

def measure_time(func):
    """Decorator to measure function execution time"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        duration = time.perf_counter() - start
        
        # Store metrics in state
        state = AppState()
        metrics = state.get('performance_metrics', {})
        func_name = func.__name__
        
        if func_name not in metrics:
            metrics[func_name] = {
                'calls': 0,
                'total_time': 0,
                'avg_time': 0,
                'min_time': duration,
                'max_time': duration
            }
        
        metrics[func_name]['calls'] += 1
        metrics[func_name]['total_time'] += duration
        metrics[func_name]['avg_time'] = (
            metrics[func_name]['total_time'] / metrics[func_name]['calls']
        )
        metrics[func_name]['min_time'] = min(
            metrics[func_name]['min_time'], 
            duration
        )
        metrics[func_name]['max_time'] = max(
            metrics[func_name]['max_time'], 
            duration
        )
        
        state.set('performance_metrics', metrics)
        
        # Log if duration exceeds threshold (e.g., 1 second)
        if duration > 1.0:
            logging.warning(
                f"Slow operation detected: {func_name} took {duration:.2f} seconds"
            )
            
        return result
    return wrapper
