def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: The factory accident that created the Cadbury Flake (2026-12-21)
# Sources: Cadbury UK timeline (cadbury.co.uk/about/history/timeline): "In 1920, a factory employee noticed how the chocolate
#            overflowing from a mould fell into folds, which then inspired the idea for the Flake."; from the 1960s Flake ads
#            "advertised the flakiest, crumbliest chocolate"; Flake "famous as the chocolate that comes with the 99 ice cream cone".
#          Wikipedia "Flake (chocolate bar)": "thinly folded milk chocolate"; discovered by chance by an employee at the Bournville
#            factory who noticed "thin streams of excess chocolate falling from moulds cooled into flaky ripples"; slogan
#            "Only the crumbliest, flakiest chocolate" (dropped 2010).
#          Mental Floss "11 Sweet Facts About Cadbury": "a worker responsible for filling the molds noticed something unusual about
#            the excess chocolate spilling over the sides"; "thin layers of chocolate"; discovered by an employee by mistake.
#          Wikipedia "99 Flake": ice cream cone with a Flake, sold by ice cream vans in the UK and Ireland; "The origins of the
#            name are uncertain"; Cadbury's FAQ says the reason is "lost in the mists of time".
# Left out: worker's name (Ralph Thompson: Wikipedia only), machine-breakdown/oven version (single source, contradicts others),
#           52-micron / vacuum process details (single source), 99 name theories (all unconfirmed), US availability.
TITLE = "Why Does a Flake Bar Crumble Everywhere? \U0001F36B"
HOOK_TEXT = "WHY DOES FLAKE\nCRUMBLE SO MUCH?"

NUM = {"1920,": "nineteen twenty,", "1920": "nineteen twenty", "99s...": "ninety-nines...", "UK,": "u-k,"}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("Why does a Flake bar crumble everywhere the second you bite it?"),
    ws("You'd think it's just old, dried-out chocolate."),
    ws("Nope. It's super thin layers of milk chocolate, all folded up."),
    ws("And that idea started as a mess."),
    ws("In 1920, a Cadbury worker in England was filling chocolate molds."),
    ws("The extra chocolate spilled over, fell in thin streams, and cooled into flaky folds."),
    ws("That spill gave Cadbury the idea for a whole new bar: the Flake!"),
    ws("Later, ads bragged it was the crumbliest, flakiest chocolate."),
    ws("Here's the twist: in the UK, they stick Flakes in ice cream cones called 99s... and nobody's sure why."),
    ws("So when your Flake crumbles everywhere, that's the 1920 spill, doing it again."),
]
