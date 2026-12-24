def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why candy canes are shaped like a hook (2026-12-24) - legends vs what is actually known
# Sources: Snopes "Raising Cane": J-for-Jesus story lacks documentation; choirmaster story has no documentation and is recorded
#            "no earlier than the mid-20th century"; McCormack's canes "had to be bent manually"; brother-in-law Gregory Harding Keller, Catholic priest.
#          National Geographic (Rupp 2015): "We don't know who invented them or why"; hook as tree-hanging convenience "does seem plausible".
#          TIME (5069554): choirmaster rumor "has little evidence"; J story "debunked"; people wanted canes on the tree as decoration.
#          Smithsonian: about 22% broke during bending; CBS News + Wikipedia: breakage at least / over 20 percent.
#          Keller Machine (Wikipedia, US patent 2,956,520, 1960, "candy cane forming machine"); New Georgia Encyclopedia: by 1958 the machine mass produced the hook.
#          CBS News: automation took production from thousands to millions a day; FundingUniverse: 500,000 canes a day by the end of the 1950s.
# Left out: August Imgard 1847 (Smithsonian disputes the candy canes), stripe dates, 1952/1957 machine dates (sources disagree), rodents-on-the-tree claim.
TITLE = "Why Are Candy Canes Shaped Like a Hook? \U0001F384"
HOOK_TEXT = "WHY ARE CANDY\nCANES HOOKED?"

NUM = {"1670,": "sixteen seventy,", "300": "three hundred"}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("Why are candy canes shaped like a hook?"),
    ws("Flip one over, and it's a J. Lots of people say that's for Jesus."),
    ws("Sweet story! But nobody has ever found proof."),
    ws("Legend two: in 1670, a German choir leader bent them like shepherds' staffs, to keep kids quiet in church."),
    ws("Shush! Except that story only shows up almost 300 years later."),
    ws("Truth is, nobody knows for sure. But the best guess is super simple: a hook hangs on a tree!"),
    ws("And that hook was a nightmare to make. Workers bent every cane by hand,"),
    ws("and at one Georgia factory, about one in five snapped!"),
    ws("Then the owner's brother-in-law, a priest, invented a machine to bend them."),
    ws("Soon, they were making hundreds of thousands a day."),
    ws("So when you see one on the tree, ask your family:"),
]
