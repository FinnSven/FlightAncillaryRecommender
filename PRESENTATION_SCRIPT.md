# Flight Ancillary Recommender - Presentation Script

**Time Estimate:** 5-7 Minutes
**Audience:** Judges / Technical Panel / Business Stakeholders

---

## 1. Introduction (1 Minute)

**[Slide: Title Slide - Flight Ancillary Recommender]**

"Hi everyone. Today we are presenting the **Flight Ancillary Recommender**, an AI-powered engine designed to transform how airlines cross-sell products."

**[Slide: The Problem]**

"We identified a critical gap in the current flight booking experience: **Relevance**.
- Travelers are often bombarded with generic offers. Everyone gets asked to buy 'extra bags' or 'car rental', regardless of whether they are flying for a 2-day business meeting or a 2-week family vacation.
- This leads to decision fatigue for the user and missed revenue opportunities for the airline."

**[Slide: The Solution]**

"Our solution is an intelligent backend service that uses **Generative AI (Google Gemini 2.5)** to analyze the *entire context* of a trip.
- It doesn't just look at the route.
- It understands *who* is traveling (families vs. solo), *when* (winter vs. summer), and *where* (beach vs. ski vs. city).
- It then generates highly personalized recommendations with specific reasoning."

---

## 2. Live Demo (2-3 Minutes)

"Let's jump straight into a live demo of our API."

**[Action: Switch to Browser showing `http://localhost:8000/docs`]**

"I'm running the FastAPI backend locally. We'll use the interactive Swagger UI to simulate booking requests."

### Scenario A: Family Summer Holiday
*Type these values into the JSON request body:*
- **Origin:** ARN (Stockholm) -> **Destination:** BCN (Barcelona)
- **Dates:** July 15 - July 22 (Summer)
- **Travelers:** 4 people (Ages 35, 33, 8, 5)

"Here we have a classic family summer vacation. Let's see what the AI recommends."

**[Action: Click Execute]**

"Look at the response. It didn't just pick random items.
- **Top Recommendation:** 'Extra Checked Baggage'. **Reason:** 'Beach destination with 7-day family stay requires extra luggage for beach gear'.
- **Second:** 'Family Travel Insurance'.
- It knows this is a leisure trip and prioritizes accordingly."

### Scenario B: Solo Business Trip
*Type these values:*
- **Origin:** ARN -> **Destination:** FRA (Frankfurt)
- **Dates:** Dec 5 - Dec 6 (Winter, short trip)
- **Travelers:** 1 person (Age 42)
- **Class:** Economy

"Now, let's change the context completely. A 24-hour solo trip to Frankfurt in December."

**[Action: Click Execute]**

"The recommendations change instantly.
- **Top Recommendation:** 'Lounge Access' or 'Fast Track Security'.
- **Reason:** 'Short business trip requires efficiency and productive workspace'.
- It stopped suggesting 'Extra Baggage' because a business traveler on a 1-day trip doesn't need it."

---

## 3. Technical Architecture (1-2 Minutes)

**[Slide: Architecture Diagram]**

"Under the hood, this is a robust Python application built with **FastAPI**."

1.  **Input Processing:** We accept a rich `BookingRequest` model validated by Pydantic.
2.  **Destination Intelligence:** Before hitting the AI, we have a specialized `DestinationService`. It classifies over 80 major airports into types (Beach, Ski, Cultural, Business). It knows that 'INN' (Innsbruck) is a Ski destination and 'BCN' is a Beach destination.
3.  **Prompt Engineering:** We dynamically construct a complex prompt for **Google Gemini 2.5 Flash**. We feed it the trip details + the destination context + seasonal data.
4.  **Structured Output:** We enforce a strict JSON schema on the AI's response to ensure our frontend always gets clean, predictable data (price, priority score, benefits).

---

## 4. Business Value & Next Steps (1 Minute)

**[Slide: Impact]**

"Why does this matter?
1.  **Customer Experience:** Travelers feel understood. The offers feel like 'help', not 'spam'.
2.  **Revenue:** By showing the right product at the right time (e.g., Ski Equipment in Winter), conversion rates increase significantly."

**[Slide: Future Roadmap]**

"For Day 2, our plan is to:
- Build the React Frontend to visualize these cards.
- Expand the Destination Intelligence database.
- Integrate real-time pricing."

"Thank you. We are happy to take questions."
