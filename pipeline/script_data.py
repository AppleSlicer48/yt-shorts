def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Fritos started with a $100 deal (2026-12-20)
# Sources: Smithsonian Magazine "Frito Pie and the Chip Technology that Changed the World": 1932 San Antonio, Elmer Doolin;
#            seller Gustavo Olquin "wanted to go home to Mexico"; $100 bought "a customized, hand-operated potato ricer, their 19
#            business accounts and the recipe"; borrowed $20, his mother "hocked her wedding ring for $80"; Doolin "did not eat
#            meat or salt", brought home Fritos off the line before salting; he "would go on to create Cheetos".
#          Mental Floss "11 Crunchy Facts About Fritos": his San Antonio shop (ice cream) 1932; Gustavo Olguin, a Mexican cook,
#            moving back to Oaxaca; clients + modified potato ricer + recipe for $100; mother pawned her wedding ring; cooked
#            "in her kitchen"; strict vegetarian diet with very little fat or salt, unsalted chips off the line; 1961 merger -> Frito-Lay.
#          UIW Journal of San Antonio "Fritos in the Hands of the Doolin Family": manager of Highland Park Confectionary (ice cream);
#            seller eager to return to Mexico; adapted potato ricer, $100; made in the kitchen of their home; five-cent bags.
#          NPR The Salt (2012): equipment, recipe and business contacts for $100; Doolin invented the Cheeto; 1961 merger with Lay.
#          Wikipedia "Cheetos": Fritos creator Charles Elmer Doolin invented Cheetos.
# Left out: how he found the seller (ad vs cafe: sources disagree), number of accounts (19 vs 39), Model T (single source),
#           Cheetos year 1948 (single source), meaning of the name (sources disagree), Frito pie inventor (sources disagree).
TITLE = "Fritos Started With a $100 Deal \U0001F33D"
HOOK_TEXT = "FRITOS STARTED\nWITH $100?"

NUM = {"$100": "hundred dollar", "$100,": "a hundred dollars,", "1932,": "nineteen thirty two,"}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("Wait, did Fritos really start with a $100 deal?"),
    ws("You'd think a giant snack company invented them."),
    ws("Nope. In 1932, Elmer Doolin ran a little ice cream shop in San Antonio."),
    ws("He found a Mexican cook selling his corn chip business to move back home."),
    ws("For $100, Elmer got the recipe, the customers, and a tweaked potato ricer."),
    ws("But he was short on cash, so his mom pawned her wedding ring!"),
    ws("They fried the chips in her kitchen and sold them for a nickel a bag."),
    ws("Here's the twist: Elmer barely ate salt, so he snacked on Fritos before the salt went on."),
    ws("And his company later invented Cheetos, then joined Lay's to become Frito-Lay."),
    ws("All from one $100 deal."),
]
