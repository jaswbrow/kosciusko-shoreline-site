"""Page content for Kosciusko Shoreline Pros. Edit text here, then run: python3 build.py"""

DOMAIN = "https://kosciuskoshoreline.com"
PHONE_DISPLAY = "(574) 395-7859"   # CHANGE to your tracking number
PHONE_TEL = "+15743957859"         # CHANGE (E.164)
BRAND = "Kosciusko Shoreline Pros"

# Form dropdown values must match the keys in Code.gs.
FORM_SERVICES = {
    "summer": [("seawall", "Seawall Repair"), ("pier-dock", "Pier / Dock Install"),
               ("boat-lift", "Boat Lift Service"), ("rip-rap", "Rip-Rap / Erosion")],
    "winter": [("winterization", "Boat Winterization / Storage"), ("snow-removal", "Snow Removal"),
               ("home-watch", "Winter Home Watch"), ("spring-prebook", "Spring Pier / Seawall Pre-Book")],
}

LAKE_OPTIONS = [("lake-wawasee", "Lake Wawasee"), ("syracuse-lake", "Syracuse Lake"),
                ("tippecanoe-lake", "Tippecanoe Lake"), ("webster-lake", "Webster Lake"),
                ("chapman-lake", "Chapman Lake"), ("winona-lake", "Winona Lake"),
                ("other-kosciusko", "Other")]

# ---------------------------------------------------------------- SERVICES
# Price ranges are PLANNING PLACEHOLDERS. Confirm with partners before launch.
SERVICES = [
    {
        "slug": "seawall-repair",
        "form_service": "seawall",
        "season": "summer",
        "nav": "Seawall repair",
        "title": "Seawall Repair & Rebuilds in Kosciusko County, IN",
        "h1": "Seawall repair and rebuilds on Kosciusko County lakes",
        "meta": "Leaning, cracked or failing seawall on Wawasee, Syracuse, Tippecanoe, Webster, Chapman or Winona? Get matched with one vetted local seawall contractor. Free photo estimate.",
        "intro": "Ice heave, wave action and old tiebacks take a toll on every wall in the county. Send us a few photos and one local seawall crew will call you with a real ballpark, then walk the wall if the job makes sense.",
        "offseason_note": "Winter is the best time to get on a seawall contractor's spring list. DNR review takes time, so requests sent now get first pick of dates after ice-out.",
        "includes": [
            ("Steel and vinyl sheet-pile walls", "Full replacement or new wall driven in front of a failing one."),
            ("Concrete wall repair", "Cracks, undermining and cap repairs before they become a rebuild."),
            ("Glacial stone and rip-rap", "Stone armoring in front of a wall or in place of one, where DNR allows it."),
            ("Tiebacks and backfill", "Fixing the leaning wall and the sinkholes in the yard behind it."),
        ],
        "costs": [
            ("Repair or refacing", "$6,000–$15,000"),
            ("Full rebuild (steel or vinyl)", "$15,000–$30,000+"),
            ("Glacial stone / rip-rap", "$3,000–$20,000"),
        ],
        "cost_note": "Price depends on frontage, water depth, access for equipment, and what DNR requires.",
        "faqs": [
            ("Do I need a DNR permit to fix my seawall?",
             "Usually. Kosciusko County's big lakes are public freshwater lakes under Indiana's Lakes Preservation Act, so most seawall replacements and new stone work need a DNR permit or must fit a general license. Your contractor normally handles the application. We do not file permits or give legal advice."),
            ("How long does a seawall replacement take?",
             "The work itself is often a few days to two weeks. The wait is for the crew's schedule and DNR review, which is why winter is the time to start."),
            ("Can you just give me a price over the phone?",
             "Photos get you a ballpark. A firm price needs the contractor to see the wall, the water depth and the access to your lot."),
        ],
    },
    {
        "slug": "piers-docks-boat-lifts",
        "form_service": "pier-dock",
        "season": "summer",
        "nav": "Piers, docks & boat lifts",
        "title": "Pier, Dock & Boat Lift Installation in Kosciusko County, IN",
        "h1": "Piers, docks and boat lifts, installed by crews who know your lake",
        "meta": "Seasonal pier install and removal, new aluminum piers, and hydraulic boat lifts on Kosciusko County lakes. One vetted local marine pro per request.",
        "intro": "Spring install, fall removal, a new aluminum pier or a hydraulic lift that actually fits your water depth. Tell us what you have and what you want, and one local marine crew calls you back.",
        "offseason_note": "Spring pier and lift installs book up months ahead. Get your spot now and the crew will have you in the water after ice-out.",
        "includes": [
            ("Seasonal install and removal", "Spring put-in and fall take-out for piers, lifts and canopies."),
            ("New piers and conversions", "Wood-to-aluminum conversions, new layouts and roll-in systems."),
            ("Hydraulic and electric boat lifts", "New lifts sized to your boat and your water depth."),
            ("Lift and canopy service", "Leaks, cables, motors and torn canopy covers."),
        ],
        "costs": [
            ("Seasonal install or removal", "$500–$2,000"),
            ("New aluminum pier", "$5,000–$15,000"),
            ("New hydraulic boat lift", "$6,000–$12,000+"),
        ],
        "cost_note": "Price depends on pier length, water depth, bottom type and the boat you are lifting.",
        "faqs": [
            ("Do I need a permit for a pier?",
             "Many seasonal piers on Indiana public lakes are exempt if they meet size and use rules, but permanent structures and unusual layouts may not be. Your provider can tell you what applies to your lot."),
            ("When should I book spring install?",
             "As early as you can. Most local crews fill their spring install list over the winter."),
        ],
    },
    {
        "slug": "winterization-shrink-wrap-storage",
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
        "slug": "lakefront-snow-removal",
        "form_service": "snow-removal",
        "season": "winter",
        "nav": "Snow removal",
        "title": "Lakefront Snow Removal for Lake Homes | Kosciusko County, IN",
        "h1": "Arrival-ready snow removal for your lake house",
        "meta": "Driveway and walkway plowing for weekend and seasonal lake homes on Wawasee, Syracuse, Tippecanoe, Webster, Chapman and Winona. Matched with one local snow provider.",
        "intro": "Pull in Friday night to a cleared drive and walk instead of shoveling in the dark. Tell us your arrival days and one local snow provider sets you up for per-push or seasonal service.",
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
        "slug": "winter-home-watch",
        "form_service": "home-watch",
        "season": "winter",
        "nav": "Winter home watch",
        "title": "Winter Home Watch for Vacant Lake Homes | Kosciusko County, IN",
        "h1": "Someone checking the lake house after every freeze",
        "meta": "Scheduled and after-storm checks for vacant lake homes in Kosciusko County: heat, power, pipes, roof and doors. Matched with one local home-watch provider.",
        "intro": "A furnace that quits in January can mean burst pipes for weeks before anyone notices. A local home-watch provider checks the house on a schedule and after storms, and sends you photos.",
        "offseason_note": "Most home-watch plans run October through March. Sign up before you close the house for the season.",
        "includes": [
            ("Scheduled walk-throughs", "Heat, power, water and signs of leaks or pests."),
            ("After-storm checks", "Visits after ice storms, outages and hard freezes."),
            ("Photo reports", "Pictures and notes sent after each visit."),
            ("Arrival prep", "Thermostat up and water on before you arrive."),
        ],
        "costs": [
            ("Monthly check plan", "$75–$200 / month"),
        ],
        "cost_note": "Price depends on visit frequency and what the provider checks.",
        "faqs": [
            ("How often should a vacant lake house be checked?",
             "Many insurers expect regular checks while a home is vacant. Ask your insurance agent what your policy requires, then pick a plan that matches it."),
            ("Is home watch the same as a security system?",
             "No. A person walks through and sees what sensors miss, like a slow leak or a frozen line. Many owners use both."),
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
            "Spring pier install lists fill early. Book in winter for an April or May install.",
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
]
