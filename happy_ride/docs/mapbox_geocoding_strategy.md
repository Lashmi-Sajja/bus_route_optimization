# MapBox Geocoding Strategy for Bus Stop Coordinates

## Project Context
- **College**: BVRIT HYDERABAD College Of Engineering For Women
- **Location**: Hyderabad, Telangana, India
- **Stops to geocode**: 165 (164 student pickup locations + 1 college campus)
- **Critical Rule**: ALL stops must include "City, State, Country" context

## Geographic Context
- **City**: Hyderabad, Telangana, India
- **Country Code**: IN
- **College Center**: 17.3850°N, 78.4867°E
- **Bounding Box**: 78.2°E to 78.6°E, 17.2°N to 17.6°N (Greater Hyderabad)

## Universal Enhancement Rule

**EVERY stop name gets enhanced with full geographic context:**

```python
def enhance_stop_name(stop_name):
    # Clean existing parenthetical info
    clean_name = stop_name.split('(')[0].strip()
    return f"{clean_name}, Hyderabad, Telangana, India"
```

**Examples:**
- `BHASHYAM SCHOOL` → `BHASHYAM SCHOOL, Hyderabad, Telangana, India`
- `AMEERPET` → `AMEERPET, Hyderabad, Telangana, India`
- `3 MONKEYS CIRCLE (PRAGATHI NAGAR)` → `3 MONKEYS CIRCLE, Hyderabad, Telangana, India`

## MapBox API Call Structure

```python
def geocode_stop(stop_name, mapbox_token):
    enhanced_name = enhance_stop_name(stop_name)
    
    params = {
        'access_token': mapbox_token,
        'proximity': '78.4867,17.3850',  # Near BVRIT College
        'bbox': '78.2,17.2,78.6,17.6',   # Greater Hyderabad bounds
        'country': 'IN',                  # India only
        'types': 'poi',                   # Try POI first
        'limit': 1                        # Best match only
    }
    
    url = f"https://api.mapbox.com/geocoding/v5/mapbox.places/{enhanced_name}.json"
    # Make API call with fallback strategies
```

## Fallback Strategy (Multi-tier)

### Tier 1: POI Search
- Use `types=poi` for landmarks and major locations
- Best for metro stations, temples, schools

### Tier 2: Address Search  
- Use `types=address` for street-level locations
- Fallback if POI search fails

### Tier 3: Open Search
- Remove `types` parameter
- Allow any result type within bounds

### Tier 4: Manual Verification
- For stops that fail all automated attempts
- Create manual coordinate mapping file

## Implementation Plan

### Phase 1: Setup
1. Create enhanced stop name mappings
2. Set up MapBox API integration
3. Implement fallback logic

### Phase 2: Batch Geocoding
1. Process all 165 stops with tier-1 strategy
2. Apply fallback tiers for failed stops
3. Log results and confidence scores

### Phase 3: Validation
1. Review all coordinates for reasonableness
2. Flag outliers for manual verification
3. Create final coordinate database

### Phase 4: Integration
1. Update `time_matrix_generator.py` to use real coordinates
2. Replace synthetic time matrix with OSRM-based real travel times
3. Test end-to-end optimization with real data

## Quality Assurance

### Validation Checks
1. **Coordinate bounds**: Ensure lat/lon within Greater Hyderabad
2. **Distance validation**: No stop should be >50km from college
3. **Duplicate detection**: Flag stops with identical coordinates
4. **Confidence scoring**: MapBox returns relevance scores

### Success Metrics
- **Target**: >95% successful geocoding
- **Acceptable**: Coordinates within 1km of actual location
- **Manual review**: Required for <90% confidence results

## Risk Mitigation
- **API limits**: MapBox allows 100,000 free requests/month
- **Rate limiting**: Implement delays between requests
- **Backup strategy**: Manual coordinate collection for critical failures
- **Cost control**: Monitor API usage, implement caching
