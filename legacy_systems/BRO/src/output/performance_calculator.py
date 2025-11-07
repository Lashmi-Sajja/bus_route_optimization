"""
Performance Calculator - Person 3
Calculate metrics from formatted solution
"""

from route_generator import generate_routes

def calculate_performance():
    """Calculate performance metrics from solver output."""
    solution = generate_routes()
    routes = solution["optimized_routes"]
    
    metrics = {
        "efficiency": _calculate_efficiency(routes),
        "utilization": _calculate_utilization(routes),
        "coverage": _calculate_coverage(solution)
    }
    
    return metrics

def _calculate_efficiency(routes):
    """Calculate route efficiency metrics."""
    times = [r["total_time"] for r in routes]
    return {
        "avg_time": sum(times) / len(times),
        "total_time": sum(times),
        "efficiency_score": 0.85  # Placeholder
    }

def _calculate_utilization(routes):
    """Calculate fleet utilization."""
    utilizations = [r["capacity_utilization"] for r in routes]
    return {
        "avg_utilization": sum(utilizations) / len(utilizations),
        "total_students": sum(r["students_served"] for r in routes)
    }

def _calculate_coverage(solution):
    """Calculate coverage metrics."""
    return {
        "buses_used": solution["summary"]["total_buses_used"],
        "unserved_stops": solution["summary"].get("unserved_stops", 0)
    }

def generate_report():
    """Generate performance report."""
    metrics = calculate_performance()
    
    report = f"""
=== PERFORMANCE REPORT ===
Efficiency: {metrics['efficiency']['avg_time']:.1f} min avg
Utilization: {metrics['utilization']['avg_utilization']:.1%}
Coverage: {metrics['coverage']['buses_used']} buses used
Students: {metrics['utilization']['total_students']} served
"""
    return report.strip()
