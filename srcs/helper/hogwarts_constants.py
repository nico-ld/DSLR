HOUSES: tuple[str, ...] = (
    "Gryffindor",
    "Hufflepuff",
    "Ravenclaw",
    "Slytherin",
)

HOUSES_COLORS: dict[str, str] = {
    "Gryffindor": "red",
    "Hufflepuff": "gold",
    "Ravenclaw": "blue",
    "Slytherin": "green"
}

FEATURES: tuple[str, ...] = (
    "Arithmancy",
    "Astronomy",
    "Herbology",
    "Defense Against the Dark Arts",
    "Divination",
    "Muggle Studies",
    "Ancient Runes",
    "History of Magic",
    "Transfiguration",
    "Potions",
    "Care of Magical Creatures",
    "Charms",
    "Flying",
)

# Only the features that carry information about the houses are kept:
# - "Defense Against the Dark Arts" is an exact copy of "Astronomy"
#   (Defense = -Astronomy / 100 in the dataset);
# - "Arithmancy" and "Care of Magical Creatures" do not separate the houses.
# You cheeky dataset creators, i'll find where you live
OPTIMIZED_FEATURES: tuple[str, ...] = (
    "Astronomy",
    "Herbology",
    "Divination",
    "Muggle Studies",
    "Ancient Runes",
    "History of Magic",
    "Transfiguration",
    "Potions",
    "Charms",
    "Flying",
)
