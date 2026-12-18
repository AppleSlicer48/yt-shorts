def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: The man behind Duncan Hines wasn't a baker (2026-12-18)
# Sources: NPR The Salt (2017) "Duncan Hines, The Original Road Warrior Who Shaped Restaurant History": real person, traveling
#            salesman (letter openers, paper clips), 1935 pamphlet in his Christmas cards listing 167 restaurants in 33 states,
#            turned into Adventures in Good Eating, restaurants put up "Recommended by Duncan Hines" signs, "could barely cook".
#          JSTOR Daily "Duncan Hines, Cake Mix Maker Extraordinaire": born Bowling Green, Kentucky, 1880; traveling salesman;
#            "Duncan Hines couldn't cook"; not created by a marketing department, unlike Betty Crocker; Roy Park licensed his name;
#            cake mix debuted July 1951.
#          Mental Floss "5 things you didn't know about Duncan Hines": salesman for a printing company, ate most of his meals in
#            restaurants, unlike Betty Crocker a real person, wasn't a chef or a master baker; first cake mixes summer 1951.
#          Tasting Table (2026): 167 restaurants in 33 states with his Christmas card; "couldn't cook a lick".
#          Saveur "The Man and the Mix": born Bowling Green, Kentucky; salesman for printing businesses; cake mixes 1951.
# Left out: 48% market share in three weeks (single source), guidebook first year (sources disagree 1935/36/38), Park
#           partnership year (disagree), P&G purchase year (single source), miles per year (single source).
TITLE = "Was Duncan Hines a Real Person? \U0001F382"
HOOK_TEXT = "WAS DUNCAN HINES\nA REAL PERSON?"

NUM = {"1935,": "nineteen thirty five,", "1951,": "nineteen fifty one,", "167": "a hundred sixty seven"}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("Wait, was Duncan Hines, the name on your cake mix, a real person?"),
    ws("Most people guess he's made up, like Betty Crocker."),
    ws("Nope! He was a real guy from Kentucky, a traveling salesman."),
    ws("He drove all over the country selling printing supplies, and he ate out constantly."),
    ws("So he kept notes on every restaurant that was actually good."),
    ws("In 1935, he tucked a list of 167 favorites into his Christmas cards."),
    ws("Everyone wanted one, so it became a guidebook, and restaurants hung signs saying, Recommended by Duncan Hines."),
    ws("His name got so trusted that in 1951, it went on a cake mix."),
    ws("But here's the twist: he could barely cook."),
    ws("So the name on your cake mix belonged to a guy famous for eating, not baking."),
]
