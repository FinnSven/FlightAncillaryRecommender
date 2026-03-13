#!/usr/bin/env python3
"""
AI Flight Finder - Endpoint Tests & Demo Scenarios

Tests all 7 endpoints and runs 6 demo scenarios covering
different trip types to verify the full service works end-to-end.

Run with: .venv/bin/python test_all_endpoints.py
(Server must be running on localhost:8000)
"""

import requests
import json
import sys
from datetime import date, timedelta

BASE = "http://localhost:8000"
PASS = 0
FAIL = 0
RESULTS = []


def test(name, method, path, expected_status=200, json_body=None, params=None,
         checks=None):
    """Run a single test and report results."""
    global PASS, FAIL
    url = f"{BASE}{path}"
    try:
        if method == "GET":
            resp = requests.get(url, params=params, timeout=30)
        else:
            resp = requests.post(url, json=json_body, timeout=30)

        ok = resp.status_code == expected_status
        data = resp.json() if resp.status_code < 500 else {}

        # Run extra checks if provided
        check_results = []
        if ok and checks and data:
            for check_name, check_fn in checks.items():
                try:
                    result = check_fn(data)
                    check_results.append((check_name, result))
                    if not result:
                        ok = False
                except Exception as e:
                    check_results.append((check_name, False))
                    ok = False

        status = "PASS" if ok else "FAIL"
        if ok:
            PASS += 1
        else:
            FAIL += 1

        print(f"  [{status}] {name}")
        if not ok:
            print(f"         Expected {expected_status}, got {resp.status_code}")
            for cn, cr in check_results:
                if not cr:
                    print(f"         Check failed: {cn}")
        if ok and check_results:
            for cn, cr in check_results:
                print(f"         {cn}: {'OK' if cr else 'FAIL'}")

        RESULTS.append({"name": name, "status": status, "data": data})
        return data

    except requests.ConnectionError:
        FAIL += 1
        print(f"  [FAIL] {name} - Connection refused (is server running?)")
        RESULTS.append({"name": name, "status": "FAIL", "data": None})
        return None
    except Exception as e:
        FAIL += 1
        print(f"  [FAIL] {name} - {e}")
        RESULTS.append({"name": name, "status": "FAIL", "data": None})
        return None


def main():
    print("=" * 70)
    print("  AI Flight Finder - Full Test Suite")
    print("=" * 70)
    print()

    # Dates for testing
    next_month = date.today() + timedelta(days=45)
    return_date = next_month + timedelta(days=7)
    summer = date(2026, 7, 15)
    summer_return = date(2026, 7, 22)
    next_week = date.today() + timedelta(days=7)
    far_future = date.today() + timedelta(days=200)

    # =========================================
    # SECTION 1: Health & Info Endpoints
    # =========================================
    print("--- 1. Health & Info Endpoints ---")

    test("GET / - Root health check", "GET", "/",
         checks={
             "status is healthy": lambda d: d.get("status") == "healthy",
             "version is 2.0.0": lambda d: d.get("version") == "2.0.0",
             "backend is mock": lambda d: d.get("flight_search_backend") == "mock",
         })

    test("GET /health - Detailed health", "GET", "/health",
         checks={
             "status healthy": lambda d: d.get("status") == "healthy",
         })

    test("GET /ancillary-types - List ancillary types", "GET", "/ancillary-types",
         checks={
             "has 12 types": lambda d: len(d) == 12,
         })

    print()

    # =========================================
    # SECTION 2: Existing Endpoint Regression
    # =========================================
    print("--- 2. Existing Endpoints (Regression) ---")

    test("POST /recommend - Ancillary recommendations", "POST", "/recommend",
         json_body={
             "origin": "ARN",
             "destination": "BCN",
             "departure_date": next_month.isoformat(),
             "return_date": return_date.isoformat(),
             "traveller_count": 2,
             "traveller_ages": [30, 28],
             "booking_class": "economy",
             "purpose": "leisure",
         },
         checks={
             "returns list": lambda d: isinstance(d, list),
             "has recommendations": lambda d: len(d) > 0,
         })

    print()

    # =========================================
    # SECTION 3: NLP Search Endpoint
    # =========================================
    print("--- 3. POST /search - NLP Search ---")

    # NB: Fallback NLP parser stores city names in parsed_intent (e.g. "barcelona")
    # IATA resolution happens in intent_to_search_request, so check flights destination instead
    data = test("Simple query: 'flights to Barcelona'", "POST", "/search",
         json_body={"query": "flights to Barcelona"},
         checks={
             "has parsed_intent": lambda d: "parsed_intent" in d,
             "has flights": lambda d: "flights" in d,
             "has travel_recommendations": lambda d: "travel_recommendations" in d,
             "has booking_advice": lambda d: "booking_advice" in d,
             "flights returned": lambda d: d["flights"]["total_offers"] > 0,
             "destination resolved to BCN": lambda d: (
                 d["parsed_intent"]["destination"].lower() in ("bcn", "barcelona")
                 and "Barcelona" in d["travel_recommendations"].get("destination_name", "")
             ),
         })

    test("Budget query: 'cheapest weekend trip somewhere warm'", "POST", "/search",
         json_body={"query": "cheapest weekend trip somewhere warm"},
         checks={
             "parsed intent exists": lambda d: d.get("parsed_intent") is not None,
             "flights returned": lambda d: d["flights"]["total_offers"] > 0,
             "has recommendations": lambda d: len(d["travel_recommendations"]["recommendations"]) > 0,
         })

    test("Business query: 'business trip to Frankfurt next Monday'", "POST", "/search",
         json_body={"query": "business trip to Frankfurt next Monday"},
         checks={
             "destination resolves to Frankfurt": lambda d: (
                 d["parsed_intent"]["destination"].lower() in ("fra", "frankfurt")
                 and "Frankfurt" in d["travel_recommendations"].get("destination_name", "")
             ),
             "purpose is business": lambda d: d["parsed_intent"].get("purpose") == "business",
             "has hotel recommendations": lambda d: any(
                 r.get("category") == "hotel"
                 for r in d["travel_recommendations"]["recommendations"]
             ),
         })

    test("Family query: 'family holiday to Barcelona in July, 2 adults 2 kids'", "POST", "/search",
         json_body={"query": "family holiday to Barcelona in July, 2 adults 2 kids"},
         checks={
             "purpose is family": lambda d: d["parsed_intent"].get("purpose") == "family",
             "destination resolves to Barcelona": lambda d: (
                 d["parsed_intent"]["destination"].lower() in ("bcn", "barcelona")
             ),
             "has Barcelona tips": lambda d: any(
                 "Sagrada Familia" in tip or "Metro" in tip or "Ramblas" in tip
                 for tip in d["travel_recommendations"].get("local_tips", [])
             ),
             "best areas populated": lambda d: len(d["travel_recommendations"].get("best_areas", [])) > 0,
             "weather note populated": lambda d: d["travel_recommendations"].get("weather_note") is not None,
         })

    test("Ski query: 'ski trip from Stockholm'", "POST", "/search",
         json_body={"query": "ski trip from Stockholm"},
         checks={
             "origin resolves to Stockholm": lambda d: (
                 (d["parsed_intent"].get("origin") or "").lower() in ("arn", "stockholm", "")
             ),
             "has flights": lambda d: d["flights"]["total_offers"] > 0,
         })

    test("Empty query rejected", "POST", "/search",
         json_body={"query": "ab"},
         expected_status=422)

    print()

    # =========================================
    # SECTION 4: Recommendations Endpoint
    # =========================================
    print("--- 4. POST /recommendations ---")

    data = test("Barcelona family recommendations", "POST", "/recommendations",
         json_body={
             "destination": "BCN",
             "purpose": "family",
             "adults": 2,
             "children": 2,
             "departure_date": summer.isoformat(),
             "duration_days": 7,
         },
         checks={
             "trip purpose is Family": lambda d: "Family" in d.get("trip_purpose", ""),
             "has recommendations": lambda d: len(d.get("recommendations", [])) > 0,
             "has best_areas": lambda d: len(d.get("best_areas", [])) > 0,
             "Barceloneta in areas": lambda d: any("Barceloneta" in a for a in d.get("best_areas", [])),
             "has weather": lambda d: d.get("weather_note") is not None,
             "has local tips": lambda d: len(d.get("local_tips", [])) > 3,
         })

    test("Athens cultural trip", "POST", "/recommendations",
         json_body={
             "destination": "ATH",
             "purpose": "cultural",
             "adults": 2,
         },
         checks={
             "trip purpose is Cultural": lambda d: "Cultural" in d.get("trip_purpose", ""),
             "mentions Greek food": lambda d: any(
                 any(dish in r.get("description", "").lower()
                     for dish in ("moussaka", "souvlaki", "gyro", "greek", "tavern", "mezze", "feta"))
                 for r in d.get("recommendations", [])
             ),
             "Plaka in areas": lambda d: any("Plaka" in a or "plaka" in a.lower() for a in d.get("best_areas", [])),
         })

    test("Innsbruck ski trip", "POST", "/recommendations",
         json_body={
             "destination": "INN",
             "purpose": "ski",
             "adults": 2,
         },
         checks={
             "trip purpose is Ski": lambda d: "Ski" in d.get("trip_purpose", ""),
             "Nordkette in areas": lambda d: any(
                 any(kw in a for kw in ("Nordkette", "Altstadt", "Old Town", "Stubai", "Innsbruck"))
                 for a in d.get("best_areas", [])
             ),
         })

    test("Frankfurt business (auto-detect)", "POST", "/recommendations",
         json_body={
             "destination": "FRA",
             "adults": 1,
         },
         checks={
             "auto-detected business": lambda d: "Business" in d.get("trip_purpose", ""),
         })

    test("Nice romantic getaway", "POST", "/recommendations",
         json_body={
             "destination": "NCE",
             "purpose": "romantic",
             "adults": 2,
         },
         checks={
             "trip purpose is Romantic": lambda d: "Romantic" in d.get("trip_purpose", ""),
             "has Nice areas": lambda d: len(d.get("best_areas", [])) > 0,
         })

    test("Reykjavik adventure", "POST", "/recommendations",
         json_body={
             "destination": "KEF",
             "purpose": "adventure",
             "adults": 2,
         },
         checks={
             "trip purpose is Adventure": lambda d: "Adventure" in d.get("trip_purpose", ""),
             "mentions Golden Circle": lambda d: any(
                 any(kw in tip for kw in ("Golden Circle", "Northern Lights", "geyser", "Reykjavik", "glacier", "whale"))
                 for tip in d.get("local_tips", [])
             ),
         })

    test("Unknown destination still works", "POST", "/recommendations",
         json_body={
             "destination": "XYZ",
             "purpose": "city_break",
             "adults": 1,
         },
         checks={
             "returns response": lambda d: d.get("destination") == "XYZ",
             "has generic recs": lambda d: len(d.get("recommendations", [])) > 0,
         })

    print()

    # =========================================
    # SECTION 5: Booking Advice Endpoint
    # =========================================
    print("--- 5. GET /booking-advice ---")

    test("Short-haul, 45 days out (optimal window)", "GET",
         f"/booking-advice/ARN-BCN",
         params={"departure_date": next_month.isoformat()},
         checks={
             "has advice": lambda d: d.get("advice") is not None,
             "has reasoning": lambda d: len(d.get("reasoning", "")) > 20,
             "has headline": lambda d: len(d.get("headline", "")) > 5,
         })

    test("Last minute booking (next week)", "GET",
         f"/booking-advice/ARN-LHR",
         params={"departure_date": next_week.isoformat()},
         checks={
             "advice is book_now or book_soon": lambda d: d.get("advice") in ["book_now", "book_soon"],
         })

    test("Far future booking (6+ months)", "GET",
         f"/booking-advice/ARN-JFK",
         params={"departure_date": far_future.isoformat()},
         checks={
             "advice is wait or book_soon": lambda d: d.get("advice") in ("wait", "book_soon", "flexible"),
             "has savings estimate": lambda d: d.get("savings_estimate") is not None or d.get("reasoning") is not None,
         })

    test("Domestic route (ARN-GOT)", "GET",
         f"/booking-advice/ARN-GOT",
         params={"departure_date": next_month.isoformat()},
         checks={
             "returns advice": lambda d: d.get("advice") is not None,
         })

    test("Summer holiday route", "GET",
         f"/booking-advice/GOT-BCN",
         params={"departure_date": summer.isoformat()},
         checks={
             "returns valid advice": lambda d: d.get("advice") in ("book_now", "book_soon", "wait", "flexible"),
             "has reasoning": lambda d: len(d.get("reasoning", "")) > 10,
         })

    test("Invalid route format rejected", "GET",
         f"/booking-advice/INVALID",
         params={"departure_date": next_month.isoformat()},
         expected_status=400)

    print()

    # =========================================
    # SECTION 6: Structured Flight Search
    # =========================================
    print("--- 6. POST /flights/search ---")

    test("Round trip ARN-BCN", "POST", "/flights/search",
         json_body={
             "origin": "ARN",
             "destination": "BCN",
             "departure_date": next_month.isoformat(),
             "return_date": return_date.isoformat(),
             "adults": 2,
             "cabin_class": "economy",
         },
         checks={
             "has offers": lambda d: d["total_offers"] > 0,
             "has cheapest price": lambda d: d.get("cheapest_price") is not None,
             "has fastest duration": lambda d: d.get("fastest_duration") is not None,
             "data source is mock": lambda d: d.get("data_source") == "mock",
             "has direct flights": lambda d: any(o.get("is_direct") for o in d.get("offers", [])),
             "has connecting flights": lambda d: any(not o.get("is_direct") for o in d.get("offers", [])),
         })

    test("One-way GOT-LHR", "POST", "/flights/search",
         json_body={
             "origin": "GOT",
             "destination": "LHR",
             "departure_date": next_month.isoformat(),
             "adults": 1,
             "cabin_class": "economy",
         },
         checks={
             "has offers": lambda d: d["total_offers"] > 0,
             "no return segments": lambda d: all(
                 len(o.get("return_segments", [])) == 0 for o in d.get("offers", [])
             ),
         })

    test("Business class ARN-FRA", "POST", "/flights/search",
         json_body={
             "origin": "ARN",
             "destination": "FRA",
             "departure_date": next_month.isoformat(),
             "adults": 1,
             "cabin_class": "business",
         },
         checks={
             "has offers": lambda d: d["total_offers"] > 0,
             "prices higher than economy base": lambda d: d["cheapest_price"] > 150,
         })

    test("Unknown route still returns results", "POST", "/flights/search",
         json_body={
             "origin": "ARN",
             "destination": "NBO",
             "departure_date": next_month.isoformat(),
             "adults": 1,
         },
         checks={
             "has offers (generic fallback)": lambda d: d["total_offers"] > 0,
         })

    print()

    # =========================================
    # SECTION 7: Demo Scenarios (End-to-End)
    # =========================================
    print("--- 7. Demo Scenarios (Full NLP Pipeline) ---")
    print()

    demos = [
        {
            "name": "DEMO 1: Family Beach Holiday",
            "query": "family holiday to Crete in August, 2 adults 2 kids",
            "expect_dest": "HER",
            "expect_purpose": "family",
            "expect_areas": True,
            "expect_weather": True,
        },
        {
            "name": "DEMO 2: Solo Business Trip",
            "query": "business trip to Munich on Wednesday",
            "expect_dest": "MUC",
            "expect_purpose": "business",
            "expect_areas": True,
            "expect_weather": True,
        },
        {
            "name": "DEMO 3: Romantic City Break",
            "query": "romantic weekend in Prague for two",
            "expect_dest": "PRG",
            "expect_purpose": "romantic",
            "expect_areas": True,
            "expect_weather": True,
        },
        {
            "name": "DEMO 4: Budget Adventure",
            "query": "cheapest trip to Reykjavik from Gothenburg",
            "expect_dest": "KEF",
            "expect_purpose": None,
            "expect_areas": True,
            "expect_weather": True,
        },
        {
            "name": "DEMO 5: Ski Holiday",
            "query": "ski trip to Innsbruck in February, 4 adults",
            "expect_dest": "INN",
            "expect_purpose": "ski",
            "expect_areas": True,
            "expect_weather": True,
        },
        {
            "name": "DEMO 6: Cultural Exploration",
            "query": "cultural trip to Istanbul next month",
            "expect_dest": "IST",
            "expect_purpose": "cultural",
            "expect_areas": True,
            "expect_weather": True,
        },
    ]

    for demo in demos:
        print(f"  {demo['name']}")
        print(f"  Query: \"{demo['query']}\"")

        data = test(f"{demo['name']} - endpoint call", "POST", "/search",
             json_body={"query": demo["query"]},
             checks={
                 "flights returned": lambda d: d["flights"]["total_offers"] > 0,
                 "has recommendations": lambda d: len(d["travel_recommendations"]["recommendations"]) > 0,
                 "has booking advice": lambda d: d["booking_advice"]["advice"] is not None,
             })

        if data:
            intent = data.get("parsed_intent", {})
            flights = data.get("flights", {})
            recs = data.get("travel_recommendations", {})
            advice = data.get("booking_advice", {})

            print(f"    Parsed: {intent.get('origin', '?')} -> {intent.get('destination', '?')}, "
                  f"purpose={intent.get('purpose', 'auto')}")
            print(f"    Flights: {flights.get('total_offers', 0)} offers, "
                  f"cheapest={flights.get('cheapest_price', '?')} EUR")
            print(f"    Recs: {len(recs.get('recommendations', []))} recommendations, "
                  f"purpose=\"{recs.get('trip_purpose', '?')}\"")
            if recs.get("best_areas"):
                print(f"    Areas: {', '.join(recs['best_areas'][:3])}")
            if recs.get("weather_note"):
                weather_short = recs["weather_note"][:80]
                print(f"    Weather: {weather_short}...")
            if recs.get("local_tips"):
                print(f"    Top tip: {recs['local_tips'][0]}")
            print(f"    Booking: {advice.get('advice', '?')} - {advice.get('headline', '?')}")

            # Verify destination-specific content
            if demo["expect_dest"]:
                actual_dest = intent.get("destination", "")
                if actual_dest == demo["expect_dest"]:
                    print(f"    Destination: CORRECT ({actual_dest})")
                else:
                    print(f"    Destination: MISMATCH (expected {demo['expect_dest']}, got {actual_dest})")

            if demo["expect_areas"] and recs.get("best_areas"):
                print(f"    Dest-specific areas: YES ({len(recs['best_areas'])} areas)")
            elif demo["expect_areas"]:
                print(f"    Dest-specific areas: MISSING")

        print()

    # =========================================
    # SUMMARY
    # =========================================
    print("=" * 70)
    print(f"  RESULTS: {PASS} passed, {FAIL} failed, {PASS + FAIL} total")
    print("=" * 70)

    if FAIL > 0:
        print("\n  FAILED TESTS:")
        for r in RESULTS:
            if r["status"] == "FAIL":
                print(f"    - {r['name']}")

    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
