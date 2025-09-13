# API Specification for Bus Optimization Service

## Overview
This document defines the REST API endpoints for the bus optimization service.

## Base URL
`/api/v1/bus-optimization`

## Endpoints

### POST /optimize
Optimize bus routes based on input constraints.

**Request Body:**
```json
{
  "locations": [
    {"id": 1, "name": "School", "lat": 12.9716, "lng": 77.5946},
    {"id": 2, "name": "Stop A", "lat": 12.9700, "lng": 77.5900}
  ],
  "vehicles": [
    {"id": 1, "capacity": 50, "start_location": 1}
  ],
  "demands": [0, 25, 30],
  "constraints": {
    "max_route_time": 120,
    "max_walking_distance": 500
  }
}
```

**Response:**
```json
{
  "status": "success",
  "solution": {
    "routes": [
      {
        "vehicle_id": 1,
        "stops": [1, 2, 1],
        "total_students": 55,
        "total_time": 95,
        "total_distance": 15.2
      }
    ],
    "metrics": {
      "total_vehicles_used": 1,
      "total_time": 95,
      "total_distance": 15.2,
      "optimization_time": 2.3
    }
  }
}
```

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-09-13T15:40:04.291+05:30",
  "version": "1.0.0"
}
```

## Error Responses
All errors follow this format:
```json
{
  "status": "error",
  "error_code": "VALIDATION_ERROR",
  "message": "Invalid input data",
  "details": {...}
}
```

## Rate Limiting
- 100 requests per minute per IP
- 1000 requests per hour per API key
