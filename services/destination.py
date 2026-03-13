"""
Destination classification and intelligence service

Categorizes destinations and provides rich profile data:
weather, neighborhoods, cuisine, seasonal highlights, local tips.

Used by trip_recommender.py to give destination-specific recommendations
even without AI.
"""

from enum import Enum
from typing import Optional


class DestinationType(str, Enum):
    """Categories of destinations"""
    BEACH = "beach"
    CITY_BREAK = "city_break"
    SKI = "ski"
    ADVENTURE = "adventure"
    BUSINESS_HUB = "business_hub"
    CULTURAL = "cultural"
    NATURE = "nature"


def _dest(dest_type, name, country, **profile):
    """Build a destination entry with optional profile data."""
    entry = {"type": dest_type, "name": name, "country": country}
    entry.update(profile)
    return entry


class DestinationClassifier:
    """
    Classifies airport/city destinations into categories
    and provides rich destination intelligence.

    Profile fields (all optional, populated for major destinations):
    - best_areas: list of neighborhoods/areas to stay
    - local_cuisine: list of dishes/food experiences
    - weather: dict of season -> brief description
    - seasonal_highlights: dict of season -> what's special
    - tips: list of destination-specific practical tips
    - currency: local currency
    - language: primary language
    - timezone: UTC offset string
    """

    DESTINATIONS = {
        # =============================================
        # BEACH DESTINATIONS
        # =============================================
        "BCN": _dest(DestinationType.BEACH, "Barcelona", "Spain",
            best_areas=["Barceloneta", "Gothic Quarter", "Eixample", "Gracia"],
            local_cuisine=["paella", "patatas bravas", "pan con tomate", "cava", "churros con chocolate"],
            weather={"summer": "Hot, 28-33C, sunny", "winter": "Mild, 8-14C, occasional rain",
                     "spring": "Pleasant, 15-22C", "autumn": "Warm, 18-25C"},
            seasonal_highlights={"summer": "Beach season, outdoor festivals, La Merce",
                                 "winter": "Christmas markets, fewer crowds", "spring": "Sant Jordi (Apr 23), perfect weather",
                                 "autumn": "Wine harvest, still warm enough for beach"},
            tips=["Metro T-Casual card for 10 trips", "Book Sagrada Familia weeks in advance",
                  "Avoid Las Ramblas tourist restaurants", "Beaches are free but bring a towel"],
            currency="EUR", language="Catalan/Spanish", timezone="UTC+1"),

        "PMI": _dest(DestinationType.BEACH, "Palma de Mallorca", "Spain",
            best_areas=["Old Town Palma", "Playa de Palma", "Port de Soller", "Alcudia"],
            local_cuisine=["ensaimada pastry", "sobrasada", "tumbet", "pa amb oli", "hierbas liqueur"],
            weather={"summer": "Hot, 30-35C, dry", "winter": "Mild, 10-16C",
                     "spring": "Warm, 16-23C", "autumn": "Pleasant, 18-26C"},
            tips=["Rent a car to see the Serra de Tramuntana mountains",
                  "Soller tram is a fun vintage experience", "Old Town Palma is walkable and beautiful"],
            currency="EUR", language="Catalan/Spanish", timezone="UTC+1"),

        "AGP": _dest(DestinationType.BEACH, "Malaga", "Spain",
            best_areas=["Centro Historico", "La Malagueta", "Pedregalejo", "Nerja (nearby)"],
            local_cuisine=["espetos (grilled sardines)", "ajoblanco", "porra antequera", "tinto de verano"],
            weather={"summer": "Very hot, 30-38C", "winter": "Mild, 10-18C, sunniest winter in Europe",
                     "spring": "Perfect, 18-25C", "autumn": "Warm, 20-28C"},
            tips=["Free Picasso Museum on Sunday afternoons", "Pedregalejo has the best beach restaurants",
                  "Caminito del Rey gorge walk is a day trip away"],
            currency="EUR", language="Spanish", timezone="UTC+1"),

        "FAO": _dest(DestinationType.BEACH, "Faro", "Portugal",
            best_areas=["Faro Old Town", "Albufeira", "Lagos", "Tavira"],
            local_cuisine=["cataplana", "pasteis de nata", "grilled fish", "vinho verde", "piri-piri chicken"],
            weather={"summer": "Hot, 28-33C, dry", "winter": "Mild, 10-17C",
                     "spring": "Pleasant, 16-23C", "autumn": "Warm, 18-25C"},
            tips=["Lagos has the most dramatic cliff beaches", "Tavira is quieter and more authentic",
                  "Ria Formosa lagoon boat tours are excellent", "Portugal is very affordable compared to Spain"],
            currency="EUR", language="Portuguese", timezone="UTC+0"),

        "ALC": _dest(DestinationType.BEACH, "Alicante", "Spain",
            best_areas=["Playa de San Juan", "Barrio Santa Cruz", "El Campello"],
            local_cuisine=["arroz a banda", "turrón", "horchata", "tapas"],
            weather={"summer": "Very hot, 30-36C", "winter": "Mild, 10-17C",
                     "spring": "Warm, 17-24C", "autumn": "Pleasant, 18-26C"},
            tips=["Santa Barbara Castle has free entry and great views",
                  "Playa de San Juan is better than city centre beaches"],
            currency="EUR", language="Spanish/Valencian", timezone="UTC+1"),

        "HER": _dest(DestinationType.BEACH, "Heraklion (Crete)", "Greece",
            best_areas=["Heraklion Old Town", "Hersonissos", "Elounda", "Chania (west)"],
            local_cuisine=["dakos", "kalitsounia", "fresh grilled octopus", "raki", "Cretan olive oil"],
            weather={"summer": "Hot and dry, 28-35C", "winter": "Mild, 10-16C, some rain",
                     "spring": "Pleasant, 16-24C, wildflowers", "autumn": "Warm, 20-28C, sea still warm"},
            tips=["Rent a car - Crete is huge and public transport is limited",
                  "Knossos palace: book morning slot to avoid heat", "Samaria Gorge hike is spectacular but tough",
                  "Chania is worth the 2.5hr drive from Heraklion"],
            currency="EUR", language="Greek", timezone="UTC+2"),

        "RHO": _dest(DestinationType.BEACH, "Rhodes", "Greece",
            best_areas=["Rhodes Old Town", "Lindos", "Faliraki", "Ialyssos"],
            local_cuisine=["pitaroudia", "melekouni", "souma spirit", "fresh seafood"],
            weather={"summer": "Hot, 30-35C, virtually no rain", "winter": "Mild, 10-16C",
                     "spring": "Warm, 17-24C", "autumn": "Pleasant, 20-28C"},
            tips=["Rhodes Old Town is a UNESCO site - explore on foot",
                  "Lindos acropolis views are worth the climb"],
            currency="EUR", language="Greek", timezone="UTC+2"),

        "IBZ": _dest(DestinationType.BEACH, "Ibiza", "Spain",
            best_areas=["Ibiza Town (Dalt Vila)", "Santa Eulalia", "San Antonio", "Cala Comte"],
            local_cuisine=["bullit de peix", "flaó cheesecake", "hierbas ibicencas"],
            weather={"summer": "Hot, 28-33C, dry", "winter": "Mild, 10-16C",
                     "spring": "Pleasant, 16-23C", "autumn": "Warm, 18-26C"},
            tips=["North coast beaches are quieter than south", "Dalt Vila (old town) is stunning at sunset",
                  "Off-season (Oct-Apr) Ibiza is peaceful and cheap"],
            currency="EUR", language="Catalan/Spanish", timezone="UTC+1"),

        "DPS": _dest(DestinationType.BEACH, "Bali", "Indonesia",
            best_areas=["Seminyak", "Ubud", "Canggu", "Nusa Dua"],
            local_cuisine=["nasi goreng", "babi guling", "satay", "mie goreng", "fresh coconut"],
            weather={"summer": "Dry season, 27-30C", "winter": "Wet season, 27-30C, afternoon showers",
                     "spring": "End of wet season", "autumn": "Start of dry season"},
            tips=["Ubud for culture, Seminyak for nightlife, Nusa Dua for families",
                  "Always negotiate taxi prices or use Grab app",
                  "Temple dress code: shoulders and knees covered"],
            currency="IDR", language="Indonesian/Balinese", timezone="UTC+8"),

        "CUN": _dest(DestinationType.BEACH, "Cancun", "Mexico",
            best_areas=["Hotel Zone", "Downtown Cancun", "Playa del Carmen", "Tulum"],
            local_cuisine=["tacos al pastor", "ceviche", "cochinita pibil", "margaritas", "guacamole"],
            weather={"summer": "Hot and humid, 30-35C, hurricane season", "winter": "Warm, 24-30C, dry",
                     "spring": "Hot, 28-33C, spring break crowds", "autumn": "Warm, 26-32C, some rain"},
            tips=["Playa del Carmen and Tulum are worth day trips",
                  "Cenotes (natural swimming holes) are a must-visit",
                  "Chichen Itza day trip is long (2.5hrs each way) but worth it"],
            currency="MXN", language="Spanish", timezone="UTC-5"),

        "PUJ": _dest(DestinationType.BEACH, "Punta Cana", "Dominican Republic",
            best_areas=["Bavaro Beach", "Cap Cana", "Uvero Alto"],
            local_cuisine=["la bandera", "mofongo", "sancocho", "mamajuana"],
            weather={"summer": "Hot, 28-33C, occasional showers", "winter": "Warm, 24-30C, dry season"},
            tips=["Most visitors stay all-inclusive", "Book excursions through your resort for safety"],
            currency="DOP", language="Spanish", timezone="UTC-4"),

        "MBJ": _dest(DestinationType.BEACH, "Montego Bay", "Jamaica",
            best_areas=["Hip Strip", "Rose Hall", "Doctor's Cave Beach"],
            local_cuisine=["jerk chicken", "ackee and saltfish", "patties", "rum punch"],
            weather={"summer": "Hot, 28-33C, hurricane season", "winter": "Warm, 24-29C, dry"},
            tips=["Stay near the resort strip for safety", "Dunn's River Falls is the classic day trip"],
            currency="JMD", language="English", timezone="UTC-5"),

        "NCE": _dest(DestinationType.BEACH, "Nice", "France",
            best_areas=["Vieux Nice (Old Town)", "Promenade des Anglais", "Cimiez", "Villefranche-sur-Mer"],
            local_cuisine=["salade nicoise", "socca", "pissaladiere", "ratatouille", "rose wine"],
            weather={"summer": "Hot, 26-30C, sunny", "winter": "Mild, 8-14C, sunny days common",
                     "spring": "Pleasant, 14-20C", "autumn": "Warm, 16-24C"},
            tips=["Monaco is a 20-min train ride", "Promenade des Anglais beach is pebbles not sand",
                  "Old Town market (Cours Saleya) is excellent", "French Riviera day trips: Antibes, Cannes, Eze"],
            currency="EUR", language="French", timezone="UTC+1"),

        "SPU": _dest(DestinationType.BEACH, "Split", "Croatia",
            best_areas=["Diocletian's Palace", "Bacvice Beach", "Marjan Hill", "Trogir (nearby)"],
            local_cuisine=["peka (baked meat)", "black risotto", "buzara prawns", "Croatian wine"],
            weather={"summer": "Hot, 28-33C, dry", "winter": "Mild, 7-13C",
                     "spring": "Pleasant, 14-22C", "autumn": "Warm, 16-25C"},
            tips=["Gateway to Hvar, Brac, and Vis islands", "Diocletian's Palace is a living monument - shops and bars inside",
                  "Plitvice Lakes is a long but worthwhile day trip"],
            currency="EUR", language="Croatian", timezone="UTC+1"),

        "DBV": _dest(DestinationType.BEACH, "Dubrovnik", "Croatia",
            best_areas=["Old Town", "Lapad", "Cavtat", "Lokrum Island"],
            local_cuisine=["fresh oysters from Ston", "octopus salad", "pasticada", "Croatian wine"],
            weather={"summer": "Hot, 28-32C, crowded", "winter": "Mild, 8-14C, quiet",
                     "spring": "Pleasant, 15-22C, ideal", "autumn": "Warm, 17-25C"},
            tips=["City walls walk is a must but go early morning", "Lokrum Island ferry is a quick escape",
                  "Game of Thrones tours are everywhere", "Visit in shoulder season - summer is extremely crowded"],
            currency="EUR", language="Croatian", timezone="UTC+1"),

        "LPA": _dest(DestinationType.BEACH, "Gran Canaria", "Spain",
            best_areas=["Las Palmas", "Maspalomas", "Puerto de Mogan"],
            local_cuisine=["papas arrugadas con mojo", "gofio", "ropa vieja canaria"],
            weather={"summer": "Warm, 24-30C", "winter": "Mild, 18-22C - 'eternal spring'",
                     "spring": "Pleasant, 20-25C", "autumn": "Warm, 22-27C"},
            tips=["Year-round destination - great for winter sun",
                  "Maspalomas sand dunes are unique", "Las Palmas has a great surf scene"],
            currency="EUR", language="Spanish", timezone="UTC+0"),

        "TFS": _dest(DestinationType.BEACH, "Tenerife South", "Spain",
            best_areas=["Los Cristianos", "Costa Adeje", "Puerto de la Cruz (north)"],
            local_cuisine=["papas arrugadas", "mojo rojo/verde", "bienmesabe"],
            weather={"summer": "Warm, 24-30C", "winter": "Mild, 18-23C, sunniest Canary Island south",
                     "spring": "Pleasant, 20-25C", "autumn": "Warm, 22-27C"},
            tips=["Mount Teide cable car is spectacular", "North is greener and cooler than south",
                  "Whale watching tours from Los Gigantes"],
            currency="EUR", language="Spanish", timezone="UTC+0"),

        # =============================================
        # CITY BREAKS
        # =============================================
        "LON": _dest(DestinationType.CITY_BREAK, "London", "UK",
            best_areas=["Covent Garden", "South Bank", "Shoreditch", "Kensington", "Camden"],
            local_cuisine=["Sunday roast", "fish and chips", "full English breakfast", "pie and mash", "afternoon tea"],
            weather={"summer": "Mild, 18-25C, occasional rain", "winter": "Cold, 3-8C, grey and damp",
                     "spring": "Cool, 10-17C, improving", "autumn": "Mild, 10-16C, colourful parks"},
            tips=["Oyster card or contactless for transport", "Many museums are free (British Museum, Tate, V&A)",
                  "Borough Market for food, Camden Market for vintage", "West End theatre: book day-of at TKTS booth"],
            currency="GBP", language="English", timezone="UTC+0"),
        "LHR": _dest(DestinationType.CITY_BREAK, "London Heathrow", "UK",
            best_areas=["Covent Garden", "South Bank", "Shoreditch", "Kensington"],
            local_cuisine=["Sunday roast", "fish and chips", "afternoon tea"],
            weather={"summer": "Mild, 18-25C", "winter": "Cold, 3-8C, grey"},
            tips=["Heathrow Express to Paddington: 15 min", "Piccadilly line is cheaper but slower (50 min)"],
            currency="GBP", language="English", timezone="UTC+0"),
        "LGW": _dest(DestinationType.CITY_BREAK, "London Gatwick", "UK",
            best_areas=["Covent Garden", "South Bank", "Shoreditch"],
            tips=["Gatwick Express to Victoria: 30 min", "Thameslink to central London is cheaper"],
            currency="GBP", language="English", timezone="UTC+0"),

        "PAR": _dest(DestinationType.CITY_BREAK, "Paris", "France",
            best_areas=["Le Marais", "Saint-Germain", "Montmartre", "Latin Quarter"],
            local_cuisine=["croissant", "croque monsieur", "steak frites", "coq au vin", "macarons", "wine"],
            weather={"summer": "Warm, 20-28C, long days", "winter": "Cold, 2-8C, magical Christmas lights",
                     "spring": "Mild, 10-18C, cherry blossoms", "autumn": "Cool, 8-16C, fewer tourists"},
            tips=["Museum Pass saves money and time", "Walk along the Seine at sunset",
                  "Avoid restaurants directly on major tourist squares", "Metro is excellent - get a carnet of 10 tickets"],
            currency="EUR", language="French", timezone="UTC+1"),
        "CDG": _dest(DestinationType.CITY_BREAK, "Paris CDG", "France",
            best_areas=["Le Marais", "Saint-Germain", "Montmartre"],
            local_cuisine=["croissant", "steak frites", "coq au vin", "macarons"],
            weather={"summer": "Warm, 20-28C", "winter": "Cold, 2-8C"},
            tips=["RER B from CDG to central Paris: 35 min, ~11 EUR"],
            currency="EUR", language="French", timezone="UTC+1"),

        "AMS": _dest(DestinationType.CITY_BREAK, "Amsterdam", "Netherlands",
            best_areas=["Jordaan", "De Pijp", "Canal Ring", "Oud-West"],
            local_cuisine=["bitterballen", "stroopwafels", "haring (raw herring)", "Dutch pancakes", "kroket"],
            weather={"summer": "Mild, 18-24C, long days", "winter": "Cold, 1-6C, windy and damp",
                     "spring": "Cool, 8-16C, tulip season", "autumn": "Cool, 8-14C, rainy"},
            seasonal_highlights={"spring": "Keukenhof tulip gardens (Mar-May), King's Day (Apr 27)"},
            tips=["Rent a bike - it's how locals get around", "I Amsterdam City Card for museums and transport",
                  "Anne Frank House: book online 6 weeks ahead", "De Pijp has the best food market (Albert Cuyp)"],
            currency="EUR", language="Dutch", timezone="UTC+1"),

        "BER": _dest(DestinationType.CITY_BREAK, "Berlin", "Germany",
            best_areas=["Mitte", "Kreuzberg", "Prenzlauer Berg", "Friedrichshain"],
            local_cuisine=["currywurst", "doner kebab", "schnitzel", "Berliner Weisse beer", "Pfannkuchen"],
            weather={"summer": "Warm, 20-28C", "winter": "Cold, -2 to 4C, grey",
                     "spring": "Cool, 8-18C", "autumn": "Cool, 6-14C"},
            tips=["Berlin WelcomeCard for transport + museum discounts", "East Side Gallery is free",
                  "Kreuzberg has the best nightlife and food", "Many clubs are cash-only"],
            currency="EUR", language="German", timezone="UTC+1"),

        "ROM": _dest(DestinationType.CITY_BREAK, "Rome", "Italy",
            best_areas=["Trastevere", "Centro Storico", "Monti", "Testaccio"],
            local_cuisine=["carbonara", "cacio e pepe", "supplì", "gelato", "espresso", "pizza al taglio"],
            weather={"summer": "Very hot, 28-35C", "winter": "Mild, 5-13C, occasional rain",
                     "spring": "Pleasant, 14-22C", "autumn": "Mild, 14-24C"},
            tips=["Book Colosseum + Forum combo ticket online", "Trastevere for dinner - authentic and lively",
                  "Avoid eating near the Vatican - tourist trap prices", "Tap water is safe and free from nasoni fountains"],
            currency="EUR", language="Italian", timezone="UTC+1"),
        "FCO": _dest(DestinationType.CITY_BREAK, "Rome Fiumicino", "Italy",
            best_areas=["Trastevere", "Centro Storico", "Monti"],
            local_cuisine=["carbonara", "cacio e pepe", "supplì", "gelato"],
            weather={"summer": "Very hot, 28-35C", "winter": "Mild, 5-13C"},
            tips=["Leonardo Express to Termini: 32 min, 14 EUR"],
            currency="EUR", language="Italian", timezone="UTC+1"),

        "MAD": _dest(DestinationType.CITY_BREAK, "Madrid", "Spain",
            best_areas=["Malasana", "La Latina", "Chueca", "Sol/Gran Via"],
            local_cuisine=["jamon iberico", "bocadillo de calamares", "cocido madrileno", "churros con chocolate", "vermouth"],
            weather={"summer": "Very hot, 30-38C, dry", "winter": "Cold and dry, 2-10C",
                     "spring": "Pleasant, 14-22C", "autumn": "Mild, 12-22C"},
            tips=["Prado Museum is free last 2 hours of the day", "La Latina for Sunday tapas and Rastro flea market",
                  "Dinner starts at 9-10pm", "Retiro Park is perfect for a morning walk"],
            currency="EUR", language="Spanish", timezone="UTC+1"),

        "VIE": _dest(DestinationType.CITY_BREAK, "Vienna", "Austria",
            best_areas=["Innere Stadt (1st district)", "Neubau (7th)", "Leopoldstadt (2nd)"],
            local_cuisine=["wiener schnitzel", "sachertorte", "apfelstrudel", "tafelspitz", "Viennese coffee"],
            weather={"summer": "Warm, 22-28C", "winter": "Cold, -2 to 4C, Christmas markets",
                     "spring": "Mild, 10-18C", "autumn": "Cool, 6-16C"},
            seasonal_highlights={"winter": "Famous Christmas markets (Rathausplatz, Schonbrunn)"},
            tips=["Vienna City Card for transport + museum discounts", "Opera standing tickets from 4 EUR",
                  "Coffee house culture is a UNESCO tradition - sit and linger"],
            currency="EUR", language="German", timezone="UTC+1"),

        "PRG": _dest(DestinationType.CITY_BREAK, "Prague", "Czech Republic",
            best_areas=["Old Town (Stare Mesto)", "Mala Strana", "Vinohrady", "Zizkov"],
            local_cuisine=["svickova", "trdelnik", "koleno (pork knuckle)", "Czech beer", "goulash"],
            weather={"summer": "Warm, 20-28C", "winter": "Cold, -3 to 3C, magical snow",
                     "spring": "Cool, 8-18C", "autumn": "Cool, 6-14C"},
            tips=["Cross Charles Bridge at sunrise to avoid crowds", "Czech beer is cheaper than water in pubs",
                  "Vinohrady and Zizkov are where locals eat - much cheaper than Old Town"],
            currency="CZK", language="Czech", timezone="UTC+1"),

        "BUD": _dest(DestinationType.CITY_BREAK, "Budapest", "Hungary",
            best_areas=["District VII (Jewish Quarter)", "District V (Belvaros)", "Buda Castle area"],
            local_cuisine=["goulash", "langos", "chimney cake", "chicken paprikash", "Hungarian wine"],
            weather={"summer": "Hot, 25-32C", "winter": "Cold, -2 to 5C",
                     "spring": "Mild, 10-20C", "autumn": "Cool, 8-18C"},
            tips=["Thermal baths are a must - Szechenyi or Gellert", "Ruin bars in District VII for nightlife",
                  "Buda side for views and history, Pest side for food and nightlife"],
            currency="HUF", language="Hungarian", timezone="UTC+1"),

        "DUB": _dest(DestinationType.CITY_BREAK, "Dublin", "Ireland",
            best_areas=["Temple Bar", "St Stephen's Green", "Portobello", "Smithfield"],
            local_cuisine=["Irish stew", "full Irish breakfast", "soda bread", "Guinness", "oysters"],
            weather={"summer": "Mild, 15-20C, long days", "winter": "Cool, 3-8C, rainy",
                     "spring": "Cool, 7-13C", "autumn": "Cool, 8-14C"},
            tips=["Guinness Storehouse is touristy but fun", "Trinity College Book of Kells needs advance booking",
                  "Pubs have live music most nights - just walk in"],
            currency="EUR", language="English/Irish", timezone="UTC+0"),

        "EDI": _dest(DestinationType.CITY_BREAK, "Edinburgh", "UK",
            best_areas=["Old Town", "New Town", "Stockbridge", "Leith"],
            local_cuisine=["haggis", "Scottish salmon", "Scotch whisky", "cranachan", "cullen skink"],
            weather={"summer": "Cool, 14-20C, long days", "winter": "Cold, 1-7C, very short days",
                     "spring": "Cool, 6-13C", "autumn": "Cool, 7-14C"},
            seasonal_highlights={"summer": "Edinburgh Fringe Festival (August) - world's largest arts festival"},
            tips=["Arthur's Seat hike for panoramic views", "Royal Mile is touristy - explore Grassmarket instead",
                  "Book Fringe shows months ahead in August"],
            currency="GBP", language="English", timezone="UTC+0"),

        "LIS": _dest(DestinationType.CITY_BREAK, "Lisbon", "Portugal",
            best_areas=["Alfama", "Bairro Alto", "Baixa", "Belem"],
            local_cuisine=["pasteis de nata", "bacalhau", "bifana", "ginjinha", "sardines"],
            weather={"summer": "Hot, 26-32C, dry", "winter": "Mild, 8-15C, some rain",
                     "spring": "Pleasant, 15-22C", "autumn": "Warm, 16-24C"},
            tips=["Tram 28 is iconic but packed - walk the route instead",
                  "Pasteis de Belem is worth the queue", "Lisbon is very hilly - wear good shoes",
                  "Sintra day trip is a must (30 min by train)"],
            currency="EUR", language="Portuguese", timezone="UTC+0"),

        "MXP": _dest(DestinationType.CITY_BREAK, "Milan", "Italy",
            best_areas=["Brera", "Navigli", "Porta Romana", "Isola"],
            local_cuisine=["risotto alla milanese", "cotoletta", "panettone", "aperitivo Negroni"],
            weather={"summer": "Hot and humid, 28-33C", "winter": "Cold and foggy, 0-6C",
                     "spring": "Mild, 12-20C", "autumn": "Cool, 8-18C"},
            tips=["Book Last Supper tickets months ahead", "Navigli district for evening aperitivo",
                  "Lake Como is a 1-hour train ride"],
            currency="EUR", language="Italian", timezone="UTC+1"),

        "WAW": _dest(DestinationType.CITY_BREAK, "Warsaw", "Poland",
            best_areas=["Old Town", "Nowy Swiat", "Praga", "Mokotow"],
            local_cuisine=["pierogi", "zurek soup", "bigos", "Polish vodka", "paczki doughnuts"],
            weather={"summer": "Warm, 20-27C", "winter": "Cold, -5 to 2C, snow",
                     "spring": "Cool, 8-17C", "autumn": "Cool, 5-14C"},
            tips=["Old Town was entirely rebuilt after WWII - remarkable", "Very affordable by EU standards",
                  "Praga district has the best street art and hipster bars"],
            currency="PLN", language="Polish", timezone="UTC+1"),

        "COP": _dest(DestinationType.CITY_BREAK, "Copenhagen", "Denmark"),

        # =============================================
        # SKI DESTINATIONS
        # =============================================
        "GVA": _dest(DestinationType.SKI, "Geneva", "Switzerland",
            best_areas=["Chamonix (1hr)", "Verbier (2hr)", "Les Gets/Morzine (1hr)"],
            local_cuisine=["fondue", "raclette", "rosti", "Swiss chocolate"],
            weather={"winter": "Cold, -2 to 4C, snow in mountains", "summer": "Warm, 20-28C, hiking season"},
            seasonal_highlights={"winter": "World-class skiing Dec-Apr, Chamonix/Verbier access"},
            tips=["Geneva is the gateway - resorts are 1-2hrs by car/bus", "Swiss Ski Pass covers multiple resorts",
                  "Bring cash - mountain restaurants don't always take cards"],
            currency="CHF", language="French", timezone="UTC+1"),

        "ZRH": _dest(DestinationType.SKI, "Zurich", "Switzerland",
            best_areas=["Davos/Klosters (2hr)", "Engelberg (1hr)", "Laax (1.5hr)", "Zermatt (3hr)"],
            local_cuisine=["fondue", "raclette", "zurcher geschnetzeltes", "birchermuesli"],
            weather={"winter": "Cold, -2 to 4C, reliable snow above 2000m", "summer": "Warm, 20-26C"},
            tips=["Swiss Travel Pass covers trains to resort bases", "Zermatt has guaranteed snow but is 3hrs away",
                  "Engelberg/Titlis is closest major ski area to Zurich"],
            currency="CHF", language="German", timezone="UTC+1"),

        "INN": _dest(DestinationType.SKI, "Innsbruck", "Austria",
            best_areas=["Nordkette (in city)", "Stubai Glacier (30min)", "Axamer Lizum", "Igls"],
            local_cuisine=["tiroler grostl", "kaiserschmarrn", "knodel", "Austrian gluhwein"],
            weather={"winter": "Cold, -5 to 3C, excellent snow", "summer": "Warm, 18-26C, hiking"},
            seasonal_highlights={"winter": "Ski from the city! Nordkette gondola starts in town centre"},
            tips=["Only city where you can ski from the city centre", "Stubai Glacier for guaranteed snow",
                  "Innsbruck Card covers cable cars and museums", "Christmas markets are magical"],
            currency="EUR", language="German", timezone="UTC+1"),

        "SZG": _dest(DestinationType.SKI, "Salzburg", "Austria",
            best_areas=["Obertauern (1.5hr)", "Flachau/Ski Amade (1hr)", "Kaprun/Zell am See (1.5hr)"],
            local_cuisine=["salzburger nockerl", "mozartkugel", "Austrian strudel"],
            weather={"winter": "Cold, -3 to 3C, heavy snowfall common", "summer": "Warm, 18-26C"},
            tips=["Salzburg old town is a UNESCO site - worth a day before skiing",
                  "Ski Amade pass covers 760km of pistes", "Sound of Music tour is surprisingly fun"],
            currency="EUR", language="German", timezone="UTC+1"),

        "GRZ": _dest(DestinationType.SKI, "Graz", "Austria",
            best_areas=["Schladming (1.5hr)", "Planai"],
            local_cuisine=["styrian pumpkin seed oil", "brettljause", "schilcher wine"],
            weather={"winter": "Cold, -3 to 4C", "summer": "Warm, 20-28C"},
            tips=["Graz old town is underrated - great food scene", "Schladming hosted World Cup skiing"],
            currency="EUR", language="German", timezone="UTC+1"),

        "TRN": _dest(DestinationType.SKI, "Turin", "Italy",
            best_areas=["Sestriere (2hr)", "Bardonecchia (1.5hr)", "Via Lattea"],
            local_cuisine=["bagna cauda", "vitello tonnato", "bicerin coffee", "agnolotti"],
            weather={"winter": "Cold, -2 to 5C, Alpine snow", "summer": "Warm, 22-30C"},
            seasonal_highlights={"winter": "2006 Winter Olympics venues still in use"},
            tips=["Turin is Italy's chocolate capital - try the gianduja",
                  "Via Lattea (Milky Way) ski area is massive and affordable compared to France/Switzerland"],
            currency="EUR", language="Italian", timezone="UTC+1"),

        "GRO": _dest(DestinationType.SKI, "Grenoble", "France",
            best_areas=["Alpe d'Huez (1hr)", "Les Deux Alpes (1.5hr)", "Chamrousse (30min)"],
            local_cuisine=["tartiflette", "gratin dauphinois", "Chartreuse liqueur"],
            weather={"winter": "Cold, -2 to 5C, good snow record", "summer": "Warm, 20-28C"},
            tips=["Gateway to some of France's best skiing", "Alpe d'Huez has sun-drenched south-facing slopes",
                  "Les Deux Alpes has summer glacier skiing"],
            currency="EUR", language="French", timezone="UTC+1"),

        # =============================================
        # BUSINESS HUBS
        # =============================================
        "FRA": _dest(DestinationType.BUSINESS_HUB, "Frankfurt", "Germany",
            best_areas=["Sachsenhausen", "Bahnhofsviertel", "Nordend", "Westend"],
            local_cuisine=["apfelwein (apple wine)", "grune sosse", "handkase mit musik", "rippchen"],
            weather={"summer": "Warm, 22-28C", "winter": "Cold, 0-5C",
                     "spring": "Mild, 10-18C", "autumn": "Cool, 6-14C"},
            tips=["Main Tower observation deck for skyline views", "Sachsenhausen for traditional apple wine pubs",
                  "Kleinmarkthalle for lunch", "S-Bahn from airport to city: 15 min"],
            currency="EUR", language="German", timezone="UTC+1"),

        "MUC": _dest(DestinationType.BUSINESS_HUB, "Munich", "Germany",
            best_areas=["Altstadt (Old Town)", "Schwabing", "Maxvorstadt", "Haidhausen"],
            local_cuisine=["weisswurst", "pretzel", "schweinshaxe", "obatzda", "Bavarian beer"],
            weather={"summer": "Warm, 20-28C, thunderstorms", "winter": "Cold, -3 to 3C, Alpine views on clear days",
                     "spring": "Mild, 8-18C", "autumn": "Cool, 6-14C"},
            seasonal_highlights={"autumn": "Oktoberfest (late Sep-early Oct)"},
            tips=["Englischer Garten is bigger than Central Park", "Beer gardens are a way of life - Augustiner is local favourite",
                  "Day trip to Neuschwanstein Castle (2hrs by train)"],
            currency="EUR", language="German", timezone="UTC+1"),

        "BRU": _dest(DestinationType.BUSINESS_HUB, "Brussels", "Belgium",
            best_areas=["Grand Place area", "Ixelles", "Saint-Gilles", "EU Quarter"],
            local_cuisine=["moules-frites", "waffles", "Belgian chocolate", "stoofvlees", "Belgian beer"],
            weather={"summer": "Mild, 18-24C", "winter": "Cold, 1-6C, grey and damp",
                     "spring": "Cool, 8-16C", "autumn": "Cool, 6-14C"},
            tips=["Grand Place is stunning at night", "EU Quarter for business, Ixelles for dining",
                  "Delirium Cafe has 2000+ beers", "Brussels is compact - most things are walkable"],
            currency="EUR", language="French/Dutch", timezone="UTC+1"),

        "CPH": _dest(DestinationType.BUSINESS_HUB, "Copenhagen", "Denmark",
            best_areas=["Nyhavn", "Vesterbro", "Norrebro", "Frederiksberg"],
            local_cuisine=["smorrebrod", "Danish pastry (wienerbroed)", "frikadeller", "New Nordic cuisine"],
            weather={"summer": "Mild, 17-24C, very long days", "winter": "Cold, -1 to 4C, dark by 3:30pm",
                     "spring": "Cool, 6-14C", "autumn": "Cool, 6-12C"},
            seasonal_highlights={"summer": "Tivoli Gardens, outdoor swimming (Islands Brygge)", "winter": "Hygge season, Christmas markets"},
            tips=["Rent a bike - Copenhagen is made for cycling", "Tivoli is touristy but genuinely charming",
                  "Noma and Geranium for world-class dining (book months ahead)", "Copenhagen Card for transport and museums"],
            currency="DKK", language="Danish", timezone="UTC+1"),

        "ARN": _dest(DestinationType.BUSINESS_HUB, "Stockholm", "Sweden",
            best_areas=["Gamla Stan", "Sodermalm", "Ostermalm", "Kungsholmen"],
            local_cuisine=["kottbullar (meatballs)", "sill (herring)", "kanelbulle", "toast Skagen", "Swedish fika"],
            weather={"summer": "Mild, 18-25C, nearly 24hr daylight", "winter": "Cold, -5 to 2C, dark by 3pm",
                     "spring": "Cool, 5-14C, snow melting", "autumn": "Cool, 5-12C, beautiful colours"},
            seasonal_highlights={"summer": "Midsommar celebrations, archipelago boat trips",
                                 "winter": "Christmas markets in Gamla Stan, ice skating"},
            tips=["SL Access card for public transport", "Sodermalm for hipster cafes and vintage shops",
                  "Archipelago day trips in summer are magical", "Fika (coffee break) is sacred - join in"],
            currency="SEK", language="Swedish", timezone="UTC+1"),

        "GOT": _dest(DestinationType.BUSINESS_HUB, "Gothenburg", "Sweden",
            best_areas=["Haga", "Linne", "Majorna", "Avenyn"],
            local_cuisine=["fresh seafood", "smorgasbord", "prinsesstarta", "west coast oysters", "fika"],
            weather={"summer": "Mild, 17-23C", "winter": "Cold, -2 to 4C, rainy",
                     "spring": "Cool, 5-14C", "autumn": "Cool, 5-12C"},
            tips=["Feskekorka (fish church) for fresh seafood", "Haga district for cozy cafes and giant cinnamon buns",
                  "Liseberg amusement park - great for families", "Gothenburg archipelago is less touristy than Stockholm's"],
            currency="SEK", language="Swedish", timezone="UTC+1"),

        "OSL": _dest(DestinationType.BUSINESS_HUB, "Oslo", "Norway",
            best_areas=["Grunerlokka", "Aker Brygge", "Sentrum", "Majorstuen"],
            local_cuisine=["brunost (brown cheese)", "rakfisk", "farikal", "Norwegian salmon", "aquavit"],
            weather={"summer": "Mild, 16-24C, long days", "winter": "Cold, -7 to 0C, snow, short days",
                     "spring": "Cool, 4-14C", "autumn": "Cool, 4-12C"},
            tips=["Oslo Pass for museums and transport", "Vigeland Sculpture Park is free and amazing",
                  "Oslo is expensive - eat lunch specials (dagens rett)", "Grunerlokka for bars and vintage shops"],
            currency="NOK", language="Norwegian", timezone="UTC+1"),

        "HEL": _dest(DestinationType.BUSINESS_HUB, "Helsinki", "Finland",
            best_areas=["Kamppi", "Kallio", "Design District", "Suomenlinna (island)"],
            local_cuisine=["karelian pies", "salmon soup", "reindeer steak", "Finnish rye bread", "Finnish vodka"],
            weather={"summer": "Mild, 16-24C, white nights", "winter": "Very cold, -10 to -2C, very short days",
                     "spring": "Cool, 2-12C", "autumn": "Cool, 2-10C"},
            tips=["Suomenlinna fortress is a ferry ride away - great half-day trip", "Public saunas are a must-do cultural experience",
                  "Tallinn (Estonia) is a 2-hour ferry away", "Design District for Finnish design and architecture"],
            currency="EUR", language="Finnish/Swedish", timezone="UTC+2"),

        "JFK": _dest(DestinationType.BUSINESS_HUB, "New York JFK", "USA",
            best_areas=["Midtown", "SoHo", "Williamsburg", "Upper West Side"],
            local_cuisine=["NYC pizza", "bagels", "pastrami sandwich", "cheesecake", "craft cocktails"],
            weather={"summer": "Hot and humid, 28-34C", "winter": "Cold, -3 to 5C, possible snow",
                     "spring": "Mild, 10-20C, Central Park blooms", "autumn": "Mild, 10-22C, fall colours"},
            tips=["AirTrain + subway from JFK: cheapest option (~$10)", "OMNY contactless payment on subway",
                  "Walk the Brooklyn Bridge at sunrise", "Broadway: lottery tickets for cheap seats"],
            currency="USD", language="English", timezone="UTC-5"),

        "EWR": _dest(DestinationType.BUSINESS_HUB, "Newark", "USA",
            best_areas=["Midtown Manhattan", "SoHo", "Lower Manhattan"],
            tips=["NJ Transit to Penn Station: 25 min", "Often cheaper flights than JFK/LGA"],
            currency="USD", language="English", timezone="UTC-5"),

        "SFO": _dest(DestinationType.BUSINESS_HUB, "San Francisco", "USA",
            best_areas=["Mission District", "Hayes Valley", "Marina", "SOMA"],
            local_cuisine=["sourdough bread", "cioppino", "Mission burritos", "craft beer", "Dungeness crab"],
            weather={"summer": "Cool and foggy, 15-20C (bring layers!)", "winter": "Mild, 8-14C, some rain",
                     "spring": "Mild, 12-18C", "autumn": "Warmest season, 16-22C"},
            tips=["Mark Twain never said 'coldest winter I ever spent was a summer in SF' but the fog is real",
                  "BART from SFO to downtown: 30 min", "Cable cars are fun but walk-on lines are long - board at less popular stops"],
            currency="USD", language="English", timezone="UTC-8"),

        "SIN": _dest(DestinationType.BUSINESS_HUB, "Singapore", "Singapore",
            best_areas=["Marina Bay", "Chinatown", "Kampong Glam", "Tiong Bahru"],
            local_cuisine=["chicken rice", "laksa", "chilli crab", "satay", "kaya toast"],
            weather={"summer": "Hot and humid, 30-34C, thunderstorms", "winter": "Hot and humid, 28-32C, wetter",
                     "spring": "Hot, 30-33C", "autumn": "Hot, 29-32C"},
            tips=["Hawker centres for incredible cheap food", "Gardens by the Bay at night is spectacular",
                  "MRT is efficient and clean", "Singapore is strict - no chewing gum, no jaywalking"],
            currency="SGD", language="English/Mandarin/Malay/Tamil", timezone="UTC+8"),

        "HKG": _dest(DestinationType.BUSINESS_HUB, "Hong Kong", "Hong Kong",
            best_areas=["Central", "Tsim Sha Tsui", "Wan Chai", "Mong Kok"],
            local_cuisine=["dim sum", "roast goose", "wonton noodles", "egg waffles", "milk tea"],
            weather={"summer": "Hot and humid, 28-33C, typhoon season", "winter": "Cool, 12-18C",
                     "spring": "Warm, 18-26C, humid", "autumn": "Pleasant, 22-28C, best season"},
            tips=["Octopus card for all transport", "Star Ferry across the harbour is iconic (and cheap)",
                  "Victoria Peak for views - take the tram up", "Dai pai dong (street food stalls) for authentic meals"],
            currency="HKD", language="Cantonese/English", timezone="UTC+8"),

        "DXB": _dest(DestinationType.BUSINESS_HUB, "Dubai", "UAE",
            best_areas=["Downtown Dubai", "Dubai Marina", "Jumeirah", "Deira (old Dubai)"],
            local_cuisine=["shawarma", "hummus", "machboos", "Arabic coffee", "dates"],
            weather={"summer": "Extreme heat, 38-48C - avoid", "winter": "Perfect, 18-26C",
                     "spring": "Hot, 28-38C", "autumn": "Hot, 30-38C"},
            tips=["Visit Nov-Mar for pleasant weather", "Metro is excellent and cheap",
                  "Friday brunch is a Dubai institution", "Old Dubai (Deira/Bur Dubai) has more character than the malls"],
            currency="AED", language="Arabic/English", timezone="UTC+4"),

        # =============================================
        # CULTURAL
        # =============================================
        "ATH": _dest(DestinationType.CULTURAL, "Athens", "Greece",
            best_areas=["Plaka", "Monastiraki", "Kolonaki", "Psyrri"],
            local_cuisine=["moussaka", "souvlaki", "spanakopita", "tzatziki", "ouzo", "baklava"],
            weather={"summer": "Very hot, 32-38C", "winter": "Mild, 7-14C",
                     "spring": "Pleasant, 16-24C", "autumn": "Warm, 18-28C"},
            tips=["Acropolis: go at opening (8am) to beat heat and crowds",
                  "Plaka for atmosphere but eat one street back from the Acropolis for better value",
                  "Athens Riviera (tram to Glyfada) has great beaches", "Combined archaeology ticket covers 7 sites"],
            currency="EUR", language="Greek", timezone="UTC+2"),

        "IST": _dest(DestinationType.CULTURAL, "Istanbul", "Turkey",
            best_areas=["Sultanahmet", "Beyoglu/Galata", "Kadikoy (Asian side)", "Besiktas"],
            local_cuisine=["kebab", "baklava", "pide", "simit", "Turkish tea", "meze", "Turkish delight"],
            weather={"summer": "Hot, 28-33C, humid", "winter": "Cold, 3-9C, some snow",
                     "spring": "Mild, 12-20C, tulip season", "autumn": "Mild, 12-22C"},
            tips=["Istanbulkart for all transport", "Grand Bazaar: haggle (start at 50% of asking price)",
                  "Kadikoy (Asian side) has the best food scene", "Book Hagia Sophia and Topkapi early morning"],
            currency="TRY", language="Turkish", timezone="UTC+3"),

        "CAI": _dest(DestinationType.CULTURAL, "Cairo", "Egypt",
            best_areas=["Zamalek", "Downtown Cairo", "Giza (for pyramids)", "Islamic Cairo"],
            local_cuisine=["koshari", "ful medames", "ta'ameya (falafel)", "molokhia", "Egyptian tea"],
            weather={"summer": "Extreme heat, 35-42C", "winter": "Mild, 10-20C, best time to visit",
                     "spring": "Warm, 20-30C, sandstorms possible", "autumn": "Warm, 22-32C"},
            tips=["Visit pyramids at opening (8am) before tour buses arrive",
                  "Egyptian Museum is moving to Grand Egyptian Museum (GEM) near Giza",
                  "Uber works well in Cairo - safer than negotiating taxis"],
            currency="EGP", language="Arabic", timezone="UTC+2"),

        "BKK": _dest(DestinationType.CULTURAL, "Bangkok", "Thailand",
            best_areas=["Sukhumvit", "Silom", "Old City (Rattanakosin)", "Chinatown"],
            local_cuisine=["pad thai", "green curry", "tom yum", "mango sticky rice", "som tam"],
            weather={"summer": "Hot and wet, 30-36C, monsoon season", "winter": "Warm and dry, 26-32C, best time",
                     "spring": "Very hot, 32-38C", "autumn": "Warm, 28-33C, end of rainy season"},
            tips=["BTS Skytrain and MRT for getting around - avoid taxis in rush hour",
                  "Street food is safe and incredible - look for busy stalls",
                  "Grand Palace requires covered shoulders and knees",
                  "Chatuchak Weekend Market has 15,000+ stalls"],
            currency="THB", language="Thai", timezone="UTC+7"),

        "DEL": _dest(DestinationType.CULTURAL, "Delhi", "India",
            best_areas=["Connaught Place", "Hauz Khas", "Chandni Chowk", "Lodhi Colony"],
            local_cuisine=["butter chicken", "chole bhature", "paratha", "chaat", "lassi"],
            weather={"summer": "Extreme heat, 38-46C", "winter": "Cool, 5-20C, best time but foggy",
                     "spring": "Hot, 25-38C", "autumn": "Warm, 22-34C, post-monsoon"},
            tips=["Oct-Mar is the only comfortable time to visit", "Delhi Metro is excellent",
                  "Old Delhi (Chandni Chowk) is chaotic but magical", "Taj Mahal in Agra is a 2-3hr drive"],
            currency="INR", language="Hindi/English", timezone="UTC+5:30"),

        "MAR": _dest(DestinationType.CULTURAL, "Marrakech", "Morocco",
            best_areas=["Medina", "Gueliz", "Kasbah", "Palmeraie"],
            local_cuisine=["tagine", "couscous", "pastilla", "mint tea", "msemen"],
            weather={"summer": "Extreme heat, 35-45C", "winter": "Mild, 8-18C, ideal",
                     "spring": "Warm, 18-28C", "autumn": "Warm, 20-30C"},
            tips=["Haggle in the souks - it's expected and part of the culture",
                  "Riad hotels in the Medina for authentic experience",
                  "Atlas Mountains day trip is spectacular", "Jemaa el-Fnaa square comes alive at sunset"],
            currency="MAD", language="Arabic/French/Berber", timezone="UTC+1"),

        # =============================================
        # ADVENTURE / NATURE
        # =============================================
        "KEF": _dest(DestinationType.ADVENTURE, "Reykjavik", "Iceland",
            best_areas=["Reykjavik 101 (city centre)", "Laugavegur area", "Golden Circle (day trip)"],
            local_cuisine=["plokkfiskur", "skyr", "lamb soup", "hot dogs", "fermented shark (if you dare)"],
            weather={"summer": "Cool, 10-15C, 24hr daylight", "winter": "Cold, -3 to 3C, Northern Lights season",
                     "spring": "Cold, 2-8C, puffins arriving", "autumn": "Cool, 2-8C, aurora season starts"},
            seasonal_highlights={"winter": "Northern Lights (Oct-Mar)", "summer": "Midnight sun, whale watching, hiking"},
            tips=["Golden Circle day trip is a must (Gullfoss, Geysir, Thingvellir)",
                  "Iceland is expensive - budget 50-80 EUR/day for food",
                  "Blue Lagoon: book weeks in advance", "Rent a 4WD if going beyond Ring Road"],
            currency="ISK", language="Icelandic", timezone="UTC+0"),

        "TRO": _dest(DestinationType.NATURE, "Tromso", "Norway",
            best_areas=["City centre", "Kvaloya island"],
            local_cuisine=["king crab", "stockfish", "reindeer stew", "cloudberries"],
            weather={"summer": "Cool, 8-15C, midnight sun (May-Jul)", "winter": "Very cold, -5 to -1C, polar night (Nov-Jan)"},
            seasonal_highlights={"winter": "Best Northern Lights viewing in Europe, dog sledding",
                                 "summer": "Midnight sun, whale watching, hiking"},
            tips=["Northern Lights: Oct-Mar, best chances clear nights away from city",
                  "Polar night (Nov 21-Jan 21): sun doesn't rise but beautiful blue twilight",
                  "Arctic Cathedral is striking", "Whale watching tours (Nov-Jan)"],
            currency="NOK", language="Norwegian", timezone="UTC+1"),

        "BGO": _dest(DestinationType.NATURE, "Bergen", "Norway",
            best_areas=["Bryggen", "Nordnes", "Sandviken"],
            local_cuisine=["fresh fish", "fish soup", "Bergen fish cakes", "brown cheese"],
            weather={"summer": "Mild, 14-20C, it rains a lot", "winter": "Cold, 0-5C, it rains even more",
                     "spring": "Cool, 5-14C", "autumn": "Cool, 5-12C"},
            tips=["Bergen gets 240 rainy days/year - bring a rain jacket",
                  "Floibanen funicular to Mount Floyen for views", "Bryggen wharf is UNESCO-listed",
                  "Gateway to the fjords - Norway in a Nutshell tour"],
            currency="NOK", language="Norwegian", timezone="UTC+1"),

        "AKL": _dest(DestinationType.ADVENTURE, "Auckland", "New Zealand",
            best_areas=["Ponsonby", "Viaduct Harbour", "Mission Bay", "Devonport"],
            local_cuisine=["lamb", "pavlova", "hangi", "flat white coffee", "green-lipped mussels"],
            weather={"summer": "Warm, 20-26C (Dec-Feb)", "winter": "Mild, 8-14C (Jun-Aug)",
                     "spring": "Mild, 12-18C", "autumn": "Mild, 14-20C"},
            tips=["Seasons are reversed from Europe", "Waiheke Island ferry for wine tasting day trip",
                  "Rangitoto Island for volcanic hiking", "Campervan rental for South Island road trip"],
            currency="NZD", language="English/Maori", timezone="UTC+12"),

        "CPT": _dest(DestinationType.ADVENTURE, "Cape Town", "South Africa",
            best_areas=["City Bowl", "Camps Bay", "Woodstock", "Sea Point"],
            local_cuisine=["braai (BBQ)", "bobotie", "biltong", "Cape Malay curry", "South African wine"],
            weather={"summer": "Warm, 22-30C (Dec-Feb)", "winter": "Cool, 8-16C (Jun-Aug), rainy",
                     "spring": "Mild, 14-22C", "autumn": "Mild, 14-24C"},
            tips=["Table Mountain: go on a clear day, cable car or hike up", "Cape Peninsula day trip: penguins at Boulders Beach",
                  "Winelands (Stellenbosch/Franschhoek) are 45 min away", "Uber is safe and cheap in Cape Town"],
            currency="ZAR", language="English/Afrikaans/Xhosa", timezone="UTC+2"),

        "RVN": _dest(DestinationType.NATURE, "Rovaniemi", "Finland",
            best_areas=["City centre", "Santa Claus Village (8km north)", "Ounasvaara"],
            local_cuisine=["reindeer steak", "salmon soup", "cloudberry jam", "Finnish rye bread"],
            weather={"winter": "Extremely cold, -15 to -5C, snow guaranteed, polar night",
                     "summer": "Mild, 12-22C, midnight sun"},
            seasonal_highlights={"winter": "Santa Claus Village, Northern Lights, husky/reindeer safaris",
                                 "summer": "Midnight sun, river rafting, hiking"},
            tips=["Arctic Circle runs through Santa Claus Village",
                  "Glass igloos for Northern Lights viewing (book months ahead)",
                  "Dress in layers - it's seriously cold Dec-Feb"],
            currency="EUR", language="Finnish", timezone="UTC+2"),

        # =============================================
        # ADDITIONAL AIRPORTS (basic profiles)
        # =============================================
        "MMX": _dest(DestinationType.CITY_BREAK, "Malmo", "Sweden",
            best_areas=["Mollevangen", "Vastra Hamnen", "Lilla Torg"],
            local_cuisine=["falafel (Malmo is Sweden's falafel capital)", "smorgasbord", "Swedish fika"],
            tips=["Oresund Bridge to Copenhagen: 35 min by train", "Turning Torso is Scandinavia's tallest building"],
            currency="SEK", language="Swedish", timezone="UTC+1"),

        "NRT": _dest(DestinationType.CULTURAL, "Tokyo Narita", "Japan",
            best_areas=["Shinjuku", "Shibuya", "Asakusa", "Ginza"],
            local_cuisine=["sushi", "ramen", "tonkatsu", "tempura", "matcha"],
            weather={"summer": "Hot and humid, 28-34C", "winter": "Cool, 2-10C, dry and sunny",
                     "spring": "Mild, 12-22C, cherry blossoms", "autumn": "Mild, 14-24C, fall colours"},
            tips=["Narita Express to Tokyo: 60 min", "Japan Rail Pass for bullet trains",
                  "Cherry blossom season (late Mar-early Apr) is magical but crowded"],
            currency="JPY", language="Japanese", timezone="UTC+9"),

        "DOH": _dest(DestinationType.BUSINESS_HUB, "Doha", "Qatar",
            best_areas=["The Pearl", "Souq Waqif", "West Bay"],
            local_cuisine=["machbous", "harees", "karak tea", "kunafa"],
            weather={"summer": "Extreme heat, 38-48C", "winter": "Pleasant, 15-25C"},
            tips=["Visit Oct-Apr for tolerable weather", "Souq Waqif is atmospheric in the evening"],
            currency="QAR", language="Arabic/English", timezone="UTC+3"),

        "ZUR": _dest(DestinationType.BUSINESS_HUB, "Zurich", "Switzerland",
            best_areas=["Niederdorf", "Zurich West", "Seefeld"],
            local_cuisine=["fondue", "zurcher geschnetzeltes", "rosti", "Swiss chocolate"],
            tips=["Zurich is extremely expensive - even by Nordic standards", "Lake Zurich swimming in summer"],
            currency="CHF", language="German", timezone="UTC+1"),
    }

    @classmethod
    def classify(cls, airport_code: str) -> Optional[DestinationType]:
        """
        Classify a destination by airport code

        Args:
            airport_code: 3-letter IATA airport code

        Returns:
            DestinationType or None if unknown
        """
        airport_code = airport_code.upper()
        dest_info = cls.DESTINATIONS.get(airport_code)

        if dest_info:
            return dest_info["type"]

        return None

    @classmethod
    def get_destination_info(cls, airport_code: str) -> Optional[dict]:
        """
        Get full destination information

        Args:
            airport_code: 3-letter IATA airport code

        Returns:
            Dictionary with type, name, country or None
        """
        airport_code = airport_code.upper()
        return cls.DESTINATIONS.get(airport_code)

    @classmethod
    def get_contextual_hints(cls, destination_type: DestinationType) -> dict:
        """
        Get ancillary recommendation hints for destination type

        Args:
            destination_type: Type of destination

        Returns:
            Dictionary with recommended ancillaries and reasoning
        """

        hints = {
            DestinationType.BEACH: {
                "high_priority": ["checked_baggage", "travel_insurance", "car_rental"],
                "medium_priority": ["seat_selection", "airport_transfer"],
                "reasoning": "Beach destinations typically require more luggage (beach gear, clothes), benefit from car mobility, and have higher insurance value for weather-dependent trips"
            },
            DestinationType.SKI: {
                "high_priority": ["sports_equipment", "checked_baggage", "travel_insurance"],
                "medium_priority": ["car_rental", "seat_selection"],
                "reasoning": "Ski trips require specialized equipment transport, extra baggage for gear, and comprehensive insurance for sports activities"
            },
            DestinationType.CITY_BREAK: {
                "high_priority": ["fast_track_security", "lounge_access", "airport_transfer"],
                "medium_priority": ["seat_selection", "wifi"],
                "reasoning": "City breaks benefit from time-saving services, comfortable airport experience, and convenient transfers to city center"
            },
            DestinationType.BUSINESS_HUB: {
                "high_priority": ["lounge_access", "fast_track_security", "wifi", "priority_boarding"],
                "medium_priority": ["seat_selection", "meal_upgrade"],
                "reasoning": "Business travelers value time efficiency, productivity (WiFi), and comfort for potentially multiple trips"
            },
            DestinationType.ADVENTURE: {
                "high_priority": ["travel_insurance", "checked_baggage", "sports_equipment"],
                "medium_priority": ["car_rental", "seat_selection"],
                "reasoning": "Adventure trips require comprehensive insurance, room for activity gear, and flexible transport options"
            },
            DestinationType.CULTURAL: {
                "high_priority": ["travel_insurance", "airport_transfer"],
                "medium_priority": ["lounge_access", "seat_selection"],
                "reasoning": "Cultural trips benefit from travel protection and guided transfers to navigate unfamiliar cities"
            },
            DestinationType.NATURE: {
                "high_priority": ["car_rental", "travel_insurance", "checked_baggage"],
                "medium_priority": ["sports_equipment", "seat_selection"],
                "reasoning": "Nature destinations often require car access to remote areas, weather protection, and outdoor gear"
            },
        }

        return hints.get(destination_type, {})