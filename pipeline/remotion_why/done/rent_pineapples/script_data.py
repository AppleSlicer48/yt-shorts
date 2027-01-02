HOOK_TEXT = ""
TITLE = "Why Did People Rent Pineapples?"
S_ = {"1700s":"seventeen hundreds","1800s":"eighteen hundreds","8000":"eight thousand dollars"}
def L(s):
    return [(w, S_.get(w.strip(',.!?$').replace(',',''), w.lower())) for w in s.split(' ')]
SENTENCES = [L(x) for x in [
 "This pineapple isn't for sale, it's for RENT.",
 "Why would anyone rent a PINEAPPLE?",
 "Not to eat it. To show it off at parties!",
 "In the 1700s, England was too cold to grow them outside.",
 "So just ONE, grown in a heated greenhouse, could cost about $8,000 in today's money.",
 "So people rented one for the night, and it went from party to party until it started to rot.",
 "Celery was fancy too. It got its own glass vase, like a bouquet.",
 "But the craziest one is in your fridge.",
 "In the 1800s, aluminum could cost more than GOLD.",
 "The story goes, a French emperor gave his favorite guests aluminum forks. Everyone else got boring old gold.",
 "So this lunch? Fit for a king.",
 "Just don't forget to return the pineapple.",
]]
GAPS={1:.36,2:.34,4:.4,5:.42,6:.4,7:.36,8:.36,9:.45,10:.36}
