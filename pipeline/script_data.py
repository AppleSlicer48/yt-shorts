def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: How milk chocolate was invented (2026-12-14) - a candle maker invented it
# Sources: Wikipedia "Daniel Peter": candle business in Vevey; candle demand fell "owing to the introduction of affordable
#            kerosene lamps"; married into Cailler chocolate family; water in milk "caused mildew to form"; neighbour of
#            Henri Nestle in Vevey; Peter, Cailler and Kohler brands bought by Nestle in 1929.
#          Swissinfo (2017) "Cocoa kings": "the burgeoning success of oil lamps forced Daniel Peter ... into a change of career";
#            married Fanny Cailler; "mildew issues"; "his friend and neighbour Henri"; asked Henri for condensed milk; 1875.
#          Wikipedia "Milk chocolate": 1875 Peter combined cocoa with condensed milk, with help of neighbour and friend Henri
#            Nestle; first product "meant to be used for chocolate milk drinks"; milk "softened the bitterness"; early chocolate dark.
#          Cailler.ch history: candle maker turns to chocolate, married Fanny-Louise Cailler, 1875 "mixes cocoa and condensed milk
#            to create a deliciously sweet powder"; brands come together under the Nestle Group (1929).
#          HLS (Historical Dictionary of Switzerland): candle business in Vevey 1856; married Cailler 1863; merged with Nestle 1929.
# Left out: exact years of effort (sources disagree), 1879 "Nestle partnership" (single source), Gala Peter 1887 date.
TITLE = "Milk Chocolate Was Invented by a Candle Maker \U0001F36B"
HOOK_TEXT = "WHO INVENTED\nMILK CHOCOLATE?"

NUM = {"1875,": "eighteen seventy-five,"}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("The milk chocolate we know was invented by a guy who made candles."),
    ws("Not a chef. Not a chocolate maker. Candles."),
    ws("Daniel Peter ran a candle business in Switzerland, until cheap oil lamps stole his customers."),
    ws("Luckily, he'd married the daughter of a chocolate maker, so he switched to chocolate."),
    ws("Back then, chocolate was dark and bitter, and he wanted to soften it with milk."),
    ws("But milk is mostly water, and his chocolate kept going moldy."),
    ws("Then his neighbor helped out, a guy named Henri Nestlé."),
    ws("Yep, that Nestlé."),
    ws("In 1875, Peter cracked it with condensed milk, and at first it was a sweet powder you'd drink."),
    ws("Years later, his company became part of Nestlé. And it all started because"),
]
