# T05
# common english nouns for way 1 rules, for example "Use the word river."
# the filter at the bottom removes double-letter words (book, apple) and repeats

RAW = [
    # animals
    "dog", "cat", "horse", "cow", "pig", "sheep", "goat", "mouse", "rat", "lion",
    "tiger", "bear", "wolf", "fox", "deer", "zebra", "camel", "monkey", "panda", "koala",
    "donkey", "mule", "bison", "moose", "otter", "beaver", "badger", "skunk", "lizard", "snake",
    "turtle", "toad", "frog", "whale", "shark", "dolphin", "seal", "walrus", "octopus", "squid",
    "crab", "lobster", "shrimp", "salmon", "trout", "tuna", "cod", "eel", "snail", "worm",
    "spider", "ant", "wasp", "moth", "beetle", "fly", "cricket", "lamb", "pony", "calf",

    # birds
    "eagle", "hawk", "owl", "crow", "robin", "sparrow", "pigeon", "duck", "swan", "goose",
    "turkey", "chicken", "hen", "parrot", "penguin", "pelican", "falcon", "raven", "stork", "crane",
    "heron", "finch", "wren", "dove", "gull", "ostrich", "flamingo", "vulture", "magpie", "lark",

    # food
    "bread", "rice", "pasta", "soup", "salad", "cake", "pie", "biscuit", "cracker", "sandwich",
    "pizza", "burger", "noodle", "egg", "bacon", "ham", "sausage", "steak", "fish", "chicken",
    "potato", "tomato", "onion", "garlic", "carrot", "pepper", "corn", "bean", "lentil", "cabbage",
    "lettuce", "spinach", "mushroom", "pumpkin", "melon", "grape", "lemon", "orange", "banana", "mango",
    "peach", "pear", "plum", "cherry", "apricot", "olive", "almond", "walnut", "peanut", "honey",
    "sugar", "salt", "flour", "cream", "yogurt", "jam", "syrup", "vinegar", "spice", "cinnamon",

    # drinks and kitchen
    "water", "juice", "milk", "tea", "cocoa", "lemonade", "kettle", "pan", "pot", "plate",
    "bowl", "cup", "mug", "fork", "knife", "spoon", "oven", "stove", "fridge", "sink",
    "tray", "jar", "lid", "napkin", "apron", "ladle", "whisk", "grater", "toaster", "blender",

    # home
    "house", "home", "room", "roof", "window", "floor", "ceiling", "stair", "chair", "table",
    "sofa", "bed", "desk", "shelf", "lamp", "candle", "clock", "carpet", "rug", "curtain",
    "blanket", "towel", "soap", "brush", "comb", "bucket", "basket", "drawer", "cupboard", "wardrobe",
    "garden", "fence", "gate", "porch", "garage", "attic", "kitchen", "bathroom", "bedroom", "hallway",
    "chimney", "balcony", "doorway", "key", "lock", "hook", "vase", "frame", "cushion", "mat",

    # clothes and things we carry
    "shirt", "jacket", "coat", "sweater", "scarf", "glove", "hat", "cap", "boot", "shoe",
    "sock", "belt", "skirt", "trouser", "jeans", "pocket", "button", "zipper", "sleeve", "collar",
    "umbrella", "wallet", "purse", "bag", "backpack", "suitcase", "watch", "ring", "necklace", "bracelet",
    "helmet", "uniform", "costume", "pajama", "sandal", "slipper", "apron", "vest", "hood", "mitten",

    # nature and land
    "river", "lake", "ocean", "sea", "pond", "stream", "creek", "island", "beach", "coast",
    "mountain", "valley", "forest", "desert", "meadow", "field", "cave", "canyon", "cliff", "volcano",
    "glacier", "swamp", "marsh", "jungle", "prairie", "plain", "hilltop", "dune", "rock", "stone",
    "pebble", "sand", "soil", "mud", "dust", "clay", "crystal", "gem", "pearl", "shore",
    "wave", "tide", "bay", "harbour", "lagoon", "waterfall", "spring", "well", "path", "trail",

    # weather and sky
    "rain", "snow", "wind", "storm", "cloud", "fog", "mist", "frost", "ice", "hail",
    "thunder", "lightning", "rainbow", "sun", "moon", "star", "planet", "comet", "galaxy", "sky",
    "sunrise", "sunset", "dawn", "dusk", "shadow", "light", "heat", "breeze", "drizzle", "sleet",

    # plants
    "tree", "flower", "rose", "tulip", "daisy", "lily", "orchid", "sunflower", "cactus", "fern",
    "moss", "vine", "bush", "hedge", "leaf", "branch", "root", "trunk", "bark", "seed",
    "petal", "stem", "thorn", "bamboo", "oak", "maple", "pine", "willow", "cedar", "palm",
    "herb", "mint", "basil", "ivy", "clover", "weed", "acorn", "cone", "blossom", "orchard",

    # city and buildings
    "city", "town", "village", "street", "road", "avenue", "bridge", "tunnel", "tower", "castle",
    "palace", "temple", "church", "museum", "library", "school", "hospital", "bank", "market", "shop",
    "bakery", "factory", "farm", "barn", "stable", "station", "airport", "park", "square",
    "fountain", "statue", "monument", "stadium", "theatre", "cinema", "hotel", "cafe", "restaurant", "prison",
    "corner", "sidewalk", "alley", "parking", "garage", "plaza", "warehouse", "lighthouse", "cabin", "hut",

    # transport
    "car", "bus", "train", "tram", "truck", "van", "taxi", "bicycle", "motorcycle", "scooter",
    "boat", "ship", "canoe", "kayak", "yacht", "ferry", "submarine", "plane", "jet", "helicopter",
    "rocket", "wagon", "cart", "sled", "wheel", "engine", "tire", "anchor", "sail", "paddle",
    "ticket", "map", "compass", "route", "journey", "voyage", "passenger", "driver", "pilot", "sailor",

    # tools and materials
    "hammer", "nail", "screw", "saw", "drill", "ladder", "rope", "chain", "wire", "shovel",
    "rake", "axe", "needle", "thread", "string", "tape", "glue", "ruler", "scissors", "brick",
    "wood", "metal", "iron", "steel", "copper", "silver", "gold", "plastic", "rubber", "cotton",
    "wool", "silk", "leather", "paper", "cardboard", "cement", "marble", "granite", "timber", "plank",

    # school and office
    "book", "pen", "pencil", "eraser", "notebook", "folder", "envelope", "stamp", "chalk", "board",
    "lesson", "teacher", "student", "classroom", "exam", "homework", "dictionary", "atlas", "globe", "diary",
    "calendar", "printer", "stapler", "magazine", "journal", "poster", "label", "badge", "card", "page",

    # people and jobs
    "baker", "farmer", "doctor", "nurse", "dentist", "chef", "cook", "waiter", "artist", "painter",
    "singer", "dancer", "actor", "writer", "author", "poet", "builder", "plumber", "carpenter", "engineer",
    "scientist", "lawyer", "judge", "soldier", "guard", "captain", "king", "queen", "prince", "knight",
    "mayor", "neighbor", "friend", "stranger", "visitor", "tourist", "child", "baby", "parent", "uncle",
    "aunt", "cousin", "grandfather", "grandmother", "farmer", "fisher", "hunter", "miner", "sailor", "tailor",

    # music, art and play
    "music", "song", "drum", "guitar", "piano", "violin", "flute", "trumpet", "harp", "bell",
    "melody", "rhythm", "concert", "band", "choir", "stage", "curtain", "painting", "picture", "photo",
    "sculpture", "pottery", "canvas", "crayon", "paint", "story", "poem", "novel", "fable", "legend",
    "game", "puzzle", "toy", "doll", "kite", "ball", "chess", "card", "dice", "marble",
    "football", "tennis", "golf", "hockey", "soccer", "rugby", "swimming", "skating", "racket", "trophy",

    # technology
    "phone", "computer", "laptop", "tablet", "screen", "keyboard", "camera", "radio", "speaker", "cable",
    "battery", "robot", "machine", "motor", "sensor", "signal", "network", "website", "email", "password",
    "software", "program", "server", "router", "charger", "remote", "microphone", "monitor", "satellite", "antenna",

    # time and events
    "morning", "evening", "night", "noon", "midnight", "week", "month", "year", "season", "summer",
    "winter", "autumn", "holiday", "birthday", "festival", "party", "wedding", "picnic", "parade", "carnival",
    "meeting", "lunch", "dinner", "breakfast", "supper", "weekend", "century", "moment", "hour", "minute",

    # body (neutral parts)
    "hand", "finger", "thumb", "arm", "elbow", "shoulder", "knee", "foot", "toe", "ankle",
    "head", "face", "nose", "mouth", "lip", "tongue", "tooth", "ear", "eye", "hair",
    "beard", "chin", "cheek", "forehead", "neck", "wrist", "palm", "heel", "brain", "heart",

    # containers and everyday objects
    "box", "crate", "barrel", "bottle", "can", "tin", "sack", "pouch", "chest", "trunk",
    "mirror", "pillow", "sheet", "quilt", "ribbon", "rope", "coin", "note", "gift", "parcel",
    "flag", "banner", "sign", "lantern", "torch", "match", "candle", "fan", "heater", "bench",
    "swing", "slide", "tent", "hammock", "compass", "telescope", "binocular", "magnet", "spring", "feather",

    # shapes, ideas and other common nouns
    "circle", "square", "triangle", "line", "edge", "center", "side", "top", "bottom", "middle",
    "idea", "plan", "dream", "goal", "habit", "choice", "chance", "reason", "answer", "question",
    "secret", "surprise", "promise", "memory", "luck", "hope", "joy", "fear", "courage", "patience",
    "voice", "noise", "silence", "echo", "smell", "taste", "touch", "color", "shape", "size",
    "price", "cost", "money", "coin", "trade", "market", "job", "task", "skill", "hobby",

    # more animals and food
    "hamster", "rhino", "hippo", "giraffe", "leopard", "cheetah", "jaguar", "gorilla", "lemur", "sloth",
    "hedgehog", "mole", "bat", "hare", "lynx", "panther", "reindeer", "yak", "llama", "alpaca",
    "jellyfish", "starfish", "oyster", "clam", "sardine", "herring", "butterfly", "dragonfly", "ladybug", "grasshopper",
    "pancake", "waffle", "omelet", "porridge", "cereal", "dumpling", "taco", "burrito", "kebab", "curry",
    "pickle", "raisin", "fig", "kiwi", "lime", "papaya", "coconut", "avocado", "cucumber",
    "radish", "turnip", "celery", "parsley", "ginger", "nutmeg", "vanilla", "custard", "pudding", "toast",

    # more places and things
    "island", "peninsula", "plateau", "ridge", "summit", "slope", "gorge", "delta", "estuary", "reef",
    "orchid", "garden", "courtyard", "patio", "terrace", "pantry", "cellar", "studio", "workshop", "office",
    "kiosk", "pharmacy", "bookshop", "gallery", "arena", "harbour", "pier", "dock", "canal", "highway",
    "junction", "roundabout", "crosswalk", "platform", "runway", "terminal", "depot", "garage", "hangar", "marina",
    "blanket", "duvet", "mattress", "wardrobe", "dresser", "stool", "armchair", "bookcase", "cradle", "crib",
    "teapot", "saucer", "goblet", "pitcher", "skillet", "colander", "funnel", "sieve", "thermos", "lunchbox",

    # more objects and work
    "broom", "mop", "sponge", "duster", "detergent", "bleach", "candlestick", "doormat", "postcard", "brochure",
    "pamphlet", "receipt", "passport", "coupon", "voucher",
    "clipboard", "binder", "marker", "highlighter", "sharpener", "protractor", "calculator", "abacus", "blackboard", "whiteboard",
    "violinist", "drummer", "guitarist", "pianist", "conductor", "composer", "sculptor", "potter", "weaver", "jeweler",
    "librarian", "cashier", "mechanic", "electrician", "firefighter", "astronaut", "architect", "gardener", "shepherd", "beekeeper",
    "harvest", "orchestra", "symphony", "lullaby", "anthem", "chorus", "banjo", "cello", "clarinet", "tuba",
]

# words that sound like instruction words, so a rule like "Use the word paragraph" would confuse
BANNED = {"line", "page", "note", "sign", "label", "story", "poem", "novel", "answer", "question"}


def has_double(word):
    # true if the same letter comes twice in a row, for example book or apple
    return any(a == b for a, b in zip(word, word[1:]))


# final list: no double letters, no banned words, no repeats, sorted a to z
WORDS = sorted({w for w in RAW if not has_double(w) and w not in BANNED})
