def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why is there empty space before the zero on a ruler (2026-11-29)
# Sources: Laughing Squid (2026-05-23, 'Why Rulers Have a Space Before the Zero Mark'): wear and tear - damage at the edge could
#            erase the zero, the space is a buffer; rulers printed in large batches on flat sheets then sliced to size, a perfectly
#            flush cut against the zero line is hard; measuring starts at the zero line, not the edge.
#          Daily Galaxy (2026-04-25): edges wear out; half a millimeter lost at the edge = half a millimeter error; margin gives room
#            for slight variation without slicing into the zero line.
#          Wonkee Donkee Tools: measuring from the end of a rule is less accurate, relies on how accurately the end was formed;
#            measure between graduation lines instead.
TITLE = "Why Is There Space Before the Zero on Your Ruler?"
HOOK_TEXT = "WHY THIS\nEMPTY SPACE?!"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why is there empty space before the zero on your ruler?"),
    ws("It's not a mistake, and it's not wasted plastic."),
    ws("Rulers get dropped, bumped and tossed in backpacks, so the ends get chipped and worn down."),
    ws("If the zero sat right on the edge, every chip would make your measurement wrong."),
    ws("Lose half a millimeter at the end, and your answer is off by half a millimeter."),
    ws("That little gap protects the zero line, so it stays perfect even when the edge doesn't."),
    ws("And there's a second reason: rulers are printed on big sheets, then cut apart."),
    ws("Cutting exactly on the zero line is really hard, so factories leave a safety margin."),
    ws("So always start measuring at the line, not the edge."),
    ws("Now you know why there's empty space before the zero on your ruler."),
]
