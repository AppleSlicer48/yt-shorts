def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Indoor cats exist because of kitty litter (2026-12-15)
# Sources: Wikipedia "Ed Lowe (businessman)": January 1947, Cassopolis, Michigan; neighbor Mrs. Draper's sand pile was frozen,
#            she had been using ashes that tracked all over her house; Lowe gave her fuller's earth clay; father's business sold
#            sand, sawdust and clay to heavy industries as absorbents; five-pound bags called "Kitty Litter"; 65 cents; store owner
#            said sand was much cheaper, Lowe told him to give it away free until people would pay; before, people kept cats
#            outside; sold 1990, NYT estimated $200 million.
#          Mental Floss "Ed Lowe, the Inventor Behind Kitty Litter": 1947, Kay Draper, ashes; industrial absorbents; 5-lb bags 65 cents;
#            "give the bags away"; cat owners "tried to keep their pets outdoors at night"; sold for $200 million, 1990.
#          Vetstreet "Cat Litter: How Was It Invented?": Kay Draper, frozen sand piles, ashes; clay "used to absorb oil and grease in
#            factories"; cats "came and went as they pleased"; worth $200 million in 1990.
#          Edward Lowe Foundation (edwardlowe.org/the-1940s): neighbor Kay Draper, sooty paw prints from ashes, fuller's earth clay.
#          NPR (2017): Lowe's daughter: "The cat would still be an outdoor animal without kitty litter."
TITLE = "Why Your Cat Can Live Indoors \U0001F431"
HOOK_TEXT = "WHY CAN CATS\nLIVE INDOORS?"

NUM = {"1947,": "nineteen forty seven,", "65": "sixty five", "$200": "two hundred", "1940s,": "nineteen forties,", "1990,": "nineteen ninety,"}

def ws(text):
    out = []
    for x in text.split():
        if x == "$200":
            out.append(W(x, "two hundred"))
        elif x == "million.":
            out.append(W(x, "million dollars."))
        else:
            out.append(W(x, NUM.get(x)))
    return out

SENTENCES = [
    ws("Why can your cat even live inside your house?"),
    ws("It's not because cats changed. It's the box."),
    ws("Back in the 1940s, most cats were kept outside."),
    ws("Indoor boxes used sand or ashes, and cats tracked it everywhere."),
    ws("Then, in 1947, a Michigan woman named Kay Draper found her sand pile frozen."),
    ws("Her neighbor, Ed Lowe, gave her clay that factories used to soak up grease."),
    ws("It worked so well, she came back for more."),
    ws("So Ed bagged it, called it Kitty Litter, and charged 65 cents."),
    ws("Sand was way cheaper, so at first he just gave bags away free."),
    ws("In 1990, his company sold for around $200 million."),
    ws("All from one frozen sand pile. And that's why your cat can live inside."),
]
