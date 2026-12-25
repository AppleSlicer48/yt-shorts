def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why jeans have a tiny pocket inside the pocket (2026-12-25)
# Sources: Levi Strauss "Pockets: a full history" (2017): small pocket "intended to store a pocket watch"; four original pockets, one back pocket on the
#            right; the back left pocket "didn't appear on our jeans until 1901". Levi Strauss "official fifth pocket" (2021): part of the original 1873 design.
#          Smithsonian nmah_371609 (1873-1896 trousers): "small watch pocket is set inside the right front pocket"; "waist overalls".
#          Yahoo/Fashionista: single back pocket + watch pocket on the originals, second back pocket 1901. Heddels: second back pocket 1902 -> "around 1901".
#          WWII watch pocket rivets removed: Levi's 501 history PDF, Levi's WWII article, Heddels, Refinery29, Yahoo.
# Left out: rivets coming back c1947 (Levi's only), "fifth pocket" naming, cowboys / broken-watch reasons, woodcutter's wife (not found in sources read).
TITLE = "Why Do Jeans Have a Tiny Pocket Inside the Pocket?"
HOOK_TEXT = "WHY THIS\nTINY POCKET?"

NUM = {"1873,": "eighteen seventy-three,", "1901.": "nineteen oh one."}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("Why do your jeans have a tiny pocket inside the pocket?"),
    ws("Coins? Gum? Lip balm? Nope! It wasn't made for any of that."),
    ws("Go back to 1873, when blue jeans were brand new work pants."),
    ws("Nobody had a phone, so to check the time, you pulled out a pocket watch."),
    ws("So the very first Levi's came with a tiny pocket, just for your watch!"),
    ws("But here's the weird part: it's older than your left back pocket!"),
    ws("The first jeans only had one pocket in the back. The left one showed up around 1901."),
    ws("Then in World War Two, metal was precious, so the tiny pocket lost its rivets."),
    ws("But the pocket itself? Never left."),
    ws("And today, your phone tells the time, and it doesn't even fit in there!"),
    ws("So next time you put on jeans, ask somebody:"),
]
