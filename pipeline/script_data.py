def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why do pen caps have a tiny hole? (2026-12-04)
# Sources: Snopes "holes in pen caps prevent choking" (true): hole is there to comply with ISO 11540 (requirements to reduce the
#            risk of asphyxiation from caps of writing instruments), first implemented 1993, revised 2014/2021; BIC: "Our vented
#            caps comply with international safety standards ISO11540"; side hole on the clear barrel "allows for air to pass to
#            balance the air pressure so the ink can come out".
#          Reader's Digest: BIC: hole "is to prevent the cap from completely obstructing the airway if accidentally inhaled".
#          Maketecheasier (BIC data sheet + 75th anniversary press kit): "Ventilated cap - reduces asphyxiation hazard by inhalation";
#            barrel hole "balances the pressure inside and outside the pen, pushes the ink towards the tip and prevents leakage";
#            ISO 11540 first implemented 1993; caps too large to swallow are exempt (BIC spokeswoman).
#          Mental Floss: reason "has nothing to do with pen function"; caps large enough that you can't swallow them don't need holes.
# Cut (single-source): 8 L/min airflow figure, 16 mm threshold, exact year BIC started venting caps.
TITLE = "Why Pen Caps Have a Tiny Hole 🖊️"
HOOK_TEXT = "WHY THE\nTINY HOLE?!"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why does your pen cap have a tiny hole in the top?"),
    ws("Nope, it's not to keep the ink from drying out."),
    ws("Pen caps get chewed on a lot in class, and once in a while, someone breathes one in by accident."),
    ws("That tiny hole lets air pass through the cap, so it can't fully block their airway."),
    ws("Wait, then why is there a hole on the side of a clear pen?"),
    ws("That one really is for the pen: it balances the air pressure, so the ink flows and doesn't leak."),
    ws("The cap hole is actually an international safety rule from") + [W("1993.", "nineteen ninety three.")],
    ws("And caps too big to swallow don't even need one."),
    ws("It's a tiny safety vent, hiding on top of almost every pen cap."),
]
