HOOK_TEXT = ""
def L(s, **sp):
    return [(w, sp.get(w.strip(',.!?').lower().replace("'", ''), w.lower())) for w in s.split(' ')]
SENTENCES = [L(x) for x in [
 "Why are manhole covers almost always round?",
 "Well, try a square one.",
 "A square hole is wider from corner to corner.",
 "So tip the lid up, turn it, and it drops right in.",
 "But a circle is the same width every way you turn it.",
 "So a round lid can never fall in.",
]]
GAPS={0:.34,1:.32,2:.34,3:.42,4:.32}
