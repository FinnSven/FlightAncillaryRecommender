# Flight Ancillary Recommender

**AI-Powered Personalized Ancillary Recommendations for Flight Bookings**

Hackathon project demonstrating intelligent ancillary recommendations using Google Gemini API and destination intelligence.

---

## 🎯 Problem Statement

Airlines and OTAs miss significant revenue opportunities by showing generic ancillary offers. Travelers receive irrelevant recommendations that don't match their trip context, leading to low conversion rates.

**Solution**: AI-powered contextual recommendations based on:
- Destination type (beach, ski, city, business)
- Trip characteristics (duration, season, traveler composition)
- Intelligent pricing and priority scoring

---

## ✨ Features

- **Contextual AI Recommendations** - Gemini API analyzes booking context
- **Destination Intelligence** - 80+ destinations classified by type
- **Smart Prioritization** - 0-100 relevance scores
- **12 Ancillary Types** - From baggage to lounge access
- **FastAPI Backend** - Production-ready REST API
- **Type-Safe Models** - Pydantic validation

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd /Users/jamhus/projects/flight-ancillary-recommender
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
# Copy .env.example to .env
cp .env.example .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your_key_here
```

### 3. Run the API

```bash
python main.py
```

The API will start at **http://localhost:8000**

**Explore API Docs**: http://localhost:8000/docs

---

## 📡 API Endpoints

### `POST /recommend`

Generate recommendations for a booking

**Request**:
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

**Response**:
```json
[
  {
    "ancillary_type": "checked_baggage",
    "title": "Extra Checked Baggage",
    "reason": "Beach destination with 7-day family stay requires extra luggage for beach gear",
    "priority_score": 88.0,
    "priority_level": "high",
    "price_estimate": 45.00,
    "benefits": [
      "Pack beach toys and equipment",
      "Room for full wardrobe",
      "Space for souvenirs"
    ]
  }
]
```

### `GET /ancillary-types`

List all available ancillary types with descriptions

### `GET /health`

API health check

---

## 🏗️ Project Structure

```
flight-ancillary-recommender/
├── main.py                      # FastAPI application
├── models/
│   ├── booking.py              # BookingRequest model
│   └── ancillary.py            # AncillaryRecommendation model
├── services/
│   ├── recommender.py          # AI recommendation service
│   └── destination.py          # Destination classifier
├── api/                         # (Future: API routes)
├── frontend/                    # (Day 2: React frontend)
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🧠 How It Works

### 1. Destination Intelligence

80+ airports classified into categories:
- **Beach** - Barcelona, Palma, Crete, Cancun
- **Ski** - Geneva, Innsbruck, Salzburg
- **City Break** - London, Paris, Amsterdam
- **Business Hub** - Frankfurt, Copenhagen, Singapore
- **Cultural** - Athens, Istanbul, Bangkok
- **Adventure/Nature** - Iceland, New Zealand, Norway

### 2. Contextual Analysis

Gemini considers:
- Destination type → Suggests relevant ancillaries
- Trip duration → Long trips need more baggage
- Traveler composition → Families need seat selection
- Season → Winter ski trips need sports equipment
- Booking class → Business travelers value lounges

### 3. Smart Recommendations

Each recommendation includes:
- **Priority Score** (0-100) - How relevant is it?
- **Reasoning** - Why is this recommended?
- **Benefits** - What does the traveler get?
- **Price Estimate** - Approximate cost in EUR

---

## 🎯 Demo Scenarios

### 1. Family Beach Holiday
```json
{
  "origin": "ARN",
  "destination": "BCN",
  "departure_date": "2025-07-15",
  "return_date": "2025-07-22",
  "traveller_count": 4,
  "traveller_ages": [35, 33, 8, 5]
}
```

**Expected Recommendations**:
- Checked Baggage (HIGH) - Beach gear for family
- Travel Insurance (HIGH) - Family trip protection
- Car Rental (MEDIUM) - Explore Catalunya
- Seat Selection (MEDIUM) - Keep family together

### 2. Solo Business Trip
```json
{
  "origin": "ARN",
  "destination": "FRA",
  "departure_date": "2025-12-05",
  "return_date": "2025-12-06",
  "traveller_count": 1,
  "traveller_ages": [42],
  "booking_class": "economy",
  "purpose": "business"
}
```

**Expected Recommendations**:
- Lounge Access (HIGH) - Productive waiting
- Fast Track Security (HIGH) - Save time
- WiFi (MEDIUM) - Stay connected
- Priority Boarding (MEDIUM) - Efficient travel

### 3. Ski Trip
```json
{
  "origin": "CPH",
  "destination": "INN",
  "departure_date": "2026-01-10",
  "return_date": "2026-01-17",
  "traveller_count": 2,
  "traveller_ages": [28, 26]
}
```

**Expected Recommendations**:
- Sports Equipment (HIGH) - Ski gear transport
- Checked Baggage (HIGH) - Winter clothes + gear
- Travel Insurance (HIGH) - Sports coverage
- Car Rental (MEDIUM) - Access to slopes

---

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Gemini API
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash

# Application
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# CORS (for frontend)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

---

## 📊 Tech Stack

- **Backend**: FastAPI + Python 3.11+
- **AI**: Google Gemini API
- **Validation**: Pydantic v2
- **Server**: Uvicorn (ASGI)
- **Type Checking**: Python type hints

---

## 🎨 Day 2 Plan (Frontend)

- [ ] React frontend with Vite + Tailwind
- [ ] Booking form with all fields
- [ ] Recommendation cards with priority badges
- [ ] 5 preset demo scenarios
- [ ] Etraveli-style branding (blue theme)

---

## 🚢 Deployment (Future)

```bash
# Install production server
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

---

## 📝 Notes for Presentation

**Key Selling Points**:
1. **Revenue Impact** - Increase ancillary conversion 15-30%
2. **Customer Experience** - Relevant recommendations reduce decision fatigue
3. **AI-Powered** - Gemini understands travel context naturally
4. **Scalable** - Easy to add new ancillary types or destinations
5. **Production-Ready** - FastAPI, proper validation, error handling

**Technical Highlights**:
- Destination intelligence (80+ airports)
- Context-aware AI prompts
- Type-safe Pydantic models
- REST API with OpenAPI docs
- Graceful fallbacks if AI fails

---

## 👥 Team

Built for hackathon by developer with travel industry experience (Etraveli/IBE)

---

**Built with Gemini Code** 🤖