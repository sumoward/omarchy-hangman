"""Offline, kid-safe word lists for Omarchy Hangman.

Every entry is ``(word, hint)``. Words use A-Z only so they can be guessed
letter by letter on any keyboard layout. No network access is ever needed.
"""

from __future__ import annotations

import random
from collections.abc import Iterable

# fmt: off
WORD_LISTS: dict[str, tuple[tuple[str, str], ...]] = {
    "animals": (
        ("CAT", "A small pet that purrs"), ("DOG", "A loyal pet that barks"),
        ("OWL", "A wise bird awake at night"), ("FOX", "A clever orange wild dog"),
        ("BEE", "A buzzing insect that makes honey"), ("FROG", "It hops and croaks by a pond"),
        ("BEAR", "A big furry forest animal"), ("WOLF", "A wild dog that hunts in a pack"),
        ("DEER", "A swift woodland animal with antlers"), ("DUCK", "It quacks and swims on a pond"),
        ("HORSE", "You can ride it; it neighs"), ("SHEEP", "It gives us wool"),
        ("MOUSE", "A tiny rodent that squeaks"), ("SNAIL", "It carries its house on its back"),
        ("WHALE", "The largest mammal in the ocean"), ("OTTER", "A playful river swimmer"),
        ("RABBIT", "Long ears, loves carrots"), ("TURTLE", "A reptile with a hard shell"),
        ("BADGER", "A striped woodland burrower"), ("FALCON", "One of the fastest diving birds"),
        ("PENGUIN", "A flightless bird that swims"), ("GIRAFFE", "The tallest land animal"),
        ("DOLPHIN", "A clever sea mammal"), ("OCTOPUS", "It has eight arms"),
        ("ELEPHANT", "It has a trunk and big ears"), ("HEDGEHOG", "A small animal covered in spines"),
        ("KANGAROO", "It carries its baby in a pouch"), ("SQUIRREL", "A bushy-tailed tree climber"),
        ("BUTTERFLY", "It starts life as a caterpillar"), ("CROCODILE", "A big reptile with snapping jaws"),
        ("CHAMELEON", "A lizard that changes colour"), ("FLAMINGO", "A tall pink wading bird"),
    ),
    "food": (
        ("EGG", "A hen lays it"), ("PIE", "Filling baked inside pastry"),
        ("JAM", "Sweet fruit spread on toast"), ("CAKE", "A birthday treat with candles"),
        ("SOUP", "A warm liquid meal in a bowl"), ("PEAR", "A sweet bell-shaped fruit"),
        ("PLUM", "A juicy purple stone fruit"), ("CORN", "Yellow kernels on a cob"),
        ("APPLE", "A crunchy fruit, red or green"), ("BREAD", "Baked from flour, sliced for toast"),
        ("PIZZA", "Flat, cheesy, with toppings"), ("HONEY", "Bees make this sweet food"),
        ("PASTA", "Italian noodles of many shapes"), ("MANGO", "A sweet tropical yellow-orange fruit"),
        ("BANANA", "A yellow curved fruit"), ("CARROT", "An orange vegetable rabbits love"),
        ("CHEESE", "Made from milk, mice love it"), ("POTATO", "A vegetable that grows underground"),
        ("ORANGE", "A round citrus fruit and a colour"), ("MUFFIN", "A small round baked cake"),
        ("WAFFLE", "A crisp grid-patterned breakfast cake"), ("NOODLE", "A long thin strip of cooked dough"),
        ("PANCAKE", "Flat and round, great with syrup"), ("AVOCADO", "A creamy green fruit with a big stone"),
        ("POPCORN", "Puffed maize eaten at the cinema"), ("APRICOT", "A soft golden summer fruit"),
        ("SANDWICH", "Filling between two slices"), ("BROCCOLI", "A green vegetable shaped like a tiny tree"),
        ("CHOCOLATE", "A sweet brown treat from cocoa"), ("BLUEBERRY", "A tiny dark-blue summer berry"),
        ("STRAWBERRY", "A red berry with seeds outside"), ("WATERMELON", "A huge green melon with red flesh"),
    ),
    "nature": (
        ("SUN", "It lights up the day"), ("DEW", "Morning water drops on grass"),
        ("FOG", "Low cloud near the ground"), ("RAIN", "Water falling from clouds"),
        ("TREE", "It has a trunk, branches and leaves"), ("LEAF", "The flat green part of a plant"),
        ("WIND", "Moving air you can feel"), ("MOSS", "Soft green carpet on damp rocks"),
        ("RIVER", "Water flowing to the sea"), ("OCEAN", "A huge body of salt water"),
        ("STONE", "A small piece of rock"), ("CLOUD", "Floating mist in the sky"),
        ("STORM", "Heavy rain, wind and thunder"), ("FROST", "White ice crystals on cold mornings"),
        ("FLOWER", "The colourful part of a plant"), ("FOREST", "A place full of trees"),
        ("MEADOW", "A field of grass and wild flowers"), ("ISLAND", "Land surrounded by water"),
        ("BREEZE", "A gentle wind"), ("CANYON", "A deep valley carved by a river"),
        ("GLACIER", "A slow-moving river of ice"), ("RAINBOW", "Colours in the sky after rain"),
        ("THUNDER", "The loud rumble after lightning"), ("VOLCANO", "A mountain that can erupt"),
        ("MOUNTAIN", "A very tall hill with a peak"), ("SUNLIGHT", "Warm rays shining from the sun"),
        ("SNOWFLAKE", "A tiny ice crystal, each one unique"), ("WATERFALL", "Water tumbling over a cliff"),
        ("LIGHTNING", "A bright flash in a thunderstorm"), ("WILDERNESS", "Untamed natural land"),
    ),
    "school": (
        ("PEN", "You write with ink"), ("MAP", "A drawing of places and roads"),
        ("ART", "Drawing, painting and making things"), ("BOOK", "Pages you read"),
        ("DESK", "A table for working at"), ("QUIZ", "A short set of questions"),
        ("MATH", "Numbers, shapes and sums"), ("BELL", "It rings when class starts or ends"),
        ("RULER", "It measures straight lines"), ("STORY", "A tale with a beginning and an end"),
        ("CHALK", "White stick for writing on a blackboard"), ("GLOBE", "A round model of the Earth"),
        ("PENCIL", "You sharpen it to write"), ("CRAYON", "A coloured wax stick for drawing"),
        ("NUMBER", "One, two, three are examples"), ("ERASER", "It rubs out pencil mistakes"),
        ("RECESS", "Break time for playing outside"), ("PUZZLE", "A problem you solve for fun"),
        ("TEACHER", "The person who helps you learn"), ("LIBRARY", "A place full of books to borrow"),
        ("SCIENCE", "Experiments and asking how things work"), ("HISTORY", "Learning about the past"),
        ("SPELLING", "Putting letters in the right order"), ("BACKPACK", "You carry your school things in it"),
        ("NOTEBOOK", "Blank pages for your notes"), ("HOMEWORK", "School work done at home"),
        ("GEOGRAPHY", "Maps, countries and rivers"), ("CLASSROOM", "The room where lessons happen"),
        ("PLAYGROUND", "Where you play at break time"), ("DICTIONARY", "A book that explains words"),
    ),
    "science": (
        ("ION", "An atom with an electric charge"), ("GAS", "A state of matter that fills any container"),
        ("ATOM", "The tiny building block of matter"), ("MOON", "It orbits Earth and shines at night"),
        ("CELL", "The tiny unit inside every living thing"), ("HEAT", "Energy that makes things warm"),
        ("ORBIT", "The path a planet takes round a star"), ("LASER", "A focused beam of light"),
        ("ROBOT", "A machine that can do tasks"), ("PRISM", "Glass that splits white light into colours"),
        ("SOUND", "Vibrations that travel to our ears"), ("LIGHT", "Energy that lets our eyes see"),
        ("MAGNET", "It attracts iron and steel"), ("PLANET", "Earth is one; Mars is another"),
        ("ROCKET", "It blasts off into space"), ("FOSSIL", "Ancient remains turned to stone"),
        ("OXYGEN", "The gas in air that we breathe"), ("PROTON", "A positively charged particle in an atom"),
        ("GRAVITY", "The force that pulls things down"), ("VOLTAGE", "Electrical push, measured in volts"),
        ("CIRCUIT", "A closed loop that electricity flows around"), ("CRYSTAL", "A solid with neat repeating shapes"),
        ("COMPUTER", "A machine that runs programs"), ("MOLECULE", "Two or more atoms bonded together"),
        ("TELESCOPE", "It makes distant stars look closer"), ("ASTRONAUT", "A person who travels in space"),
        ("MICROSCOPE", "It makes tiny things look big"), ("LABORATORY", "A room for experiments"),
        ("EXPERIMENT", "A test to find out how something works"), ("ELECTRICITY", "Power that lights our homes"),
    ),
    "places": (
        ("BAY", "A curved inlet of the sea"), ("ZOO", "A park where animals live and visit"),
        ("PARK", "Green space with swings and paths"), ("FARM", "Crops and animals are raised here"),
        ("PORT", "A town where cargo ships dock"), ("PIER", "A walkway built out over the sea"),
        ("BEACH", "Sand beside the sea"), ("PLAZA", "An open public square in a town"),
        ("TOWER", "A tall narrow building"), ("CLIFF", "A steep rock face by the sea"),
        ("CASTLE", "A king or queen might live here"), ("BRIDGE", "It crosses a river or road"),
        ("MARKET", "Stalls selling food and goods"), ("MUSEUM", "Old and interesting things on display"),
        ("GARDEN", "Flowers and vegetables grow here"), ("BAKERY", "Bread and cakes are made here"),
        ("DUBLIN", "The capital city of Ireland"), ("ISLAND", "Land surrounded by water"),
        ("AIRPORT", "Planes take off and land here"), ("VILLAGE", "Smaller than a town"),
        ("HARBOUR", "Boats shelter here"), ("STATION", "Trains stop here"),
        ("THEATRE", "Plays are performed on its stage"), ("LIBRARY", "A place full of books to borrow"),
        ("AQUARIUM", "A building with tanks of sea creatures"), ("MOUNTAIN", "High rocky peak above the valleys"),
        ("LIGHTHOUSE", "It warns ships away from rocks"), ("PLAYGROUND", "Swings, slides and climbing frames"),
        ("OBSERVATORY", "A domed building for watching the stars"), ("COUNTRYSIDE", "Fields, lanes and quiet villages"),
    ),
    "space": (
        ("SUN", "The star at the centre of our solar system"), ("SKY", "The dome of air and stars above us"),
        ("MOON", "Earth's natural rocky satellite"), ("STAR", "A giant glowing ball of hot gas"),
        ("MARS", "The rusty red fourth planet"), ("VOID", "Empty space between the stars"),
        ("COMET", "An icy space visitor with a glowing tail"), ("ORBIT", "The curved path around a planet or star"),
        ("EARTH", "Our blue home world"), ("VENUS", "The brightest and hottest planet"),
        ("SATURN", "The golden ringed gas giant"), ("METEOR", "A bright shooting star in the sky"),
        ("GALAXY", "Billions of stars spinning together"), ("NEBULA", "A glowing cloud of dust and starlight"),
        ("CRATER", "A bowl-shaped pit on the moon"), ("QUASAR", "A distant blazing beacon in deep space"),
        ("JUPITER", "The largest planet in the solar system"), ("ECLIPSE", "When one world casts its shadow on another"),
        ("MERCURY", "The smallest planet closest to the sun"), ("NEPTUNE", "A stormy deep-blue ice giant"),
        ("ASTEROID", "A rocky minor planet orbiting the sun"), ("UNIVERSE", "All of space, time, stars and galaxies"),
        ("STARSHIP", "A vessel built to cross between stars"), ("SATELLITE", "An object circling a planet"),
        ("SPACECRAFT", "A vehicle built to travel beyond Earth"), ("EXOPLANET", "A planet orbiting a distant star"),
        ("CONSTELLATION", "A pattern of stars named in the night sky"),
    ),
    "sports": (
        ("RUN", "Moving swiftly on foot"), ("SKI", "Gliding down snowy slopes"),
        ("ROW", "Pulling oars across the water"), ("GOLF", "Hitting a small ball into a distant hole"),
        ("SWIM", "Propelling yourself through water"), ("GOAL", "Scoring point between two posts"),
        ("RACE", "A contest of speed"), ("JUDO", "A martial art of balance and throws"),
        ("RUGBY", "Oval-ball team game of tries and tackles"), ("CHESS", "Classic board game of kings and knights"),
        ("SKATE", "Gliding on ice or wheels"), ("CYCLE", "Riding a bicycle along road or track"),
        ("TENNIS", "Racket game played over a net"), ("SOCCER", "Football played with feet and a round ball"),
        ("HOCKEY", "Fast team sport played with curved sticks"), ("BOXING", "Ring sport with padded gloves"),
        ("ROWING", "Racing sleek boats with oars"), ("KARATE", "Martial art of crisp strikes and blocks"),
        ("HURLING", "Fast Irish field game with ash hurley and sliotar"), ("CRICKET", "Bat-and-ball sport with wickets and overs"),
        ("ARCHERY", "Shooting arrows at a ringed target"), ("SAILING", "Harnessing the wind across open water"),
        ("CYCLING", "Racing or touring on two wheels"), ("SWIMMING", "Racing strokes down lanes of a pool"),
        ("FOOTBALL", "Classic team ball game with goals"), ("ATHLETICS", "Track and field running, jumping and throwing"),
        ("BASKETBALL", "Dribbling and shooting through a high hoop"), ("GYMNASTICS", "Vaults, beams, bars and tumbling"),
        ("BADMINTON", "Racket game played with a feathered shuttlecock"), ("VOLLEYBALL", "Volleying a ball cleanly over a high net"),
    ),
    "general": (
        ("KEY", "It unlocks a door"), ("HAT", "You wear it on your head"),
        ("CUP", "You drink tea or cocoa from it"), ("LAMP", "It brightens a desk or room"),
        ("BOAT", "It floats across lakes and rivers"), ("KITE", "It flies high on a windy string"),
        ("CLOCK", "It tells the time"), ("CHAIR", "You sit on it"),
        ("QUILT", "A warm stitched blanket for a bed"), ("WHEEL", "A round rim that rolls smoothly"),
        ("WINDOW", "You look through it to see outside"), ("PUZZLE", "Pieces that fit together, or a riddle"),
        ("BRIDGE", "A structure spanning a gap"), ("CANDLE", "Wax and a wick that gives a soft flame"),
        ("BICYCLE", "Two wheels, pedals, no engine"), ("MYSTERY", "Something puzzling to solve"),
        ("JOURNEY", "Travelling from one place to another"), ("LANTERN", "A portable light with a handle"),
        ("COMPASS", "It points north"), ("WHISTLE", "Blow it to make a bright clear note"),
        ("UMBRELLA", "It keeps the rain off you"), ("BIRTHDAY", "The day you turn a year older"),
        ("TREASURE", "Hidden gold and jewels"), ("KEYBOARD", "You type on it"),
        ("CALENDAR", "It shows days, weeks and months"), ("BACKPACK", "A sturdy bag worn on both shoulders"),
        ("ADVENTURE", "An exciting journey or quest"), ("FRIENDSHIP", "Being kind and loyal to a friend"),
        ("TELESCOPE", "An optical tube for distant views"), ("WATERCOLOUR", "Gentle translucent paint mixed with water"),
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
    exclude: Iterable[str] | None = None,
) -> tuple[str, str, str]:
    """Pick ``(word, hint, category)``. ``category=None`` means any.

    Pass recent words in *exclude* from oldest to newest. If all candidates
    are excluded, still avoid the newest word when possible.
    """
    rng = rng or random.Random()
    chosen = category or rng.choice(categories())
    pool = pool_for(chosen, difficulty)
    if exclude:
        recent = [w.strip().upper() for w in exclude]
        blocked = set(recent)
        filtered = tuple(entry for entry in pool if entry[0] not in blocked)
        if filtered:
            pool = filtered
        elif recent:
            pool = tuple(entry for entry in pool if entry[0] != recent[-1]) or pool
    word, hint = rng.choice(pool)
    return word, hint, chosen
