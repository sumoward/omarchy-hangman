"""Offline, kid-safe word lists for Omarchy Hangman.

Every entry is ``(word, hint)``. Words use A-Z only so they can be guessed
letter by letter on any keyboard layout. No network access is ever needed.
"""

from __future__ import annotations

import random

# fmt: off
WORD_LISTS: dict[str, tuple[tuple[str, str], ...]] = {
    "animals": (
        ("CAT", "A small pet that purrs"), ("DOG", "A loyal pet that barks"),
        ("FROG", "It hops and croaks by a pond"), ("BEAR", "A big furry forest animal"),
        ("HORSE", "You can ride it; it neighs"), ("SHEEP", "It gives us wool"),
        ("RABBIT", "Long ears, loves carrots"), ("PENGUIN", "A flightless bird that swims"),
        ("GIRAFFE", "The tallest land animal"), ("ELEPHANT", "It has a trunk and big ears"),
        ("DOLPHIN", "A clever sea mammal"), ("OCTOPUS", "It has eight arms"),
        ("BUTTERFLY", "It starts life as a caterpillar"), ("HEDGEHOG", "A small animal covered in spines"),
        ("KANGAROO", "It carries its baby in a pouch"), ("CROCODILE", "A big reptile with snapping jaws"),
        ("OWL", "A wise bird awake at night"), ("FOX", "A clever orange wild dog"),
        ("MOUSE", "A tiny rodent that squeaks"), ("SNAIL", "It carries its house on its back"),
    ),
    "food": (
        ("EGG", "A hen lays it"), ("CAKE", "A birthday treat with candles"),
        ("APPLE", "A crunchy fruit, red or green"), ("BREAD", "Baked from flour, sliced for toast"),
        ("PIZZA", "Flat, cheesy, with toppings"), ("BANANA", "A yellow curved fruit"),
        ("CARROT", "An orange vegetable rabbits love"), ("CHEESE", "Made from milk, mice love it"),
        ("PANCAKE", "Flat and round, great with syrup"), ("STRAWBERRY", "A red berry with seeds outside"),
        ("CHOCOLATE", "A sweet brown treat from cocoa"), ("SANDWICH", "Filling between two slices"),
        ("POTATO", "A vegetable that grows underground"), ("ORANGE", "A round citrus fruit and a colour"),
        ("HONEY", "Bees make this sweet food"), ("SOUP", "A warm liquid meal in a bowl"),
        ("PASTA", "Italian noodles of many shapes"), ("MUFFIN", "A small round baked cake"),
    ),
    "nature": (
        ("SUN", "It lights up the day"), ("RAIN", "Water falling from clouds"),
        ("TREE", "It has a trunk, branches and leaves"), ("RIVER", "Water flowing to the sea"),
        ("MOUNTAIN", "A very tall hill with a peak"), ("RAINBOW", "Colours in the sky after rain"),
        ("FLOWER", "The colourful part of a plant"), ("FOREST", "A place full of trees"),
        ("OCEAN", "A huge body of salt water"), ("THUNDER", "The loud rumble after lightning"),
        ("SNOWFLAKE", "A tiny ice crystal, each one unique"), ("VOLCANO", "A mountain that can erupt"),
        ("MEADOW", "A field of grass and wild flowers"), ("ISLAND", "Land surrounded by water"),
        ("BREEZE", "A gentle wind"), ("WATERFALL", "Water tumbling over a cliff"),
        ("LEAF", "The flat green part of a plant"), ("STONE", "A small piece of rock"),
    ),
    "school": (
        ("PEN", "You write with ink"), ("BOOK", "Pages you read"),
        ("DESK", "A table for working at"), ("PENCIL", "You sharpen it to write"),
        ("TEACHER", "The person who helps you learn"), ("LIBRARY", "A place full of books to borrow"),
        ("BACKPACK", "You carry your school things in it"), ("NOTEBOOK", "Blank pages for your notes"),
        ("SCIENCE", "Experiments and asking how things work"), ("HISTORY", "Learning about the past"),
        ("GEOGRAPHY", "Maps, countries and rivers"), ("HOMEWORK", "School work done at home"),
        ("CLASSROOM", "The room where lessons happen"), ("PLAYGROUND", "Where you play at break time"),
        ("RULER", "It measures straight lines"), ("CRAYON", "A coloured wax stick for drawing"),
        ("STORY", "A tale with a beginning and an end"), ("NUMBER", "One, two, three are examples"),
    ),
    "science": (
        ("ATOM", "The tiny building block of matter"), ("ORBIT", "The path a planet takes round a star"),
        ("GRAVITY", "The force that pulls things down"), ("TELESCOPE", "It makes distant stars look closer"),
        ("MICROSCOPE", "It makes tiny things look big"), ("ELECTRICITY", "Power that lights our homes"),
        ("MAGNET", "It attracts iron and steel"), ("PLANET", "Earth is one; Mars is another"),
        ("ROCKET", "It blasts off into space"), ("COMPUTER", "A machine that runs programs"),
        ("ROBOT", "A machine that can do tasks"), ("FOSSIL", "Ancient remains turned to stone"),
        ("OXYGEN", "The gas in air that we breathe"), ("VOLTAGE", "Electrical push, measured in volts"),
        ("ASTRONAUT", "A person who travels in space"), ("LABORATORY", "A room for experiments"),
        ("MOON", "It orbits Earth and shines at night"), ("LASER", "A focused beam of light"),
    ),
    "places": (
        ("PARK", "Green space with swings and paths"), ("BEACH", "Sand beside the sea"),
        ("CASTLE", "A king or queen might live here"), ("BRIDGE", "It crosses a river or road"),
        ("MARKET", "Stalls selling food and goods"), ("MUSEUM", "Old and interesting things on display"),
        ("AIRPORT", "Planes take off and land here"), ("LIGHTHOUSE", "It warns ships away from rocks"),
        ("VILLAGE", "Smaller than a town"), ("HARBOUR", "Boats shelter here"),
        ("GARDEN", "Flowers and vegetables grow here"), ("STATION", "Trains stop here"),
        ("BAKERY", "Bread and cakes are made here"), ("THEATRE", "Plays are performed on its stage"),
        ("FARM", "Crops and animals are raised here"), ("ISLAND", "Land surrounded by water"),
        ("DUBLIN", "The capital city of Ireland"), ("LIBRARY", "A place full of books to borrow"),
    ),
    "general": (
        ("KEY", "It unlocks a door"), ("MAP", "It shows where places are"),
        ("CLOCK", "It tells the time"), ("CHAIR", "You sit on it"),
        ("WINDOW", "You look through it to see outside"), ("BICYCLE", "Two wheels, pedals, no engine"),
        ("UMBRELLA", "It keeps the rain off you"), ("BIRTHDAY", "The day you turn a year older"),
        ("TREASURE", "Hidden gold and jewels"), ("ADVENTURE", "An exciting journey or quest"),
        ("MYSTERY", "Something puzzling to solve"), ("FRIENDSHIP", "Being kind and loyal to a friend"),
        ("KEYBOARD", "You type on it"), ("CALENDAR", "It shows days, weeks and months"),
        ("PUZZLE", "Pieces that fit together, or a riddle"), ("JOURNEY", "Travelling from one place to another"),
        ("LANTERN", "A portable light with a handle"), ("COMPASS", "It points north"),
    ),
}
# fmt: on

DIFFICULTIES = ("easy", "medium", "hard")
MAX_WRONG = {"easy": 8, "medium": 6, "hard": 5}


def categories() -> tuple[str, ...]:
    """Return the available category names, sorted."""
    return tuple(sorted(WORD_LISTS))


def pool_for(category: str, difficulty: str) -> tuple[tuple[str, str], ...]:
    """Words in *category* suited to *difficulty* (by length).

    Easy favours short words, hard favours long ones. If a category has no
    word in the preferred band, the whole category is used so a game can
    always start.
    """
    if category not in WORD_LISTS:
        raise ValueError(
            f"unknown category {category!r}; choose from {', '.join(categories())}"
        )
    if difficulty not in DIFFICULTIES:
        raise ValueError(f"unknown difficulty {difficulty!r}")
    words = WORD_LISTS[category]
    if difficulty == "easy":
        band = tuple(w for w in words if len(w[0]) <= 5)
    elif difficulty == "medium":
        band = tuple(w for w in words if 5 <= len(w[0]) <= 7)
    else:
        band = tuple(w for w in words if len(w[0]) >= 7)
    return band or words


def choose_word(
    category: str | None = None,
    difficulty: str = "medium",
    rng: random.Random | None = None,
) -> tuple[str, str, str]:
    """Pick ``(word, hint, category)``. ``category=None`` means any."""
    rng = rng or random.Random()
    chosen = category or rng.choice(categories())
    word, hint = rng.choice(pool_for(chosen, difficulty))
    return word, hint, chosen
