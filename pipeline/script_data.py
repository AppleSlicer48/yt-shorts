def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why are Pringles shaped like a saddle? (2026-12-03)
# Sources: Wikipedia "Pringles": P&G assigned chemist Fredric Baur (1956) to make a new chip answering customer complaints
#            about broken, greasy, stale chips and air in bags; Baur designed saddle-shaped fried-dough chips and a tubular can;
#            shape is "mathematically known as a hyperbolic paraboloid"; made from dried potatoes, starches, flours;
#            ~42% potato; 1975 FDA ruling: "chip" only in "potato chips made from dried potatoes" -> Pringles used "potato crisps".
#          Mashed "The real reason Pringles aren't actually potato chips": designed to fix chips breaking at the bottom of the bag;
#            potato flakes + rice/wheat/corn dough rolled thin, cut, formed on a mold, fried; 1975 FDA ruling -> "potato crisps".
#          Interesting Engineering "Geometry of Pringles": hyperbolic paraboloid keeps the thin chip strong, stops bottom chips
#            cracking under the stack, easy stacking; slurry of rice/wheat/corn/potato flakes pressed onto molds, fried seconds.
# Cut (legend / disputed): name origin (Pringle Drive / phone book), Gene Wolfe machine credit, Baur's burial (dark).
TITLE = "Why Pringles Are Shaped Like a Saddle 🥔"
HOOK_TEXT = "WHY THE\nSADDLE SHAPE?!"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why are Pringles shaped like a saddle?"),
    ws("Nope, it's not just to look cool."),
    ws("In the") + [W("1950s,", "nineteen fifties,")] + ws("people complained their bagged chips showed up broken and stale."),
    ws("So a chemist at Procter and Gamble tried a wild idea: chips stacked in a tube."),
    ws("But to stack, every chip had to be the exact same shape."),
    ws("That curve is a hyperbolic paraboloid, and it makes a thin chip way stronger."),
    ws("Here's the twist: Pringles aren't sliced potatoes."),
    ws("They're dough made from dried potato flakes, pressed onto curved molds and fried."),
    ws("So in") + [W("1975,", "nineteen seventy-five,")] + ws("regulators said they couldn't just be called potato chips."),
    ws("They became potato crisps, and every single one is molded into a saddle."),
]
