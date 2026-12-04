from drafter import *
from dataclasses import dataclass
from bakery import assert_equal

# ---------------------------------------------------------------
# ADVANCED TECHNIQUES USED (things not covered in the course)
# Each one is also explained again next to the place it is used.
#
# 1. Argument unpacking with *, as in Div(*main). The * takes a list and passes each
#    item as a separate argument. Div wants its children as separate arguments, but the
#    build page collects them in a list first.
# 2. The "is" and "is not" operators, as in "plant is not failed_plant". "==" asks if two
#    objects have equal contents. "is" asks if they are the exact same object in memory.
#    It is used so that one outage only removes one plant, even when two plants look
#    identical (two equal Plant dataclasses would be == to each other).
# 3. Tuple return values and tuple unpacking. A function can return several values at
#    once, and the caller can split them, as in "demand, supply, emissions, shortfall = ...".
#    The unit tests also compare whole tuples, as in assert_equal((a, b), (1, 2)).
# 4. Nested dictionaries. PLANT_TYPES is a dict whose values are dicts, so
#    PLANT_TYPES["Coal"]["cost"] first finds the coal dict and then its cost.
# 5. Style keyword arguments, such as style_width="220px". Drafter turns these into CSS
#    styles for a component. "flex" layout puts the sidebar and main content side by side.
# 6. Extra type hints. list[Plant] and tuple[list[int], ...] describe what is inside a
#    list or tuple, "-> None" marks a function that returns nothing, and "-> Div" or
#    "-> Table" name Drafter component types.
# 7. Decorators, such as @route and @dataclass. They add behavior to the function or
#    class right under them. @route tells Drafter the function is a page.
# 8. String methods isdigit, strip, and lower, and the list method remove, which deletes
#    an item from a list.
# 9. Unit tests with assert_equal from the bakery library, run when the program starts.
#
# More techniques used, mostly in the unit tests near the bottom of the file
# 10. Default parameter values, as in make_test_state(budget: int = 700, ...). If the
#     caller leaves an argument out, the default is used.
# 11. Keyword arguments in calls, as in make_test_state(year=3, hard_mode=True). They
#     name which parameter gets the value, so the order does not matter.
# 12. A list comprehension, as in [Plant("Nuclear", 500, 400, 1) for _ in range(5)]. It
#     builds a list by repeating the expression once for each pass of the loop.
# 13. String slicing, as in state.message[:9], which takes the first 9 characters.
# 14. isinstance(value, Div) checks whether a value is a certain type of object.
# 15. f-strings, such as f"Year {state.year}", which put values inside a string.
# 16. Adjacent string literals. Two strings written next to each other, like "abc" "def",
#     are joined into one string. This is used to split long Text lines across lines.
# 17. The underscore variable in "for _ in range(count)". The _ is a normal variable name
#     that means "the loop needs to repeat but I do not use the counter".
# 18. Drafter components that were not covered in class, such as Table (a list of rows),
#     LineBreak, and Div, plus reading their .content and .rows in the tests.
# ---------------------------------------------------------------

# ---------------------------------------------------------------
# Global constants (allowed). Tune these to change game balance.
# ---------------------------------------------------------------

set_website_title("Grid Game")
set_site_information(
    author="Robbie Voso",
    description="Learn about the energy grid and test if your grid will hold up",
    sources="Thanks to classmates and Nazim for feedback. Used drafter documentation with Claude assistance for coding.",
    planning="plan.pdf",
    links=["https://github.com/rvoso-rgb/grid_game"]
)
hide_debug_information()
set_website_framed(False)


FINAL_YEAR = 10
START_BUDGET = 700        # in millions of dollars
INCOME_NORMAL = 350       # new money each year, in millions
INCOME_HARD = 300

GROWTH_NORMAL = 0.04      # everyday demand grows 4 percent per year
GROWTH_HARD = 0.06
DATA_CENTER_MW = 30       # extra constant demand added each year after year 1
HEAT_WAVE_BOOST = 1.15    # heat wave raises demand 15 percent from hour 12 to 20

EMISSIONS_START = 34000   # tons of CO2 allowed per day in year 1
EMISSIONS_STEP = 1800     # the limit drops by this much each year
HARD_EMISSIONS_STEP = 2400

EVENTS = ["Heat wave", "Plant outage"]   # both worst days are tested every year
FIRM_KINDS = ["Coal", "Gas", "Nuclear"]  # plants that can suffer an outage

BASE_DEMAND = [600, 570, 550, 540, 545, 580, 650, 740, 800, 830, 850, 860,
               870, 880, 890, 900, 930, 980, 1000, 980, 920, 820, 720, 650]

SOLAR_PROFILE = [0, 0, 0, 0, 0, 0.05, 0.2, 0.4, 0.6, 0.8, 0.9, 1.0,
                 1.0, 0.9, 0.8, 0.6, 0.4, 0.2, 0.05, 0, 0, 0, 0, 0]
WIND_PROFILE = [0.5, 0.6, 0.6, 0.5, 0.4, 0.4, 0.3, 0.3, 0.2, 0.2, 0.2, 0.2,
                0.25, 0.3, 0.3, 0.35, 0.4, 0.5, 0.6, 0.7, 0.7, 0.6, 0.6, 0.5]
FLAT_PROFILE = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,
                1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]

# capacity in MW, cost in millions of dollars, build time in years,
# emissions in tons of CO2 per MWh, and the hourly availability profile
PLANT_TYPES = {
    "Coal": {"capacity": 300, "cost": 150, "build": 1, "emissions": 0.9, "profile": FLAT_PROFILE},
    "Gas": {"capacity": 250, "cost": 120, "build": 1, "emissions": 0.4, "profile": FLAT_PROFILE},
    "Solar": {"capacity": 200, "cost": 100, "build": 1, "emissions": 0.0, "profile": SOLAR_PROFILE},
    "Wind": {"capacity": 250, "cost": 130, "build": 2, "emissions": 0.0, "profile": WIND_PROFILE},
    "Nuclear": {"capacity": 500, "cost": 400, "build": 3, "emissions": 0.0, "profile": FLAT_PROFILE},
}

PLANT_BLURBS = {
    "Coal": "Cheap and quick to build, but it is the dirtiest option. It runs around the clock.",
    "Gas": "Quick to build and much cleaner than coal. It runs around the clock.",
    "Solar": "Clean and quick to build, but it only makes power while the sun is up.",
    "Wind": "Clean, but it takes 2 years to build and the wind rises and falls through the day.",
    "Nuclear": "Clean and runs around the clock, but it is expensive and takes 3 years to build.",
}


# ---------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------
@dataclass
class Plant:
    kind: str
    capacity_mw: int
    cost: int
    online_year: int


@dataclass
class State:
    player_name: str
    year: int
    budget: int
    plants: list[Plant]
    hard_mode: bool
    shortfall_hours: int
    emissions: int
    event: str
    message: str


# ---------------------------------------------------------------
# Helper functions (not routes)
# ---------------------------------------------------------------
def starting_plants() -> list[Plant]:
    """
    Creates the grid the player begins the game with.

    Returns:
        list[Plant]: Four coal plants and one gas plant, all online in year 1.
    """
    plants = []
    for _ in range(4):
        plants.append(Plant("Coal", 300, 150, 1))
    plants.append(Plant("Gas", 250, 120, 1))
    return plants


def make_demand(year: int, event: str, hard_mode: bool) -> list[int]:
    """
    Builds the hour by hour demand for one test day.

    Demand grows each year, and every year after year 1 adds a flat data center load.
    On a heat wave day, hours 12 through 20 are raised by HEAT_WAVE_BOOST.

    Args:
        year (int): The current game year, from 1 to FINAL_YEAR.
        event (str): The test day type, such as "Heat wave". Any other text means a normal day.
        hard_mode (bool): True to use the faster hard mode demand growth.
    Returns:
        list[int]: 24 values in MW, one for each hour of the day starting at midnight.
    """
    if hard_mode:
        growth = GROWTH_HARD
    else:
        growth = GROWTH_NORMAL
    demand = []
    for hour in range(24):
        value = BASE_DEMAND[hour] * (1 + growth * (year - 1))
        value += DATA_CENTER_MW * (year - 1)
        if event == "Heat wave" and hour >= 12 and hour <= 20:
            value = value * HEAT_WAVE_BOOST
        demand.append(round(value))
    return demand


def emissions_target(state: State) -> int:
    """
    Finds the CO2 limit the player must stay under in the current year.

    Args:
        state (State): The current game state. Uses its year and hard_mode fields.
    Returns:
        int: The most tons of CO2 the grid may release on a test day.
    """
    if state.hard_mode:
        step = HARD_EMISSIONS_STEP
    else:
        step = EMISSIONS_STEP
    return EMISSIONS_START - step * (state.year - 1)


def largest_firm_plant(plants: list[Plant], year: int) -> Plant:
    """
    Finds the plant that fails during a plant outage.

    Only online coal, gas, and nuclear plants can fail. Solar and wind are skipped.

    Args:
        plants (list[Plant]): Every plant the player owns, online or not.
        year (int): The current game year, used to decide which plants are online.
    Returns:
        Plant: The online firm plant with the highest capacity, or None if the
            player has no online coal, gas, or nuclear plants.
    """
    biggest = None
    for plant in plants:
        if plant.online_year <= year and plant.kind in FIRM_KINDS:
            if biggest is None or plant.capacity_mw > biggest.capacity_mw:
                biggest = plant
    return biggest


def simulate_day(plants: list[Plant], year: int, event: str,
                 hard_mode: bool) -> tuple[list[int], list[float], int, int]:
    """
    Runs one test day against the player's grid.

    Loops over every plant, skips plants that are under construction or knocked out
    by the outage, and adds each remaining plant's hourly output to the supply.
    Does not change the State or the plant list.

    Args:
        plants (list[Plant]): Every plant the player owns, online or not.
        year (int): The current game year.
        event (str): The test day type, either "Heat wave" or "Plant outage". Any other
            text simulates a normal day.
        hard_mode (bool): True to use the hard mode demand growth.
    Returns:
        tuple[list[int], list[float], int, int]: Four values in this order. The demand in MW
            for each hour, the
            supply (list[float]) in MW for each hour, the total CO2 (int) in tons for the
            day, and the shortfall (int), which is the number of hours where supply was
            lower than demand.
    """
    demand = make_demand(year, event, hard_mode)
    supply = []
    for hour in range(24):
        supply.append(0.0)
    emissions = 0.0

    failed_plant = None
    if event == "Plant outage":
        failed_plant = largest_firm_plant(plants, year)

    # Main loop over the list of Plant instances in State
    for plant in plants:
        # Plants still under construction add nothing today
        if plant.online_year <= year:
            # "is not" (technique 2) checks for a different Plant object, not just different
            # values. The knocked out plant is skipped, and all the others run.
            if plant is not failed_plant:
                # Nested dictionary (technique 4): PLANT_TYPES[kind] is itself a dictionary
                info = PLANT_TYPES[plant.kind]
                for hour in range(24):
                    output = plant.capacity_mw * info["profile"][hour]
                    supply[hour] += output
                    emissions += output * info["emissions"]

    shortfall = 0
    for hour in range(24):
        if supply[hour] < demand[hour]:
            shortfall += 1
    # Returning a tuple (technique 3): callers split it with tuple unpacking
    return demand, supply, round(emissions), shortfall


def plant_lines(state: State) -> tuple[list[str], list[str]]:
    """
    Splits the player's plants into two lists of short text lines for display.

    Args:
        state (State): The current game state.
    Returns:
        tuple[list[str], list[str]]: Two lists. The first describes plants that are online this year.
            The second describes plants still under construction, including the year
            they will be ready.
    """
    online = []
    building = []
    for plant in state.plants:
        if plant.online_year <= state.year:
            online.append(f"{plant.kind}, {plant.capacity_mw} MW")
        else:
            building.append(f"{plant.kind}, {plant.capacity_mw} MW, ready in year {plant.online_year}")
    return online, building


def online_capacity(state: State) -> int:
    """
    Adds up the capacity of every plant that is online this year.

    Args:
        state (State): The current game state.
    Returns:
        int: The total capacity in MW. Plants under construction are not counted.
    """
    total = 0
    for plant in state.plants:
        if plant.online_year <= state.year:
            total += plant.capacity_mw
    return total


def hour_table(state: State) -> Table:
    """
    Builds a table of demand and supply for each hour of the worst test day.

    Runs the simulation again for the event saved in the State, so it should be
    called after run_year has set that field.

    Args:
        state (State): The current game state.
    Returns:
        Table: A Drafter table with a header row and one row for each of the 24 hours.
    """
    # Tuple unpacking (technique 3): the four returned values go into four variables
    demand, supply, emissions, shortfall = simulate_day(
        state.plants, state.year, state.event, state.hard_mode)
    rows = [["Hour of day (0 is midnight)", "Power needed (MW)", "Power made (MW)", "Result"]]
    for hour in range(24):
        if supply[hour] < demand[hour]:
            status = "Not enough power"
        else:
            status = "OK"
        rows.append([str(hour), str(demand[hour]), str(round(supply[hour])), status])
    return Table(rows)


def sidebar(state: State) -> Div:
    """
    Builds the status panel shown on the left of the build page.

    Args:
        state (State): The current game state.
    Returns:
        Div: A bordered box showing budget, year, online capacity, peak demand,
            current CO2, the CO2 limit, and the number of plants under construction.
    """
    heat_demand = make_demand(state.year, "Heat wave", state.hard_mode)
    # Run a normal day with no event to show what the current grid emits
    current_emissions = simulate_day(state.plants, state.year, "None", state.hard_mode)[2]
    building = 0
    for plant in state.plants:
        if plant.online_year > state.year:
            building += 1
    # The style_ keyword arguments (technique 5) set the CSS width, border, and padding
    return Div(
        Header("Status", 2),
        Text(f"Budget: ${state.budget}M"),
        LineBreak(),
        Text(f"Year: {state.year} of {FINAL_YEAR}"),
        LineBreak(),
        Text(f"Online capacity: {online_capacity(state)} MW"),
        LineBreak(),
        Text(f"Peak demand: {max(heat_demand)} MW"),
        LineBreak(),
        Text(f"CO2 per day: ~{current_emissions} tons"),
        LineBreak(),
        Text(f"CO2 limit: {emissions_target(state)} tons"),
        LineBreak(),
        Text(f"Plants building: {building}"),
        style_width="220px",
        style_border="1px solid gray",
        style_padding="12px",
    )


def build_card(state: State, kind: str, build_route: object) -> Div:
    """
    Builds the box for one plant type, with its numbers, a quantity input, and a Build button.

    The quantity input is named "quantity_" followed by the lowercase plant name,
    so it matches the parameter of that plant's build route.

    Args:
        state (State): The current game state.
        kind (str): The plant type, which must be a key of PLANT_TYPES.
        build_route (object): The route function the Build button calls.
    Returns:
        Div: A bordered box for the plant type.
    """
    info = PLANT_TYPES[kind]
    daily_tons = round(info["capacity"] * sum(info["profile"]) * info["emissions"])

    # Count the hours of the day when this plant type can produce power
    hours = 0
    for value in info["profile"]:
        if value > 0:
            hours += 1

    # Count how many of this type are online and how many are under construction
    online_count = 0
    building_count = 0
    for plant in state.plants:
        if plant.kind == kind:
            if plant.online_year <= state.year:
                online_count += 1
            else:
                building_count += 1

    return Div(
        Header(kind, 3),
        Text(f"Capacity: {info['capacity']} MW"),
        LineBreak(),
        Text(f"Cost: ${info['cost']}M"),
        LineBreak(),
        Text(f"Emissions: ~{daily_tons} tons of CO2 per day"),
        LineBreak(),
        Text(f"Build time: {info['build']} year"),
        LineBreak(),
        Text(f"Availability: {hours} hr"),
        LineBreak(),
        Text(f"Online: {online_count}   Building: {building_count}"),
        LineBreak(),
        Text("Quantity"),
        LineBreak(),
        TextBox(f"quantity_{kind.lower()}", "1"),
        Button(f"Build {kind}", build_route),
        style_border="1px solid gray",
        style_padding="10px",
        style_width="230px",
    )


def try_to_build(state: State, kind: str, quantity: str) -> Page:
    """
    Checks a purchase and builds the plants if it is valid.

    This is shared by all of the build routes. It sends the player to the error page
    if the quantity is not a whole number above 0 or if the total cost is more than
    the budget. Otherwise it adds the plants to the State and subtracts their cost.

    Args:
        state (State): The current game state. Its plants, budget, and message fields can change.
        kind (str): The plant type, which must be a key of PLANT_TYPES.
        quantity (str): The text the player typed in the quantity box.
    Returns:
        Page: The build menu if the purchase worked, or the error page if it did not.
    """
    info = PLANT_TYPES[kind]
    text = quantity.strip()

    if not text.isdigit() or int(text) == 0:
        state.message = "Enter a whole number above 0."
        return purchase_error(state)
    elif info["cost"] * int(text) > state.budget:
        state.message = f"Not enough budget. Need ${info['cost'] * int(text)}M, have ${state.budget}M."
        return purchase_error(state)
    else:
        count = int(text)
        for _ in range(count):
            state.plants.append(Plant(kind, info["capacity"], info["cost"], state.year + info["build"]))
        state.budget -= info["cost"] * count
        state.message = f"Building {count} {kind}. Ready in year {state.year + info['build']}."
        return build_menu(state)


# ---------------------------------------------------------------
# Routes and pages
# ---------------------------------------------------------------
@route
def index(state: State) -> Page:
    """
    Shows the home page with the game pitch, the name box, and the hard mode checkbox.

    Args:
        state (State): The current game state. Its player_name and hard_mode fields fill the inputs.
    Returns:
        Page: The home page.
    """
    return Page(state, [
        Header("Keep the Grid On"),
        Text("Every home, school, and data center runs on electricity, and someone has to make sure "
             "there is always enough. In this game that someone is you."),
        Text(f"You will manage a power grid for {FINAL_YEAR} years. Each year you spend money on new power "
             "plants. Then your grid faces two very hard days. To move on, your plants must make enough "
             "power every single hour, and they must not release too much pollution."),
        Text("No experience needed. The rules page explains every term."),
        Text("Your name"),
        TextBox("player_name", state.player_name),
        CheckBox("hard_mode", state.hard_mode),
        Text("Hard mode (demand grows faster, pollution limits drop faster, and you earn less each year)"),
        Button("Start game", start_game),
        Button("Read the rules first", how_it_works),
    ])


@route
def how_it_works(state: State) -> Page:
    """
    Shows the rules page, which explains units, demand, plants, build times, and the test days.

    The plant facts and the heat wave percentage are generated from the constants,
    so the page stays correct if the balance numbers change.

    Args:
        state (State): The current game state. It is not changed.
    Returns:
        Page: The rules page.
    """
    plant_facts = []
    for kind in PLANT_TYPES:
        info = PLANT_TYPES[kind]
        plant_facts.append(f"{kind}, {info['capacity']} MW, ${info['cost']}M, "
                           f"{info['build']} year(s) to build, {info['emissions']} tons of CO2 per MWh")

    heat_percent = round((HEAT_WAVE_BOOST - 1) * 100)
    return Page(state, [
        Header("Rules"),

        Header("The goal", 2),
        Text(f"Survive {FINAL_YEAR} years. Each year, your grid is tested on two very hard days. "
             "You pass the year if both of these are true on both days."),
        BulletedList([
            "Your plants make at least as much power as people want, in every hour of the day.",
            "Your grid releases less CO2 than the limit for that year.",
        ]),
        Text("If either one fails, the game is over."),

        Header("Units, in plain language", 2),
        BulletedList([
            "MW (megawatt) measures power, meaning how much electricity can flow right now. "
            "As a rule of thumb, 1 MW covers roughly 750 homes.",
            "MWh (megawatt-hour) measures energy over time. A plant making 1 MW for 1 hour makes 1 MWh.",
            "$M means millions of dollars. A plant that costs $120M costs 120 million dollars.",
            "CO2 is carbon dioxide, the gas that power plants release when they burn coal or gas. "
            "It is measured in tons.",
        ]),

        Header("Demand and supply", 2),
        Text("Demand is how much power people are using. It changes through the day, with a low point "
             "overnight and a high point in the early evening. Supply is how much power your plants "
             "are making. If supply is lower than demand in any hour, that hour is a blackout."),
        Text("Hours are numbered 0 to 23. Hour 0 is midnight, hour 12 is noon, and hour 18 is 6 PM."),
        Text("Demand also grows every year because new homes and data centers connect to the grid. "
             "Data centers are large buildings full of computers that use power all day and night."),

        Header("The power plants", 2),
        Text("Capacity is the most a plant can make. Some plants can always make their full capacity. "
             "Solar only makes power in daylight and wind rises and falls, so their real output is "
             "often lower than their capacity."),
        BulletedList(plant_facts),
        Text("You keep the coal and gas plants you start with. You can sell nothing, but you can "
             "retire a plant to stop it from polluting."),

        Header("Build time", 2),
        Text("A plant does not work the moment you pay for it. If you build a plant in year 3 and it "
             "takes 2 years, it starts making power in year 5. Slow plants are often cleaner or "
             "bigger, so you have to plan ahead."),

        Header("The two test days", 2),
        BulletedList([
            f"Heat wave. Air conditioners push demand up about {heat_percent} percent from noon until 8 PM.",
            "Plant outage. Your biggest coal, gas, or nuclear plant breaks down for the whole day.",
        ]),

        Header("The CO2 limit", 2),
        Text("Your grid releases CO2 whenever coal or gas plants run. The limit gets lower every year, "
             "so you will need to replace dirty plants with clean ones. Coal pollutes the most, gas "
             "about half as much, and solar, wind, and nuclear release none."),

        Header("Money", 2),
        Text("You get a new chunk of money each year. Unspent money carries over, so you can save "
             "up for something big like a nuclear plant."),

        Header("Tips", 2),
        BulletedList([
            "Watch the Your grid panel while you build. It shows your power, the heat wave demand, and your CO2.",
            "Start slow plants early. Nuclear needs a 3 year head start.",
            "Do not rely on one kind of plant. Solar helps at noon and does nothing at night.",
            "Keep spare capacity. The outage day removes your biggest plant.",
        ]),
        Button("Back to home", index),
    ])


@route
def start_game(state: State, player_name: str, hard_mode: bool) -> Page:
    """
    Starts a new game using the home page inputs.

    Resets the year, budget, plants, and results. A blank name becomes "Operator".

    Args:
        state (State): The current game state. Most of its fields are reset.
        player_name (str): The text from the name box.
        hard_mode (bool): True if the hard mode checkbox was checked.
    Returns:
        Page: The build menu for year 1.
    """
    if player_name.strip() == "":
        state.player_name = "Operator"
    else:
        state.player_name = player_name.strip()
    state.hard_mode = hard_mode
    state.year = 1
    state.budget = START_BUDGET
    state.plants = starting_plants()
    state.shortfall_hours = 0
    state.emissions = 0
    state.event = EVENTS[0]
    state.message = ""
    return build_menu(state)


@route
def build_menu(state: State) -> Page:
    """
    Shows the main build page for the current year.

    The page has a status panel on the left. The right side has a box for each plant
    type, the retire controls, and the buttons to run the year or open the rules.

    Args:
        state (State): The current game state. It is not changed.
    Returns:
        Page: The build menu.
    """
    main = [Header(f"Year {state.year} of {FINAL_YEAR}")]
    if state.message != "":
        main.append(Text(state.message))

    # The plant boxes sit in a wrapping row
    main.append(Div(
        build_card(state, "Coal", build_coal),
        build_card(state, "Gas", build_gas),
        build_card(state, "Solar", build_solar),
        build_card(state, "Wind", build_wind),
        build_card(state, "Nuclear", build_nuclear),
        style_display="flex", style_flex_wrap="wrap", style_gap="12px",
    ))

    main.append(Header("Retire", 3))
    # PLANT_TYPES.keys() gives the dictionary's keys, and list() turns them into a list
    main.append(SelectBox("retire_kind", list(PLANT_TYPES.keys()), "Coal"))
    main.append(Button("Retire one", retire_plant))

    main.append(Header("Test your grid", 3))
    main.append(Button("Run year", run_year))
    main.append(Button("Rules", how_it_works))

    # The sidebar and the main content sit side by side in a flex row (technique 5).
    # Div(*main) uses argument unpacking (technique 1): the * hands every item of the
    # list "main" to Div as its own argument, the same as typing each item by hand.
    layout = Div(sidebar(state), Div(*main),
                 style_display="flex", style_gap="32px")
    return Page(state, [layout])


# One small route per plant type. Each reads its own quantity box.
@route
def build_coal(state: State, quantity_coal: str) -> Page:
    """
    Handles the Build Coal button.

    Args:
        state (State): The current game state.
        quantity_coal (str): The text typed in the coal quantity box.
    Returns:
        Page: The build menu or the error page, from try_to_build.
    """
    return try_to_build(state, "Coal", quantity_coal)


@route
def build_gas(state: State, quantity_gas: str) -> Page:
    """
    Handles the Build Gas button.

    Args:
        state (State): The current game state.
        quantity_gas (str): The text typed in the gas quantity box.
    Returns:
        Page: The build menu or the error page, from try_to_build.
    """
    return try_to_build(state, "Gas", quantity_gas)


@route
def build_solar(state: State, quantity_solar: str) -> Page:
    """
    Handles the Build Solar button.

    Args:
        state (State): The current game state.
        quantity_solar (str): The text typed in the solar quantity box.
    Returns:
        Page: The build menu or the error page, from try_to_build.
    """
    return try_to_build(state, "Solar", quantity_solar)


@route
def build_wind(state: State, quantity_wind: str) -> Page:
    """
    Handles the Build Wind button.

    Args:
        state (State): The current game state.
        quantity_wind (str): The text typed in the wind quantity box.
    Returns:
        Page: The build menu or the error page, from try_to_build.
    """
    return try_to_build(state, "Wind", quantity_wind)


@route
def build_nuclear(state: State, quantity_nuclear: str) -> Page:
    """
    Handles the Build Nuclear button.

    Args:
        state (State): The current game state.
        quantity_nuclear (str): The text typed in the nuclear quantity box.
    Returns:
        Page: The build menu or the error page, from try_to_build.
    """
    return try_to_build(state, "Nuclear", quantity_nuclear)


@route
def purchase_error(state: State) -> Page:
    """
    Shows the error page when a purchase is not allowed.

    Args:
        state (State): The current game state. Its message field explains what went wrong.
    Returns:
        Page: The error page with a button back to the build menu.
    """
    return Page(state, [
        Header("Purchase failed"),
        Text(state.message),
        Button("Back to build menu", build_menu),
    ])


@route
def retire_plant(state: State, retire_kind: str) -> Page:
    """
    Removes one online plant of the chosen type from the player's grid.

    No money is refunded. Plants under construction cannot be retired. Uses list.remove
    and then break, so the loop stops right after the list changes. Changing a list
    while looping over it can skip items, so the loop must not continue.

    Args:
        state (State): The current game state. Its plants and message fields can change.
        retire_kind (str): The plant type chosen in the retire dropdown.
    Returns:
        Page: The build menu with a message about what happened.
    """
    found = False
    for plant in state.plants:
        if plant.kind == retire_kind and plant.online_year <= state.year:
            state.plants.remove(plant)
            found = True
            break  # stop right after removing so the list is never changed mid loop
    if found:
        state.message = f"Retired 1 {retire_kind}."
    else:
        state.message = f"No online {retire_kind} to retire."
    return build_menu(state)


@route
def run_year(state: State) -> Page:
    """
    Runs both test days and decides whether the player passes the year.

    Saves the worst shortfall, the highest emissions, and the worse event in the State.
    Then it chooses what happens next. A blackout or too much CO2 ends the game,
    clearing the final year wins, and anything else moves on to the year results.

    Args:
        state (State): The current game state. Its shortfall_hours, emissions, event,
            and message fields change.
    Returns:
        Page: The game over page, the victory page, or the year results page.
    """
    worst_shortfall = -1
    worst_emissions = 0

    for event in EVENTS:
        demand, supply, emissions, shortfall = simulate_day(
            state.plants, state.year, event, state.hard_mode)
        if shortfall > worst_shortfall:
            worst_shortfall = shortfall
            state.event = event  # remember the worse day for the table
        if emissions > worst_emissions:
            worst_emissions = emissions

    state.shortfall_hours = worst_shortfall
    state.emissions = worst_emissions
    target = emissions_target(state)

    if state.shortfall_hours > 0:
        state.message = (f"Blackout. During the {state.event.lower()}, your plants could not make "
                         f"enough power for {state.shortfall_hours} hour(s). Build more capacity "
                         "or plan for the outage of your biggest plant.")
        return game_over(state)
    elif state.emissions > target:
        state.message = (f"The lights stayed on, but your grid released {state.emissions} tons of CO2 "
                         f"in a day and the limit was {target} tons. Retire or replace dirty plants sooner.")
        return game_over(state)
    elif state.year >= FINAL_YEAR:
        return victory(state)
    else:
        return year_results(state)


@route
def year_results(state: State) -> Page:
    """
    Shows the results after a year is cleared.

    Args:
        state (State): The current game state. It is not changed.
    Returns:
        Page: The year results page with a button to advance to the next year.
    """
    return Page(state, [
        Header(f"Year {state.year} cleared"),
        Text("Your grid covered demand in every hour of both test days."),
        Text(f"It released {state.emissions} tons of CO2 on its dirtiest day. "
             f"The limit was {emissions_target(state)} tons."),
        Button(f"Advance to year {state.year + 1}", advance_year),
    ])


@route
def advance_year(state: State) -> Page:
    """
    Moves the game to the next year.

    Adds the yearly income to the budget, which is lower in hard mode. Loops over the
    plants to find any that just finished construction and lists them in the message.

    Args:
        state (State): The current game state. Its year, budget, and message fields change.
    Returns:
        Page: The build menu for the new year.
    """
    state.year += 1
    if state.hard_mode:
        state.budget += INCOME_HARD
    else:
        state.budget += INCOME_NORMAL

    # Loop over the plants to announce anything that just finished building
    finished = []
    for plant in state.plants:
        if plant.online_year == state.year:
            finished.append(plant.kind)
    if len(finished) > 0:
        names = ""
        for kind in finished:
            if names == "":
                names = kind
            else:
                names += ", " + kind
        state.message = "New this year, " + names + " came online."
    else:
        state.message = "No new plants came online this year."
    return build_menu(state)


@route
def game_over(state: State) -> Page:
    """
    Shows the game over page with the reason and the hour by hour table for the hardest day.

    Args:
        state (State): The current game state. Its message and event fields are displayed.
    Returns:
        Page: The game over page with a play again button.
    """
    return Page(state, [
        Header("Game over"),
        Text(f"{state.player_name}, your grid failed in year {state.year}."),
        Text(state.message),
        Text(f"Here is the hardest day, the {state.event.lower()}."),
        hour_table(state),
        Button("Play again", index),
    ])


@route
def victory(state: State) -> Page:
    """
    Shows the victory page after the final year is cleared, with the final grid.

    Args:
        state (State): The current game state. It is not changed.
    Returns:
        Page: The victory page with a play again button.
    """
    online, building = plant_lines(state)
    return Page(state, [
        Header("You kept the lights on"),
        Text(f"{state.player_name}, you cleared all {FINAL_YEAR} years."),
        Text("Here is your final grid."),
        BulletedList(online),
        Button("Play again", index),
    ])


# ---------------------------------------------------------------
# Unit tests (run once each time the program starts)
# Nothing in this game is random, so every function and every route can be tested.
# The tests call routes directly and check the State and the Page they return.
# ---------------------------------------------------------------
def make_test_state(budget: int = 700, year: int = 1, hard_mode: bool = False) -> State:
    """
    Creates a fresh State with the starting grid, used only by the unit tests.

    Args:
        budget (int): The starting budget in millions of dollars.
        year (int): The game year to start in.
        hard_mode (bool): True to start in hard mode.
    Returns:
        State: A new State holding the five starting plants.
    """
    return State("Tester", year, budget, starting_plants(), hard_mode, 0, 0, EVENTS[0], "")


def test_data_helpers() -> None:
    """
    Tests the helpers that work with numbers and plants: starting_plants, make_demand,
    emissions_target, largest_firm_plant, online_capacity, and plant_lines.

    Returns:
        None: Each check prints its own result through assert_equal.
    """
    # starting_plants
    assert_equal(len(starting_plants()), 5)
    assert_equal(starting_plants()[0], Plant("Coal", 300, 150, 1))
    assert_equal(starting_plants()[4], Plant("Gas", 250, 120, 1))

    # make_demand: year 1 has no growth, later years grow, the heat wave only touches hours 12 to 20
    assert_equal(make_demand(1, "None", False), BASE_DEMAND)
    assert_equal(make_demand(2, "None", False)[0], 654)
    assert_equal(make_demand(2, "None", True)[0], 666)
    assert_equal(make_demand(1, "Heat wave", False)[18], 1150)
    assert_equal(make_demand(1, "Heat wave", False)[11], 860)
    assert_equal(make_demand(1, "Heat wave", False)[21], 820)
    assert_equal(len(make_demand(5, "Plant outage", False)), 24)

    # emissions_target
    assert_equal(emissions_target(make_test_state(year=1)), 34000)
    assert_equal(emissions_target(make_test_state(year=3)), 30400)
    assert_equal(emissions_target(make_test_state(year=3, hard_mode=True)), 29200)

    # largest_firm_plant: the first of the equal coal plants wins, and "is" proves it is that object
    plants = starting_plants()
    assert_equal(largest_firm_plant(plants, 1) is plants[0], True)
    plants.append(Plant("Nuclear", 500, 400, 4))
    assert_equal(largest_firm_plant(plants, 1) is plants[0], True)  # nuclear is not built yet
    assert_equal(largest_firm_plant(plants, 4) is plants[5], True)
    assert_equal(largest_firm_plant([Plant("Solar", 200, 100, 1)], 1), None)
    assert_equal(largest_firm_plant([], 1), None)

    # online_capacity: plants under construction are not counted
    state = make_test_state()
    assert_equal(online_capacity(state), 1450)
    state.plants.append(Plant("Nuclear", 500, 400, 4))
    assert_equal(online_capacity(state), 1450)
    state.year = 4
    assert_equal(online_capacity(state), 1950)

    # plant_lines
    state = make_test_state()
    state.plants.append(Plant("Nuclear", 500, 400, 4))
    online, building = plant_lines(state)
    assert_equal(len(online), 5)
    assert_equal(online[0], "Coal, 300 MW")
    assert_equal(building, ["Nuclear, 500 MW, ready in year 4"])


def test_simulate_day() -> None:
    """
    Tests simulate_day for a normal day, a plant outage, a blackout, and an unfinished plant.

    Returns:
        None: Each check prints its own result through assert_equal.
    """
    # Year 1, starting grid, normal day: 4 coal and 1 gas make 1450 MW all day
    demand, supply, emissions, shortfall = simulate_day(starting_plants(), 1, "None", False)
    expected_supply = []
    for hour in range(24):
        expected_supply.append(1450.0)
    assert_equal(supply, expected_supply)
    assert_equal(emissions, 28320)
    assert_equal(shortfall, 0)
    assert_equal(demand, BASE_DEMAND)

    # Plant outage removes one coal plant, so 6480 tons and 300 MW disappear
    demand, supply, emissions, shortfall = simulate_day(starting_plants(), 1, "Plant outage", False)
    assert_equal(supply[0], 1150.0)
    assert_equal(emissions, 21840)
    assert_equal(shortfall, 0)

    # By year 4 the same grid cannot cover the outage day
    assert_equal(simulate_day(starting_plants(), 4, "Plant outage", False)[3], 3)

    # Plants still under construction add nothing
    plants = starting_plants()
    plants.append(Plant("Nuclear", 500, 400, 3))
    assert_equal(simulate_day(plants, 2, "None", False)[1][0], 1450.0)
    assert_equal(simulate_day(plants, 3, "None", False)[1][0], 1950.0)

    # Solar only makes power while the sun is up
    solar_only = [Plant("Solar", 200, 100, 1)]
    assert_equal(simulate_day(solar_only, 1, "None", False)[1][0], 0.0)
    assert_equal(simulate_day(solar_only, 1, "None", False)[1][11], 200.0)
    assert_equal(simulate_day(solar_only, 1, "None", False)[2], 0)

    # The plant list is not changed
    plants = starting_plants()
    simulate_day(plants, 1, "Plant outage", False)
    assert_equal(len(plants), 5)


def test_display_helpers() -> None:
    """
    Tests the helpers that build page pieces: hour_table, sidebar, and build_card.

    Returns:
        None: Each check prints its own result through assert_equal.
    """
    state = make_test_state()

    table = hour_table(state)
    assert_equal(isinstance(table, Table), True)
    assert_equal(len(table.rows), 25)
    assert_equal(table.rows[1], ["0", "600", "1450", "OK"])
    state.year = 4
    state.event = "Plant outage"
    assert_equal(hour_table(state).rows[19][3], "Not enough power")

    state = make_test_state()
    side = sidebar(state)
    assert_equal(isinstance(side, Div), True)
    assert_equal(Text("Budget: $700M") in side.content, True)
    assert_equal(Text("Online capacity: 1450 MW") in side.content, True)
    assert_equal(Text("CO2 limit: 34000 tons") in side.content, True)
    assert_equal(Text("Plants building: 0") in side.content, True)

    card = build_card(state, "Coal", build_coal)
    assert_equal(isinstance(card, Div), True)
    assert_equal(Header("Coal", 3) in card.content, True)
    assert_equal(Text("Cost: $150M") in card.content, True)
    assert_equal(Text("Emissions: ~6480 tons of CO2 per day") in card.content, True)
    assert_equal(Text("Online: 4   Building: 0") in card.content, True)
    assert_equal(Text("Availability: 14 hr") in build_card(state, "Solar", build_solar).content, True)


def test_try_to_build() -> None:
    """
    Tests try_to_build for a valid purchase, bad text, zero, and not enough budget.

    Returns:
        None: Each check prints its own result through assert_equal.
    """
    state = make_test_state()
    page = try_to_build(state, "Gas", "2")
    assert_equal(state.budget, 460)
    assert_equal(len(state.plants), 7)
    assert_equal(state.plants[-1], Plant("Gas", 250, 120, 2))
    assert_equal(state.message, "Building 2 Gas. Ready in year 2.")
    assert_equal(page.state is state, True)

    state = make_test_state()
    page = try_to_build(state, "Nuclear", " 1 ")
    assert_equal(state.plants[-1].online_year, 4)
    assert_equal(state.budget, 300)

    for bad_text in ["abc", "", "0", "-2", "1.5"]:
        state = make_test_state()
        page = try_to_build(state, "Coal", bad_text)
        assert_equal(state.budget, 700)
        assert_equal(len(state.plants), 5)
        assert_equal(state.message, "Enter a whole number above 0.")
        assert_equal(page.content[0], Header("Purchase failed"))

    state = make_test_state()
    page = try_to_build(state, "Nuclear", "5")
    assert_equal(state.budget, 700)
    assert_equal(state.message, "Not enough budget. Need $2000M, have $700M.")
    assert_equal(page.content[0], Header("Purchase failed"))


def test_page_routes() -> None:
    """
    Tests the routes that mostly show a page: index, how_it_works, build_menu,
    purchase_error, year_results, game_over, and victory.

    Returns:
        None: Each check prints its own result through assert_equal.
    """
    state = make_test_state()
    assert_equal(index(state).content[0], Header("Keep the Grid On"))
    assert_equal(index(state).state is state, True)
    assert_equal(how_it_works(state).content[0], Header("Rules"))

    page = build_menu(state)
    assert_equal(len(page.content), 1)
    assert_equal(isinstance(page.content[0], Div), True)
    assert_equal(page.state is state, True)

    state.message = "Something went wrong."
    page = purchase_error(state)
    assert_equal(page.content[0], Header("Purchase failed"))
    assert_equal(page.content[1], Text("Something went wrong."))

    state = make_test_state(year=3)
    state.emissions = 28320
    page = year_results(state)
    assert_equal(page.content[0], Header("Year 3 cleared"))
    assert_equal(page.content[2], Text("It released 28320 tons of CO2 on its dirtiest day. The limit was 30400 tons."))

    state = make_test_state(year=4)
    state.event = "Plant outage"
    state.message = "Blackout."
    page = game_over(state)
    assert_equal(page.content[0], Header("Game over"))
    assert_equal(page.content[1], Text("Tester, your grid failed in year 4."))
    assert_equal(page.content[3], Text("Here is the hardest day, the plant outage."))

    state = make_test_state(year=10)
    page = victory(state)
    assert_equal(page.content[0], Header("You kept the lights on"))
    assert_equal(page.content[1], Text("Tester, you cleared all 10 years."))


def test_build_routes() -> None:
    """
    Tests the five build routes. Each one should spend the right budget and set
    the right online year for its plant type.

    Returns:
        None: Each check prints its own result through assert_equal.
    """
    state = make_test_state()
    build_coal(state, "1")
    assert_equal((state.budget, len(state.plants), state.plants[-1].online_year), (550, 6, 2))

    state = make_test_state()
    build_gas(state, "1")
    assert_equal((state.budget, len(state.plants), state.plants[-1].kind), (580, 6, "Gas"))

    state = make_test_state()
    build_solar(state, "3")
    assert_equal((state.budget, len(state.plants), state.plants[-1].online_year), (400, 8, 2))

    state = make_test_state()
    build_wind(state, "1")
    assert_equal((state.budget, len(state.plants), state.plants[-1].online_year), (570, 6, 3))

    state = make_test_state()
    build_nuclear(state, "1")
    assert_equal((state.budget, len(state.plants), state.plants[-1].online_year), (300, 6, 4))

    state = make_test_state()
    page = build_nuclear(state, "2")
    assert_equal((state.budget, len(state.plants)), (700, 5))
    assert_equal(page.content[0], Header("Purchase failed"))


def test_game_flow_routes() -> None:
    """
    Tests the routes that change the game: start_game, retire_plant, run_year,
    and advance_year.

    Returns:
        None: Each check prints its own result through assert_equal.
    """
    # start_game resets everything and cleans up the name
    state = make_test_state(budget=5, year=7)
    state.plants = []
    state.message = "old"
    page = start_game(state, "  Sam  ", True)
    assert_equal((state.player_name, state.hard_mode), ("Sam", True))
    assert_equal((state.year, state.budget, len(state.plants), state.message), (1, 700, 5, ""))
    assert_equal(page.state is state, True)
    start_game(state, "   ", False)
    assert_equal((state.player_name, state.hard_mode), ("Operator", False))

    # retire_plant removes one online plant, but never one under construction
    state = make_test_state()
    retire_plant(state, "Coal")
    assert_equal(len(state.plants), 4)
    assert_equal(state.message, "Retired 1 Coal.")
    retire_plant(state, "Nuclear")
    assert_equal(len(state.plants), 4)
    assert_equal(state.message, "No online Nuclear to retire.")
    state = make_test_state()
    state.plants = [Plant("Coal", 300, 150, 3)]
    retire_plant(state, "Coal")
    assert_equal(len(state.plants), 1)
    assert_equal(state.message, "No online Coal to retire.")

    # run_year: a passing year
    state = make_test_state()
    page = run_year(state)
    assert_equal(page.content[0], Header("Year 1 cleared"))
    assert_equal((state.shortfall_hours, state.emissions, state.event), (0, 28320, "Heat wave"))

    # run_year: a blackout
    state = make_test_state(year=4)
    page = run_year(state)
    assert_equal(page.content[0], Header("Game over"))
    assert_equal((state.shortfall_hours, state.event), (3, "Plant outage"))
    assert_equal(state.message[:9], "Blackout.")

    # run_year: lights stay on but there is too much CO2
    state = make_test_state()
    state.plants.append(Plant("Coal", 300, 150, 1))
    state.plants.append(Plant("Coal", 300, 150, 1))
    page = run_year(state)
    assert_equal(page.content[0], Header("Game over"))
    assert_equal(state.shortfall_hours, 0)
    assert_equal(state.emissions, 41280)
    assert_equal(state.message[:20], "The lights stayed on")

    # run_year: clearing the final year wins
    state = make_test_state(year=10)
    state.plants = [Plant("Nuclear", 500, 400, 1) for _ in range(5)]
    page = run_year(state)
    assert_equal(page.content[0], Header("You kept the lights on"))

    # advance_year adds income and announces new plants
    state = make_test_state()
    state.plants.append(Plant("Nuclear", 500, 400, 2))
    page = advance_year(state)
    assert_equal((state.year, state.budget), (2, 1050))
    assert_equal(state.message, "New this year, Nuclear came online.")
    assert_equal(page.state is state, True)
    advance_year(state)
    assert_equal((state.year, state.budget), (3, 1400))
    assert_equal(state.message, "No new plants came online this year.")
    state = make_test_state(hard_mode=True)
    advance_year(state)
    assert_equal(state.budget, 1000)


def run_all_tests() -> None:
    """
    Runs every unit test group. The results print to the console when the program starts.

    Returns:
        None: This function only runs the tests.
    """
    test_data_helpers()
    test_simulate_day()
    test_display_helpers()
    test_try_to_build()
    test_page_routes()
    test_build_routes()
    test_game_flow_routes()


run_all_tests()


start_server(State("Operator", 1, START_BUDGET, [], False, 0, 0, EVENTS[0], ""))
