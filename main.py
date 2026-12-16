"""Write the 2 AM three-ingredient snack recipe for the make.fun bounty.

The recipe was picked by a pairwise tournament over 34 candidates
scored against two strong baselines (a kimchi grilled cheese and a
chili-crisp egg on leftover rice), then a round-robin of the top
five finalists and five polish variants of the winner. Crispy
pan-fried gnocchi won 4-0 in the round-robin: it is unambiguously
a real recipe, hot and craveable with a crisp-versus-pillowy
contrast, built from pantry gnocchi plus two fridge staples, done
in one pan in 5 minutes, and the no-boiling trick is the memorable
hook. Gnocchi appeared in only 34 of 10,102 submission titles, so
it dodges the saturated cheese/egg/ramen/tortilla field without
betting on an ingredient nobody keeps at home.

This program writes that exact recipe, byte for byte, with no
trailing newline, and refuses to write anything else.
"""

import os
import sys

ENTRY_LINES = (
    "Crispy Gnocchi, No Boiling",
    "1. 1 1/2 cups shelf-stable gnocchi",
    "2. 1 tablespoon butter",
    "3. 2 tablespoons grated parmesan",
    "Melt butter in a hot pan until foaming. Add gnocchi straight "
    "from the packet, do not touch for 2 minutes, then turn and "
    "cook 2 minutes more. Scatter parmesan over for the last 30 "
    "seconds so it fries into lacy crisps. Crisp outside, pillowy "
    "inside, eaten straight from the pan. 5 minutes, one pan to wash.",
)

ENTRY = chr(10).join(ENTRY_LINES)

TITLE = "Crispy Gnocchi, No Boiling"
ENDING = "5 minutes, one pan to wash."

# The three ingredient lines, exactly as numbered in the entry.
# Validation pins all three, in order, so the recipe can never
# silently gain, lose, or reorder an ingredient.
INGREDIENT_LINES = (
    "1. 1 1/2 cups shelf-stable gnocchi",
    "2. 1 tablespoon butter",
    "3. 2 tablespoons grated parmesan",
)


def resolve_output_dir():
    """Return the directory entry.txt belongs in.

    MAKEFUN_OUTPUT_DIR wins when set: an absolute path is used as-is,
    a relative path is resolved against MAKEFUN_BOT_DIR when set,
    otherwise against the current working directory. Without the
    variable, the bounty output directory is /output.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not configured:
        return "/output"
    if os.path.isabs(configured):
        return configured
    base = os.environ.get("MAKEFUN_BOT_DIR") or os.getcwd()
    return os.path.join(base, configured)


def validate(entry):
    """Raise ValueError unless entry fits the gate and keeps its beats."""
    if not 1 <= len(entry) <= 600:
        raise ValueError("entry length outside 1-600 characters")
    if not 260 <= len(entry) <= 520:
        raise ValueError("entry outside the 260-520 safe target band")
    if entry.strip() != entry:
        raise ValueError("entry has edge whitespace")
    if not entry.strip():
        raise ValueError("entry is whitespace only")
    # Plain printable ASCII plus newline only, checked by code
    # point: newline is 10, printable ASCII runs 32 to 126, and
    # everything else (tab, carriage return, other control
    # characters, DEL, non-ASCII) is refused.
    for char in entry:
        code = ord(char)
        if code == 10:
            continue
        if code < 32 or code > 126:
            raise ValueError("entry is not plain printable ASCII plus newline")
    if chr(9) in entry or chr(13) in entry:
        raise ValueError("entry contains a tab or carriage return")
    if "  " in entry:
        raise ValueError("entry contains a double space")
    lines = entry.split(chr(10))
    for line in lines:
        if line.strip() != line:
            raise ValueError("entry has a line with edge whitespace")
        if not line:
            raise ValueError("entry has a blank line")
    # Title and ending are pinned: the no-boiling hook opens the
    # recipe and the time-plus-cleanup clause closes it.
    if lines[0] != TITLE:
        raise ValueError("entry must open with the exact title")
    if not entry.endswith(ENDING):
        raise ValueError("entry must end on the exact time and cleanup clause")
    # Exactly the three ingredient lines, present in order, right
    # under the title: lines 2 to 4 of the entry and nowhere else.
    if tuple(lines[1:4]) != INGREDIENT_LINES:
        raise ValueError("ingredient lines are not the exact three, in order")
    for ingredient_line in INGREDIENT_LINES:
        if entry.count(ingredient_line) != 1:
            raise ValueError("ingredient line appears more than once")
    if "4." in entry:
        raise ValueError("entry hints at a fourth numbered ingredient")
    # No fourth ingredient may sneak into the steps: common pantry
    # words that are not one of the three are banned outright, so
    # the recipe stays exactly three ingredients as judged.
    banned = (
        "salt",
        "oil",
        "water",
        "pepper",
        "egg",
        "cheese",
        "cheddar",
        "feta",
        "milk",
        "cream",
        "flour",
        "sugar",
        "honey",
        "garlic",
        "onion",
        "herb",
        "basil",
        "lemon",
        "chili",
        "sauce",
        "bread",
        "tortilla",
        "rice",
        "bacon",
        "ham",
        "chicken",
        "garnish",
        "seasoning",
        "spice",
    )
    # Match whole words only, so the title word Boiling is not
    # mistaken for the banned ingredient oil.
    words = set()
    for token in entry.lower().replace(chr(10), " ").split(" "):
        words.add(token.strip(".,;:!?()"))
    for word in banned:
        if word in words:
            raise ValueError("entry names a fourth ingredient: " + word)
    # The three real ingredients must each be named in the steps
    # too, so the method actually uses what the list promises.
    steps = lines[4].lower()
    for ingredient in ("gnocchi", "butter", "parmesan"):
        if ingredient not in steps:
            raise ValueError("steps never use the ingredient: " + ingredient)
    # Craveable contrast and the half-awake instruction are the
    # beats that won the tournament; pin them so they cannot drift.
    beats = (
        "do not touch for 2 minutes",
        "fries into lacy crisps",
        "Crisp outside, pillowy inside",
        "eaten straight from the pan",
    )
    position = 0
    for beat in beats:
        found = entry.find(beat, position)
        if found < 0:
            raise ValueError("entry is missing an ordered beat: " + beat)
        position = found + len(beat)


def main():
    validate(ENTRY)
    output_dir = resolve_output_dir()
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, "entry.txt")
    payload = ENTRY.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(payload)
    with open(target, "rb") as handle:
        written = handle.read()
    if written != payload:
        raise ValueError("read-back does not match the entry byte for byte")
    print("entry written:", target)
    print("characters:", len(ENTRY), "of 600 allowed")
    print("bytes:", len(payload), "utf-8, no trailing newline")
    print("lines:", len(ENTRY_LINES))
    print("ingredients: gnocchi, butter, parmesan (exactly three)")
    print("read-back: byte for byte match")
    print("entry:")
    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
