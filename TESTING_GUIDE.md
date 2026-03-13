# Testing Guide - Flight Ancillary Recommender

## Quick Test (No API Key Required)

Test basic API structure:

```bash
python main.py
```

Visit http://localhost:8000 - Should see health check response

Visit http://localhost:8000/docs - Interactive API documentation

## Full Test (Requires Gemini API Key)

### 1. Set Up API Key

```bash
# Create .env file
cp .env.example .env

# Edit .env and add:
GEMINI_API_KEY=your_gemini_key_here
GEMINI_MODEL=gemini-2.5-flash
```

### 2. Start Server

```bash
python main.py
```

### 3. Test with curl

**Family Beach Trip**:
```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "origin": "ARN",
    "destination": "BCN",
    "departure_date": "2025-07-15",
    "return_date": "2025-07-22",
    "trip_type": "round_trip",
    "traveller_count": 4,
    "traveller_ages": [35, 33, 8, 5],
    "booking_class": "economy"
  }'
```

**Business Trip**:
```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "origin": "ARN",
    "destination": "FRA",
    "departure_date": "2025-12-05",
    "return_date": "2025-12-06",
    "traveller_count": 1,
    "traveller_ages": [42],
    "booking_class": "economy",
    "purpose": "business"
  }'
```

**Ski Trip**:
```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "origin": "CPH",
    "destination": "INN",
    "departure_date": "2026-01-10",
    "return_date": "2026-01-17",
    "traveller_count": 2,
    "traveller_ages": [28, 26]
  }'
```

### 4. Test via API Docs (Easiest!)

1. Go to http://localhost:8000/docs
2. Click "POST /recommend"
3. Click "Try it out"
4. Paste example JSON:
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
5. Click "Execute"
6. See recommendations!

## What to Expect

### Successful Response

```json
[
  {
    "ancillary_type": "checked_baggage",
    "title": "Extra Checked Baggage",
    "reason": "Beach destination with 7-day family stay...",
    "priority_score": 88.0,
    "priority_level": "high",
    "price_estimate": 45.00,
    "benefits": ["Pack beach toys", "Full wardrobe", "Room for souvenirs"]
  },
  {
    "ancillary_type": "travel_insurance",
    "title": "Family Travel Insurance",
    "reason": "Multi-day international trip with children...",
    "priority_score": 85.0,
    "priority_level": "high",
    "price_estimate": 65.00,
    "benefits": ["Trip cancellation", "Medical coverage", "Peace of mind"]
  }
]
```

### Error Cases

**No API Key**:
```json
{
  "detail": "Recommender service not initialized. Check API key configuration."
}
```

**Invalid Date**:
```json
{
  "detail": [
    {
      "loc": ["body", "return_date"],
      "msg": "Return date must be after departure date"
    }
  ]
}
```

**Traveller Count Mismatch**:
```json
{
  "detail": [
    {
      "loc": ["body", "traveller_ages"],
      "msg": "Number of ages (3) must match traveller_count (4)"
    }
  ]
}
```

## Troubleshooting

### "Module not found" Errors

```bash
# Make sure you're in project directory
cd /Users/jamhus/projects/flight-ancillary-recommender

# Reinstall dependencies
pip install -r requirements.txt
```

### "API Key not found"

```bash
# Check .env file exists
ls -la .env

# Verify content
cat .env | grep GEMINI_API_KEY
```

### Server Won't Start

```bash
# Check port 8000 is available
lsof -i :8000

# Use different port
API_PORT=8001 python main.py
```

## Performance Notes

- **First Request**: 3-10 seconds (Gemini API call)
- **Subsequent Requests**: 2-5 seconds
- **Fallback Mode**: <1 second (if API fails)

## Next: Frontend Testing (Day 2)

Once React frontend is built:

```bash
cd frontend
npm install
npm run dev
```

Then test full flow: Form → API → Results display

---

Happy Testing! 🚀