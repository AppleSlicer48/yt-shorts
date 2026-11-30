def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why do plastic chairs have a hole in the middle (2026-11-30)
# Sources: SAYS (2026-06-29, 'Here's Why Plastic Chairs Have A Hole In The Middle'): stacked chairs create a vacuum/suction,
#            the hole lets air escape so they separate; less material = lower cost, millions produced; rain passes through.
#          India.com (2025-09-16): air pocket suction when stacked, hole lets air escape; lighter, less plastic, millions of chairs;
#            spilled water drains instead of pooling.
#          News24 (2025-09-14): stacked chairs trap air -> suction, hole lets air out; less material/weight/cost, millions made;
#            water drains out.
#          CPG Click Petroleo e Gas (2026-02-20): vacuum between stacked chairs, hole eases separation; less material; drains rain.
TITLE = "Why Plastic Chairs Have a Tiny Hole 🪑"
HOOK_TEXT = "WHY THE\nHOLE?!"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why do plastic chairs have a hole in the middle?"),
    ws("Most people think it's just for looks, but it's not."),
    ws("Schools, churches and party halls stack these chairs super high to save space."),
    ws("But smooth plastic pressed together squeezes the air out from between them."),
    ws("That makes suction, like a suction cup, and the chairs get stuck."),
    ws("The hole lets air rush back in, so they pull right apart."),
    ws("And when they're left outside in the rain, the water drains right through instead of making a puddle."),
    ws("The hole also means less plastic, so each chair is lighter and cheaper."),
    ws("Factories make millions of them, so that tiny hole really adds up."),
    ws("That's why plastic chairs have a hole in the middle."),
]
