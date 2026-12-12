def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why are manhole covers round? (2026-12-12)
# Sources: Wikipedia "Manhole cover": round cover cannot fall through its circular opening; square might fall in if inserted
#            diagonally; "lip" holding up the lid so the hole is smaller than the cover; round cover can be rolled; circular
#            covers do not need to be rotated to align; cast iron covers can weigh 100 to 300 pounds; question made famous by
#            Microsoft as a job-interview question.
#          Mental Floss "Why Are Manhole Covers Round?": can't fall through; square/rectangular/oval could fall in diagonally;
#            lip around the rim holds up the cover; "just roll them"; workers don't need to line up the covers with any angles.
#          Live Science "Why are manhole covers round?": lip around edge; square could fall through if rotated diagonally;
#            rolling; generally 200-300 pounds, concrete or cast iron; Microsoft interview question gained notoriety in the 1990s.
#          Business Insider: circle can't fall through a hole shaped like itself; curve of constant width (same width any way you turn it).
#          Reuleaux-triangle cover story left out (Eppstein: no evidence one was ever used).
TITLE = "Why Manhole Covers Are Round 🕳️"
HOOK_TEXT = "WHY ARE THEY\nROUND?"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why are manhole covers almost always round?"),
    ws("It's not just because circles look nice."),
    ws("The lid rests on a little lip, so the hole is a bit smaller than the lid."),
    ws("Now try a square lid. Tip it up, turn it diagonally, and it drops right in."),
    ws("A circle is the same width every way you turn it, so it can never fall through."),
    ws("And these lids are heavy, often over a hundred pounds of iron."),
    ws("A round one can just be rolled, like a giant coin."),
    ws("Plus, workers never have to line up any corners to put it back."),
    ws("The biggest surprise? Microsoft famously asked this as a job interview question."),
    ws("So now you know why manhole covers are almost always round."),
]
