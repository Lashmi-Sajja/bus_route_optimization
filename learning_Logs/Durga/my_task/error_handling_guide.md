# Error Handling Guidelines

## Principles
1. **Fail Fast**: Validate inputs early and provide clear error messages
2. **Graceful Degradation**: Handle missing data with sensible defaults where possible
3. **Logging**: Log all errors with sufficient context for debugging

## Common Error Scenarios

### Data Validation Errors
```python
class DataValidationError(Exception):
    """Raised when input data doesn't meet requirements"""
    pass

def validate_data_structure(data):
    required_keys = ['vehicle_capacities', 'demands', 'locations', 'distance_matrix']
    for key in required_keys:
        if key not in data:
            raise DataValidationError(f"Missing required key: {key}")
```

### Constraint Module Errors
- Missing demand data → Use zero demand with warning
- Invalid capacity values → Raise validation error
- Callback registration failure → Log error and re-raise

### Solution Processing Errors
- No solution found → Return empty result with status
- Invalid solution object → Validate before processing
- Aggregation failures → Log warning and continue with partial data

## Error Response Format
```python
{
    "status": "error",
    "error_type": "DataValidationError",
    "message": "Missing required key: demands",
    "details": {...},
    "timestamp": "2025-09-13T15:40:04.291+05:30"
}
```

## Logging Configuration
- Use structured logging (JSON format)
- Include request IDs for traceability
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
