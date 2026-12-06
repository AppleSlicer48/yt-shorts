def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why is almost everything a rectangle? (2026-12-06)
# Sources: HowStuffWorks "How Tessellations Work": tessellations are gapless mosaics; squares tessellate, and so do rectangles.
#          Exploratorium Geometry Playground "Building": shapes that tessellate stack endlessly with no wasted space; spheres leave gaps.
#          Mental Floss "What exactly is a pixel": pixels sit in a two-dimensional grid like your TV screen.
#          Lenovo glossary "Screen": pixels are arranged in a grid pattern.
#          Mashed "The reason round pizzas come in square boxes": made from a single piece of cardboard, folds into a box, stacks easily.
#          Slice blog "Why does round pizza come in a square box": one sheet of cardboard, easy to assemble, stacks with no empty space.
#          Mental Floss "Why are pizza boxes square": edged boxes can be made in one piece and neatly stacked.
TITLE = "Why Is Almost Everything a Rectangle? 📱"
HOOK_TEXT = "WHY IS EVERYTHING\nA RECTANGLE?"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why is almost everything a rectangle?"),
    ws("Your phone, your books, your door, even your bed."),
    ws("And no, it's not because designers are boring."),
    ws("Try pushing circles together, and there are always little gaps left between them."),
    ws("But rectangles slide together with zero gaps, so boxes fill trucks and tiles cover floors."),
    ws("Now look at your phone screen: it's made of tiny dots called pixels, lined up in rows and columns."),
    ws("And rows and columns make, you guessed it, a rectangle."),
    ws("Here's the wildest part: even a round pizza comes in a square box."),
    ws("That's because a square box folds from one flat sheet of cardboard, and stacks with no wasted space."),
    ws("Gaps, grids and pizza, that's why almost everything is a rectangle."),
]
