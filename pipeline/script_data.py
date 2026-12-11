def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why do nuts and bolts have six sides? (2026-12-11)
# Sources: Monroe Engineering blog "The Reason Bolts and Nuts Are Hexagonal": turn a hex just one-sixth of the way to reach the
#            next flat; square needs 90 degrees; hexagon is a universal standard.
#          Wikipedia "Nut (hardware)": square nuts/bolt heads were the first shape, much easier to make by hand; one sixth of a
#            rotation to the next side; six sides good in tight spots; fewer sides need more room to move the spanner; more
#            (smaller) corners vulnerable to being rounded off / don't give the grip.
#          Polytechforum metalworking thread: square needs 90 degrees before repositioning, hex 60; octagon rounds off / strips.
#          Straight Dope thread (via eHow): early bolts square because hand made and squares easier; extra angles crucial in tight spaces.
#          Hagerty: cramped engine compartments limit wrench swing.
#          Fire hydrants: EngineerFix (five-sided nut chosen to prevent unauthorized access; standard wrenches made for hex/square),
#            AboutMechanics (hydrants often have pentagon bolt, hard/impossible with traditional tools), Mueller tamper-proof nut page.
TITLE = "Why Nuts and Bolts Have Six Sides 🔩"
HOOK_TEXT = "WHY SIX\nSIDES?"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why do almost all nuts and bolts have exactly six sides?"),
    ws("It's not just because hexagons look cool."),
    ws("Picture a wrench in a tight spot, with barely any room to swing."),
    ws("With six sides, you only turn one sixth of a circle, then grab the next flat."),
    ws("Early bolts were often square, because squares were easier to make by hand."),
    ws("But a square needs a whole quarter turn before you can grab it again."),
    ws("So why not eight sides? The corners get too flat, and the wrench slips."),
    ws("The biggest surprise? Many fire hydrants use a five sided nut on purpose, so regular wrenches won't fit."),
    ws("That's why almost all nuts and bolts have exactly six sides."),
]
