import statistics
from typing import List, Dict, Any

def calculate_stats(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate statistics from request results"""
    successful_requests = [r for r in results if r['success']]
    response_times = [r['response_time'] for r in successful_requests]
    
    if not response_times:
        return {
            'success_rate': 0,
            'total_requests': len(results),
            'successful_requests': 0,
            'failed_requests': len(results),
            'error': 'No successful requests'
        }
    
    return {
        'min_time': min(response_times) * 1000,  # Convert to ms
        'max_time': max(response_times) * 1000,
        'mean_time': statistics.mean(response_times) * 1000,
        'median_time': statistics.median(response_times) * 1000,
        'stdev_time': statistics.stdev(response_times) * 1000 if len(response_times) > 1 else 0,
        'success_rate': (len(successful_requests) / len(results)) * 100,
        'total_requests': len(results),
        'successful_requests': len(successful_requests),
        'failed_requests': len(results) - len(successful_requests)
    }

def calculate_percentile(response_times: List[float], percentile: float) -> float:
    """Calculate percentile of response times"""
    if not response_times:
        return 0
    sorted_times = sorted(response_times)
    index = (len(sorted_times) - 1) * percentile
    return sorted_times[int(index)] * 1000