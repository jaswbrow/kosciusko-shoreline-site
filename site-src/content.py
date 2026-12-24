"""Page content for CedarTide. Edit text here, then run: python3 build.py"""

DOMAIN = "https://kosciuskoshoreline.com"
PHONE_DISPLAY = "(574) 395-7859"   # CHANGE to your tracking number
PHONE_TEL = "+15743957859"         # CHANGE (E.164)
BRAND = "CedarTide"

# Form dropdown values must match the keys in Code.gs.
FORM_SERVICES = {
    "summer": [("seawall", "Seawall Reface / Repair"), ("pier-dock", "New Pier / Dock"),
               ("boat-lift", "Boat Lift Service"), ("rip-rap", "Rip-Rap / Gravel Beach")],
    "winter": [("spring-prebook", "Spring Pier / Seawall Pre-Book"), ("home-watch", "Winter Home Watch"),
               ("winterization", "Boat Winterization / Storage"), ("snow-removal", "Snow Removal")],
    "year":   [("open-close", "Lake House Opening / Closing"), ("septic", "Sewer Hookup / Septic"),
               ("rental-cleaning", "Vacation Rental Cleaning"), ("hot-tub", "Hot Tub Service"), ("pest-control", "Pest Control")],
}

LAKE_OPTIONS = [("lake-wawasee", "Lake Wawasee"), ("syracuse-lake", "Syracuse Lake"),
                ("tippecanoe-lake", "Tippecanoe Lake"), ("webster-lake", "Webster Lake"),
                ("chapman-lake", "Chapman Lake"), ("winona-lake", "Winona Lake"),
                ("dewart-lake", "Dewart Lake"), ("barbee-lakes", "Barbee Lakes chain"),
                ("james-lake", "James Lake"), ("oswego-lake", "Oswego Lake"),
                ("pike-lake", "Pike Lake"), ("center-lake", "Center Lake"),
                ("other-kosciusko", "Other")]

# ---------------------------------------------------------------- SERVICES
# Order here is the order in every menu. "group" sets the column on lake pages:
# lead = shoreline work, care = opening/closing/checks, more = offered but not promoted.
# Price ranges are PLANNING PLACEHOLDERS. Confirm with partners before launch.
SERVICES = [
    {
        "slug": "seawall-repair", "group": "lead",
        "form_service": "seawall",
        "season": "summer",
        "nav": "Seawall repair",
        "title": "Seawall Refacing, Repair & Rebuilds in Kosciusko County, IN",
        "h1": "Seawall refacing, repair and rebuilds on Kosciusko County lakes",
        "meta": "Cracked, leaning or worn-out seawall on a Kosciusko County lake? Concrete and glacial stone refacing, new walls, rip-rap and pea gravel beaches. One local contractor per request.",
        "intro": "An old wall doesn't always have to come out. Many can be refaced with new concrete or glacial stone along the lake side. Send us a few photos and one local seawall crew will call you with a ballpark, then walk the wall to see whether a reface, a repair or a rebuild makes sense.",
        "offseason_note": "Winter is the best time to get on a seawall contractor's spring list. DNR review takes time, so requests sent now get first pick of dates after ice-out.",
        "includes": [
            ("Concrete refacing", "A new concrete face on the lake side of an old wall, often with a new cap or walkway."),
            ("Glacial stone refacing and rip-rap", "Rounded stone set against a worn wall, or stone armoring along the shore where DNR allows it."),
            ("New and replacement walls", "Vinyl, steel or concrete, for walls too far gone to reface."),
            ("Pea gravel beaches", "A gravel swimming area at the shoreline. Plan on a DNR permit."),
            ("Leaning walls and washouts", "Tiebacks, backfill and the sinkholes in the yard behind the wall."),
            ("Crack and cap repair", "Small fixes before they become a rebuild."),
        ],
        "costs": [
            ("Repair or refacing", "$6,000–$15,000"),
            ("Full rebuild", "$15,000–$30,000+"),
            ("Glacial stone / rip-rap", "$3,000–$20,000"),
            ("Pea gravel beach", "Quoted per site"),
        ],
        "cost_note": "Price depends on frontage, water depth, access for equipment, and what DNR requires.",
        "faqs": [
            ("Can my old seawall be refaced instead of replaced?",
             "Often, if the wall is still standing sound behind the damage. A wall that is leaning badly or washing out behind may need to be rebuilt. The contractor can tell you once they see it."),
            ("Does a glacial stone reface need a DNR permit?",
             "Not always. Indiana has a general license for glacial stone refacing. It covers stone placed against a lawful seawall, using only glacial stone, reaching no more than four feet into the lake, along with other conditions. If the job meets all of them, no application is needed. Ask your contractor to confirm before work starts."),
            ("Do I need a DNR permit to fix my seawall?",
             "Usually. Kosciusko County's big lakes are public freshwater lakes under Indiana's Lakes Preservation Act, so most seawall replacements and new stone work need a DNR permit or must fit a general license. Your contractor normally handles the application. We do not file permits or give legal advice."),
            ("How long does a seawall replacement take?",
             "The work itself is often a few days to two weeks. The wait is for the crew's schedule and DNR review, which is why winter is the time to start."),
            ("Can you just give me a price over the phone?",
             "Photos get you a ballpark. A firm price needs the contractor to see the wall, the water depth and the access to your lot."),
        ],
    },
    {
        "slug": "piers-docks-boat-lifts", "group": "lead",
        "form_service": "pier-dock",
        "season": "summer",
        "nav": "Piers, docks & boat lifts",
        "title": "New Piers, Docks & Boat Lifts in Kosciusko County, IN",
        "h1": "New piers, docks and boat lifts for Kosciusko County lakes",
        "meta": "New aluminum piers, wood-to-aluminum conversions and hydraulic boat lifts on Kosciusko County lakes. One local marine pro per request. Seasonal install by availability.",
        "intro": "A new aluminum pier, a wood-to-aluminum conversion, or a hydraulic lift that actually fits your water depth. Tell us what you have and what you want, and one local marine crew calls you back. Need seasonal put-in or take-out? Ask early, because space is limited and crews often put their own customers first.",
        "offseason_note": "Order a new pier or lift over the winter and you have the best shot at having it in after ice-out. Crews book spring work months ahead.",
        "includes": [
            ("New piers and conversions", "Wood-to-aluminum conversions, new layouts and roll-in systems."),
            ("Hydraulic and electric boat lifts", "New lifts sized to your boat and your water depth."),
            ("Lift and canopy service", "Leaks, cables, motors and torn canopy covers."),
            ("Seasonal put-in and take-out", "Ask early, space is limited. We can't promise a crew will have room for a pier they didn't sell."),
        ],
        "costs": [
            ("New aluminum pier", "$5,000–$15,000"),
            ("New hydraulic boat lift", "$6,000–$12,000+"),
            ("Seasonal put-in or take-out", "$500–$2,000"),
        ],
        "cost_note": "Price depends on pier length, water depth, bottom type and the boat you are lifting.",
        "faqs": [
            ("Do I need a permit for a pier?",
             "Many seasonal piers on Indiana public lakes are exempt if they meet size and use rules, but permanent structures and unusual layouts may not be. Your provider can tell you what applies to your lot."),
            ("Can you find someone to put my existing pier in and out?",
             "Sometimes. Many crews save their seasonal list for people who bought a pier or lift from them. Send your request over the winter and tell us who installed it last. If no one has room, we would rather tell you than leave you waiting."),
            ("When should I order a new pier or lift for spring?",
             "As early as you can. Local crews fill their spring schedule over the winter."),
        ],
    },
    {
        "slug": "lake-house-opening-closing", "group": "care",
        "form_service": "open-close",
        "season": "year",
        "nav": "Lake house opening & closing",
        "title": "Lake House Opening, Closing & Winter Checks | Kosciusko County, IN",
        "h1": "Lake house closing, winter checks and spring opening",
        "meta": "Spring opening and fall closing for second homes on Wawasee, Tippecanoe, Webster, Dewart, Barbee and other Kosciusko County lakes: water on and off, plumbing blowout, winter checks. One local pro per request.",
        "intro": "Shutting a lake house down right in the fall is what keeps the pipes from splitting in February. Opening it right in spring means the water runs, the fridge is cold and the furniture is out when you pull in. Book them as one package with winter checks in between, or just the part you need. Tell us your dates and one local caretaker or plumber calls you back.",
        "offseason_note": "Closing dates fill in October and opening dates fill in April. Book now to get the weekend you want.",
        "includes": [
            ("Fall closing", "Water off, lines blown out or drained, antifreeze in traps, water heater and appliances shut down."),
            ("Spring opening", "Water back on, leak check, water heater lit, appliances and HVAC started."),
            ("Winter checks in between", "Scheduled and after-storm walk-throughs with photos while the house sits empty."),
            ("Outdoor shutdown and setup", "Hoses, sprinklers, patio furniture, grills and kayaks put away or set back out."),
            ("Arrival-ready touches", "Heat or AC set, lights on, a quick clean and a stocked fridge if you ask."),
        ],
        "costs": [
            ("Fall closing (typical lake home)", "$200–$600"),
            ("Spring opening", "$200–$500"),
            ("Close + winter checks + open", "Quoted per home"),
        ],
        "cost_note": "Price depends on the size of the house, the plumbing (well, sewer or septic), and how much outdoor setup you want.",
        "faqs": [
            ("When should I close my lake house in northern Indiana?",
             "Before the first hard freeze, which is often in late October or November. If you still come up on winter weekends, ask about a partial close with heat left on and a home-watch plan."),
            ("Do I need a plumber to winterize the house?",
             "Not always, but you need someone who knows how to drain and blow out the lines on your system. Ask the provider how they handle your type of plumbing before you book."),
            ("Can the same person check on the house over the winter?",
             "Often, yes. Many caretakers who close homes also offer home watch. Say so in your notes and we will look for one person who does both."),
        ],
    },
    {
        "slug": "winter-home-watch", "group": "care",
        "form_service": "home-watch",
        "season": "winter",
        "nav": "Winter home watch",
        "title": "Winter Home Watch for Vacant Lake Homes | Kosciusko County, IN",
        "h1": "Someone checking the lake house after every freeze",
        "meta": "Scheduled and after-storm checks for vacant lake homes in Kosciusko County: heat, power, pipes, roof and doors. Matched with one local home-watch provider.",
        "intro": "A furnace that quits in January can mean burst pipes for weeks before anyone notices. A local home-watch provider checks the house on a schedule and after storms, and sends you photos. Ask for fall closing and spring opening in the same request, so one person knows the house all year.",
        "offseason_note": "Most home-watch plans run October through March. Sign up before you close the house for the season.",
        "includes": [
            ("Scheduled walk-throughs", "Heat, power, water and signs of leaks or pests."),
            ("After-storm checks", "Visits after ice storms, outages and hard freezes."),
            ("Photo reports", "Pictures and notes sent after each visit."),
            ("Arrival prep", "Thermostat up and water on before you arrive."),
        ],
        "costs": [
            ("Monthly check plan", "$75–$200 / month"),
            ("Closing + winter checks + opening", "Quoted per home"),
        ],
        "cost_note": "Price depends on visit frequency and what the provider checks.",
        "faqs": [
            ("How often should a vacant lake house be checked?",
             "Many insurers expect regular checks while a home is vacant. Ask your insurance agent what your policy requires, then pick a plan that matches it."),
            ("Is home watch the same as a security system?",
             "No. A person walks through and sees what sensors miss, like a slow leak or a frozen line. Many owners use both."),
        ],
    },
    {
        "slug": "lake-home-maintenance", "group": "more",
        "form_service": "septic",
        "season": "year",
        "nav": "Sewer hookup & septic",
        "title": "Sewer Hookup, Septic Tank Closing & Pumping | Kosciusko County, IN",
        "h1": "Sewer hookups and septic tank closing for lake homes",
        "meta": "Connecting your lake home to the new sewer? Sewer line hookup, old septic tank pumping and closing, plus hot tub and pest service in Kosciusko County. One local pro per request.",
        "intro": "When the sewer reaches your lake, someone still has to run the line from your house and close the old septic tank. Tell us where you are in the process and one local contractor calls you back. Still on septic? We take pumping and inspection requests too.",
        "offseason_note": "East Webster: about 230 properties are in the new sewer area, and connection notices could go out around May or June 2027. That date can move, so check with the Tippecanoe and Chapman Regional Sewer District. Wait for your notice before any digging starts.",
        "includes": [
            ("Sewer line hookup", "The line from your house to the district's connection point, installed to the district's rules."),
            ("Septic tank closing", "The old tank emptied by a licensed hauler, then closed out the way the district requires."),
            ("Septic pumping and inspection", "Routine pumping, inspections for a sale, and riser installs, for homes not on sewer."),
            ("Pest control", "Mice, spiders, wasps and boxelder bugs, with plans timed to your open and close dates."),
            ("Hot tub service", "Spring start-up, fall winterizing, water care and repairs."),
        ],
        "costs": [
            ("Sewer hookup", "Quoted per home"),
            ("Septic pumping", "$300–$600"),
            ("Hot tub start-up or winterize", "$150–$350"),
            ("Pest control plan", "$40–$80 / visit"),
        ],
        "cost_note": "Hookup price depends on the distance to the connection point, your yard, and what is in the way. Pumping depends on tank size and access.",
        "faqs": [
            ("Who can do my sewer hookup?",
             "The sewer district sets the rules. In the Tippecanoe and Chapman district's 2024 guidelines, the owner can do the work or hire a contractor, and the contractor must carry insurance and a bond. The district also keeps its own contractor list. Compare that list with anyone we match you with."),
            ("What happens to my old septic tank?",
             "Under those same guidelines, a licensed hauler has to empty it and it has to be properly abandoned. Ask your contractor whether that is included in the price."),
            ("Is my lake home on sewer or septic?",
             "Many homes around the bigger lakes are on a regional sewer system, but plenty of cottages and homes on smaller lakes still use septic. Your property tax bill or the county health department can tell you."),
            ("Should I winterize a hot tub I don't use in winter?",
             "Yes, if the power or heat could go off while you're away. A frozen tub can crack its plumbing and pump."),
        ],
    },
    {
        "slug": "winterization-shrink-wrap-storage", "group": "more",
        "form_service": "winterization",
        "season": "winter",
        "nav": "Winterization & storage",
        "title": "Boat Winterization, Shrink-Wrap & Storage | Kosciusko County, IN",
        "h1": "Boat winterization, shrink-wrap and storage near your lake",
        "meta": "Engine winterizing, shrink-wrap and heated or cold boat storage for Lake Wawasee, Tippecanoe, Webster and nearby lakes. Matched with one local marine pro.",
        "intro": "Freeze damage to an engine block costs far more than winterizing it. One local marine pro will winterize your boat, wrap it tight or move it into storage, and have it ready for spring.",
        "offseason_note": "Winterization slots fill from mid-September through October. Book now to get picked up before the first hard freeze.",
        "includes": [
            ("Engine and system winterizing", "Fogging, fuel stabilizer, draining and antifreeze where needed."),
            ("Shrink-wrap", "Tight, vented wrap that sheds snow and keeps critters out."),
            ("Heated and cold storage", "Indoor heated, cold-barn and outdoor storage close to the lake."),
            ("Pick-up and spring delivery", "Haul-out from your lift and back in the water in spring."),
        ],
        "costs": [
            ("Winterize + shrink-wrap", "$300–$1,500"),
            ("Storage (per foot, per season)", "Varies by heated vs. cold"),
        ],
        "cost_note": "Price depends on boat length, engine type and whether you need pick-up.",
        "faqs": [
            ("When should I winterize my boat in northern Indiana?",
             "Before the first hard freeze, which is often in October. Booking in September gets you the best choice of dates."),
            ("Is heated storage worth it?",
             "It costs more, but it is easier on interiors and lets spring service start earlier. Your provider can price both."),
        ],
    },
    {
        "slug": "lakefront-snow-removal", "group": "more",
        "form_service": "snow-removal",
        "season": "winter",
        "nav": "Snow removal",
        "title": "Lakefront Snow Removal for Lake Homes | Kosciusko County, IN",
        "h1": "Arrival-ready snow removal for your lake house",
        "meta": "Driveway and walkway plowing for weekend and seasonal lake homes on Wawasee, Syracuse, Tippecanoe, Webster, Chapman and Winona. Matched with one local snow provider.",
        "intro": "Pull in Friday night to a cleared drive and walk instead of shoveling in the dark. Tell us your arrival days and one local provider sets you up for per-push or seasonal service. Many owners pair it with home watch so one person checks the house and clears the drive.",
        "offseason_note": "Snow providers set their routes in the fall. Get on a route before the first snow so you are not waiting behind year-round customers.",
        "includes": [
            ("Driveway plowing", "Per-push or seasonal contracts."),
            ("Walks, steps and decks", "Hand clearing where the plow can't reach."),
            ("Arrival-ready clearing", "Plowed before you drive up for the weekend."),
            ("Salt and ice treatment", "On request for steep drives and steps."),
        ],
        "costs": [
            ("Per push (typical lake lot)", "$60–$150"),
            ("Seasonal contract", "Quoted per property"),
        ],
        "cost_note": "Price depends on drive length, slope and how much hand work is needed.",
        "faqs": [
            ("Can someone clear snow before I drive up for the weekend?",
             "Yes. Put your usual arrival day in the notes and you will be matched with a provider who offers arrival-ready clearing."),
            ("Do I need to be there?",
             "No. Most lake homeowners are away during the week. Your provider will confirm access and gate codes with you."),
        ],
    },
    {
        "slug": "vacation-rental-cleaning", "group": "more",
        "form_service": "rental-cleaning",
        "season": "year",
        "nav": "Vacation rental cleaning",
        "title": "Vacation Rental & Lake House Cleaning | Kosciusko County, IN",
        "h1": "Turnover cleaning for lake rentals and second homes",
        "meta": "Airbnb and VRBO turnover cleaning, linens and restocking for lake homes on Wawasee, Syracuse, Tippecanoe, Webster and other Kosciusko County lakes. Matched with one local cleaner.",
        "intro": "A Saturday checkout and a Saturday check-in leave a few hours to get the house guest-ready. Tell us your calendar and one local cleaner who handles lake rentals sets up a turnover routine with you.",
        "offseason_note": "Summer weekends book up early with local cleaners. Lock in your turnover schedule before Memorial Day.",
        "includes": [
            ("Turnover cleaning", "Full clean between guests, with photos when it's done."),
            ("Linens and laundry", "Beds made, towels swapped, laundry done on site or taken out."),
            ("Restocking", "Paper goods, soap, coffee and the small things guests notice."),
            ("Owner arrival cleans", "Deep clean before you come up, or after a busy holiday week."),
        ],
        "costs": [
            ("Turnover clean (3–4 bedroom)", "$150–$350"),
            ("Deep clean / season start", "$300–$700"),
        ],
        "cost_note": "Price depends on bedrooms, bathrooms, laundry and how tight the turnover window is.",
        "faqs": [
            ("Can a cleaner work off my Airbnb or VRBO calendar?",
             "Many do. Tell the cleaner how you manage bookings and they will tell you how they schedule."),
            ("Do you manage my rental?",
             "No. We only connect you with an independent cleaner. Bookings, guests and rental rules stay with you or your manager."),
        ],
    },
]

# ---------------------------------------------------------------- LAKES
LAKES = [
    {
        "slug": "lake-wawasee", "form_lake": "lake-wawasee", "name": "Lake Wawasee", "short": "Wawasee",
        "towns": "Syracuse and the Wawasee shoreline",
        "intro": "Lake Wawasee is the largest natural lake entirely within Indiana. Its long, busy shoreline means heavy boat traffic in summer, lots of steel and stone seawalls, and a lot of homes that sit empty in winter.",
        "notes": [
            "Wave action from summer traffic is hard on older seawalls. Photograph the whole run of wall, not just the bad spot.",
            "Shrink-wrap and storage fill early because so many boats come off the lake in the same few weeks.",
            "Channels and lagoons can limit barge access. Mention it if you are on a channel.",
        ],
    },
    {
        "slug": "syracuse-lake", "form_lake": "syracuse-lake", "name": "Syracuse Lake", "short": "Syracuse",
        "towns": "the town of Syracuse",
        "intro": "Syracuse Lake sits right next to the town of Syracuse and connects to Lake Wawasee. Many of the same marine crews work both lakes, and lots of homes are close to town for quick snow and home-watch visits.",
        "notes": [
            "Because it connects to Wawasee, crews can often schedule your job alongside work on the bigger lake.",
            "In-town lots often have tight access. Note driveway width and any overhead lines.",
        ],
    },
    {
        "slug": "tippecanoe-lake", "form_lake": "tippecanoe-lake", "name": "Tippecanoe Lake", "short": "Tippecanoe",
        "towns": "Leesburg and North Webster",
        "intro": "Tippecanoe Lake is the deepest natural lake in Indiana. Deep water close to shore changes how piers and lifts are built, so you want a crew that has worked this lake before.",
        "notes": [
            "Water depth at the end of your pier matters for lift choice. Include it in your notes if you know it.",
            "If you are on a connected lake in the Tippecanoe chain rather than the main lake, say so, so we route you to the right crew.",
        ],
    },
    {
        "slug": "webster-lake", "form_lake": "webster-lake", "name": "Webster Lake", "short": "Webster",
        "towns": "North Webster",
        "intro": "Webster Lake is home to North Webster and its summer Mermaid Festival. Lots of seasonal piers go in each spring, and many cottages are closed up all winter.",
        "notes": [
            "East Webster is getting sewer. Connection notices could go out around May or June 2027, and homes that connect also have to close the old septic tank.",
            "Spring pier schedules fill early. Order a new pier or lift over the winter.",
            "Older cottages are prone to frozen lines. Home watch is worth it if the heat stays on low.",
        ],
    },
    {
        "slug": "chapman-lake", "form_lake": "chapman-lake", "name": "Chapman Lake", "short": "Chapman",
        "towns": "the Warsaw area",
        "intro": "Chapman Lake is really two lakes, Big Chapman and Little Chapman, near Warsaw. It is quieter than the big lakes, with a mix of year-round homes and weekend cottages.",
        "notes": [
            "Tell us whether you are on Big or Little Chapman so the crew knows how to reach you.",
            "Being close to Warsaw usually means faster snow and home-watch response.",
        ],
    },
    {
        "slug": "winona-lake", "form_lake": "winona-lake", "name": "Winona Lake", "short": "Winona",
        "towns": "the town of Winona Lake, next to Warsaw",
        "intro": "Winona Lake borders the town of Winona Lake and Warsaw, so it has more year-round homes than most lakes in the county. That means steady demand for seawall upkeep in summer and reliable snow clearing in winter.",
        "notes": [
            "Many homes here are lived in year-round. Snow providers can often fit you into an existing route.",
            "Public parks and trails along the shore can affect equipment access. Mention them if they border your lot.",
        ],
    },
    {
        "slug": "dewart-lake", "form_lake": "dewart-lake", "name": "Dewart Lake", "short": "Dewart",
        "towns": "south of Syracuse",
        "intro": "Dewart Lake is a 551-acre natural lake about three miles south of Syracuse. Nearly the whole shoreline is homes, so it has the same needs as the big lakes without the summer crowds: seawall upkeep, pier and lift work, and someone checking the cottage in winter.",
        "notes": [
            "Dewart is deep in spots (over 80 feet), so tell the pier or lift crew your water depth if you know it.",
            "Many Syracuse-area crews cover Dewart along with Wawasee. Mention Dewart so we route you to one who does.",
        ],
    },
    {
        "slug": "barbee-lakes", "form_lake": "barbee-lakes", "name": "Barbee Lakes chain", "short": "Barbee",
        "towns": "between Warsaw and North Webster, off SR 13",
        "intro": "The Barbee chain links Big Barbee, Little Barbee, Sechrist, Kuhn, Banning, Irish, Sawmill and smaller lakes, with roughly 2,300 homes along the shore. Lots of cottages, lots of channels and plenty of weekenders.",
        "notes": [
            "Tell us which lake in the chain you are on. Channels and narrow lots change what equipment can get in.",
            "Older cottages here are prone to frozen lines. A proper fall closing or home watch is worth it.",
        ],
    },
    {
        "slug": "james-lake", "form_lake": "james-lake", "name": "James Lake", "short": "James",
        "towns": "North Webster and the Tippecanoe chain",
        "intro": "James Lake is a 278-acre lake on the Tippecanoe chain, where the Tippecanoe River comes in before it flows into Lake Tippecanoe. It is deep (over 60 feet), quieter than the main lake, and served by many of the same marine crews.",
        "notes": [
            "Crews who work Tippecanoe usually cover James too. Mention James so they plan the right access.",
            "Deep water near shore affects pier and lift choices. Include your depth if you know it.",
        ],
    },
    {
        "slug": "oswego-lake", "form_lake": "oswego-lake", "name": "Oswego Lake", "short": "Oswego",
        "towns": "Leesburg and the Tippecanoe chain",
        "intro": "Oswego Lake is a 78-acre lake at the downstream end of the Tippecanoe chain, where water leaves Lake Tippecanoe and heads south as the Tippecanoe River. It is small and connected, so most jobs get scheduled alongside work on Tippy.",
        "notes": [
            "Say Oswego, not just Tippecanoe, so the crew knows where to launch.",
            "Moving water at the outlet can be hard on seawalls and piers. Send a photo of the whole frontage.",
        ],
    },
    {
        "slug": "pike-lake", "form_lake": "pike-lake", "name": "Pike Lake", "short": "Pike",
        "towns": "the north side of Warsaw",
        "intro": "Pike Lake is a 228-acre lake on the north side of Warsaw, with year-round homes, channel lots and a public beach and boat ramp. Being in town means quick response for snow, cleaning and home service calls.",
        "notes": [
            "Many homes here are on channels. Mention it if you are, since it affects barge access for seawall and pier work.",
            "In-town lots often have tight access. Note driveway width and any overhead lines.",
        ],
    },
    {
        "slug": "center-lake", "form_lake": "center-lake", "name": "Center Lake", "short": "Center",
        "towns": "downtown Warsaw",
        "intro": "Center Lake is a 120-acre spring-fed lake a short walk from downtown Warsaw, with Central Park and its beach on the shore. Most private frontage is year-round homes, so routine home services are as common as shoreline work.",
        "notes": [
            "Public park land along part of the shore can limit equipment access. Mention it if it borders your lot.",
            "City location means providers can usually fit you into an existing route.",
        ],
    },
]
