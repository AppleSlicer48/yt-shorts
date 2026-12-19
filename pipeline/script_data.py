def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: The tea bag was a complete accident (2026-12-19), told as "the story everyone knows vs the truth"
# Sources: TIME (2015) "A Brief History of the Tea Bag": "One of the most popular legends", 1908, American tea importer Thomas
#            Sullivan, silk pouches, later switched from silk to gauze; Lawson & Molaren patent seven years earlier.
#          Smithsonian (2016) "Ever Wonder Who Invented the Tea Bag?": "In 1908, the story goes", tea merchant, small silk bags
#            "as a way of encouraging sales"; customers who used the bags as infusers complained, so he began offering tea in
#            bags; Roberta Lawson and Mary Molaren of Milwaukee, Tea-Leaf Holder.
#          99% Invisible (2017): New York-based importer, silk bags, buyers were meant to remove the leaves; "customers started
#            dunking them directly instead".
#          Today I Found Out (2015): New York tea importer, small silk bags, replaced silk with gauze; patent filed 1901, granted 1903.
#          Google Patents US723287 "Tea-leaf holder": Roberta C. Lawson and Mary Molaren, Milwaukee, Wisconsin; filed Aug 26 1901;
#            "open-mesh woven fabric ... made of cotton thread".
# Left out: whether the patent ever reached stores (sources disagree), string/tag inventor (no source), Tetley 1953 (single source),
#           cheaper-than-tins (no source), why customers complained (unstated).
TITLE = "Were Tea Bags Invented by Accident? \U0001F375"
HOOK_TEXT = "WERE TEA BAGS\nAN ACCIDENT?"

NUM = {"1908,": "nineteen oh eight,", "1901.": "nineteen oh one."}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("Wait, were tea bags really invented by accident?"),
    ws("Most people guess somebody designed them on purpose."),
    ws("The famous story says in 1908, a New York tea importer mailed out samples in tiny silk bags."),
    ws("He expected people to cut them open and pour out the leaves."),
    ws("Instead, they dunked the whole bag straight into hot water!"),
    ws("And then they wanted all their tea that way."),
    ws("So he started selling tea in bags, and later switched to gauze."),
    ws("But here's the twist: two women from Milwaukee filed a patent for a tea leaf holder in 1901."),
    ws("Made of cotton mesh, it was basically a tea bag, seven years earlier."),
    ws("So were tea bags really an accident, or did that story just steal the spotlight?"),
]
