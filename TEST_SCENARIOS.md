# Flight Ancillary Recommender - Test Scenarios JSON

Here are the JSON payloads for the two presentation scenarios, ready for copy-pasting into the Swagger UI (`http://localhost:8000/docs`) or `curl`.

---

## Scenario 1: Family Summer Holiday

This scenario demonstrates recommendations for a family traveling to a beach destination in the summer.

```json
{
  "origin": "ARN",
  "destination": "BCN",
  "departure_date": "2025-07-15",
  "return_date": "2025-07-22",
  "trip_type": "round_trip",
  "traveller_count": 4,
  "traveller_ages": [35, 33, 8, 5],
  "booking_class": "economy"
}
```

---

## Scenario 2: Solo Business Trip

This scenario demonstrates recommendations tailored for a single business traveler on a short winter trip.

```json
{
  "origin": "ARN",
  "destination": "FRA",
  "departure_date": "2025-12-05",
  "return_date": "2025-12-06",
  "trip_type": "round_trip",
  "traveller_count": 1,
  "traveller_ages": [42],
  "booking_class": "economy",
  "purpose": "business"
}
```
