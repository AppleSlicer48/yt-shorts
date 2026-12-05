def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why are school buses yellow? (2026-12-05)
# Sources: Smithsonian "The History of How School Buses Became Yellow": Frank Cyr's 1930s study found children riding in trucks and
#            buses of all different colors and even horse-drawn wagons; 1939 conference at Columbia Teachers College, 7 days,
#            44 standards; Cyr hung paint strips on the wall from lemon yellow to deep orange-red; some districts wanted red,
#            white and blue; color first "National School Bus Chrome", now "National School Bus Glossy Yellow".
#          Wikipedia "Frank W. Cyr": April 1939, transportation officials from the 48 states, Teachers College Columbia; buses of
#            every imaginable color, horse-drawn wheat wagons; one district red, white and blue; yellow with black lettering
#            easiest to see in early morning and late afternoon; Minnesota last holdout, changed 1974.
#          Wikipedia "School bus yellow": yellow-orange chosen because black lettering on it was most legible in semi-darkness;
#            48 states; National School Bus Glossy Yellow.
#          Mental Floss "Why Are School Buses Yellow?": 1939, Cyr, 44 standards, lemon-yellow to orange-red strips, easiest to
#            see in early morning and evening, by 1974 all states used it, lone holdout Minnesota.
# Cut (single-source): cone/peripheral-vision explanation, "camouflage" quote, $5,000 funder, 50 shades count.
TITLE = "Why School Buses Are Yellow 🚌"
HOOK_TEXT = "WHY ALWAYS\nYELLOW?!"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why are school buses always yellow?"),
    ws("Nope, it's not because yellow is a happy color."),
    ws("In the") + [W("1930s,", "nineteen thirties,")] + ws("kids rode to school in buses of every color, and some even in horse-drawn wagons."),
    ws("So in") + [W("1939,", "nineteen thirty nine,")] + ws("a Columbia professor brought officials from all") + [W("48", "forty eight")] + ws("states together."),
    ws("He hung paint strips on the wall, from lemon yellow to deep orange-red."),
    ws("But some towns actually wanted red, white and blue buses!"),
    ws("They picked a yellow-orange, because with black letters, it's easiest to see in early morning and late afternoon."),
    ws("Minnesota held out the longest, until") + [W("1974.", "nineteen seventy four.")],
    ws("And the color has an official name: National School Bus Glossy Yellow."),
    ws("So next time one drives by, you'll know exactly why."),
]
