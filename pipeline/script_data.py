def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why some old teacups have a mustache guard (2026-12-26)
# Sources: Atlas Obscura "Mustache Cups" ("secret shelf", wax melted by hot drink, army rule 1860-1916, trenches/gas masks); National Park Service (Fort Stanwix):
#          guard, wax melting, left-hand cups "known to exist", WWI end of fashion; Maryland Archaeological Conservation Lab 2017 (ledge, Harvey Adams, 1860-1916 rule);
#          Snopes 2021 ("widely believed" Harvey Adams); Today I Found Out 2015 (left-handed cups very hard to find); Historic UK (upper lip rule 1860-1916, ended 8 Oct 1916).
# Left out: invention date (1830/1850s/1860s/1870s: sources disagree), Adams retiring rich (Atlas only), mustache spoons (one source), prison for shaving, gas masks (war theme).
TITLE = "Why Do Some Old Teacups Have a Secret Shelf?"
HOOK_TEXT = "WHY THIS\nSECRET SHELF?"

NUM = {"1800s,": "eighteen hundreds,"}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("Why do some old teacups have a secret shelf inside?"),
    ws("A tea strainer? A cookie holder? Nope! It's for your mustache."),
    ws("In the 1800s, big fancy mustaches were a huge deal."),
    ws("Men shaped them with wax, so they curled up like this."),
    ws("But wax and hot tea? Bad combo! The wax melted, and the whole thing drooped."),
    ws("So an English potter, probably Harvey Adams, put a little shelf inside the cup."),
    ws("Your mustache rests on top, and the tea slips through a hole. Genius!"),
    ws("They even made cups for left-handed people!"),
    ws("And get this: for over fifty years, British soldiers weren't allowed to shave their mustaches off!"),
    ws("Then big mustaches went out of style, and so did the cups."),
    ws("So if you ever find a weird old cup, ask your friends:"),
]
