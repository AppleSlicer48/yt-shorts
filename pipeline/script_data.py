def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why do plug prongs have holes? (2026-12-09) - "the story everyone knows vs the truth"
# Sources: HowStuffWorks "Why Do Electrical Prongs Have Holes in Them?": bumps on outlet contacts fit into the holes (older design);
#            factory-sealed / locked-out with a plastic tie through the holes; maybe small metal savings (left out).
#          Mental Floss "Why do electrical plugs have holes in the prongs": modern outlets "typically no longer have the bumps",
#            "use friction and pressure"; ANSI/NEMA: hole "optional", "intended for manufacturing purposes only";
#            a rod run through the holes while the prongs are encased in plastic; lock or zip-tie through the holes for factory-sealing.
#          SlashGear (2025): most outlets "do not have a bump", prongs held by friction; NEMA quote "Hole in flat blade is optional,
#            and is intended for manufacturing purposes only"; UL expert (via Straight Dope): holes used "to hold the prongs in place
#            while the plastic part of the plug is molded around them"; plastic band + label through holes.
#          BGR (2026): modern outlets keep plugs in with friction and pressure; plastic tie in the holes -> "the device cannot be plugged in".
TITLE = "Why Plug Prongs Have Little Holes 🔌"
HOOK_TEXT = "WHY ARE THESE\nHOLES HERE?"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why do plug prongs have little holes in them?"),
    ws("Most people think they click onto little bumps inside the outlet, so the plug won't fall out."),
    ws("And old outlets really did have bumps like that."),
    ws("But most outlets today just use springy metal clips that squeeze the prongs."),
    ws("So if the outlet doesn't need them, why keep the holes?"),
    ws("The plug standard says they're optional, and they're for manufacturing."),
    ws("At the factory, the holes can help hold the metal prongs perfectly still while the plastic part of the plug is molded around them."),
    ws("And here's the sneaky part."),
    ws("Makers can loop a tiny plastic tie with a warning tag through them, and as long as it's there, the plug can't go into the wall."),
    ws("So the holes are for the makers, not the outlet. That's why plug prongs have little holes in them."),
]
