def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why do bathroom stall doors have a gap at the bottom? (2026-12-10)
# Sources: Mental Floss (Jake Rossen, 2021): emergencies (others notice someone having a problem, responders pull them out
#            without breaking the door), cost (one-size doors, no custom measuring), easier floor cleaning, ventilation/odors, loitering.
#          One Point Partitions (manufacturer blog, 2018): hose down/powerwash, emergency crawl-through, cheaper (not custom made),
#            air circulation "one of the top reasons", see if a stall is vacant, ADA 9" minimum toe space.
#          ScienceInsights (2026): mops/hoses, airflow, emergency access, cheaper than custom floor-to-ceiling, ADA toe clearance
#            9 in min. 2010 ADA Standards 604.8.1.4: toe clearance at front + one side partition 9 in min above floor (wheelchair stalls).
#          Upworthy (2024): emergencies, cleaning, cheaper; vacant-stall check (via One Point Partitions).
# Left out: graffiti/loitering/deterrence, toilet paper sharing, jammed-lock escape, Frank Lloyd Wright origin (single-source).
TITLE = "Why Bathroom Stall Doors Don't Reach the Floor 🚪"
HOOK_TEXT = "WHY IS THIS\nGAP HERE?"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why do bathroom stall doors stop so far above the floor?"),
    ws("It's not because they ran out of door."),
    ws("First, cleaning. A janitor can mop or hose the whole floor at once."),
    ws("Second, air. Fresh air flows in under the door, so smells don't get trapped."),
    ws("Plus, you can spot feet and know a stall is taken, no knocking."),
    ws("Here's the twist. If someone inside ever needs help, people outside can notice fast."),
    ws("And short doors are cheaper. One standard size fits almost anywhere."),
    [W("The"), W("biggest"), W("surprise?"), W("In"), W("wheelchair"), W("stalls,"), W("U.S.", "U-S"), W("rules"), W("usually"), W("require"), W("a"), W("gap"), W("of"), W("at"), W("least"), W("9", "nine"), W("inches"), W("under"), W("the"), W("walls,"), W("so"), W("feet"), W("and"), W("footrests"), W("fit.")],
    ws("That's why bathroom stall doors stop so far above the floor."),
]
