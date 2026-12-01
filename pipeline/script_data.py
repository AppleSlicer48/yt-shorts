def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why the McFlurry spoon was hollow (2026-12-01)
# Sources: Mental Floss (2022-09-13): spoon handle fits onto the machine's mixing attachment, spins to mix, served with the same spoon;
#            a permanent metal attachment would need cleaning between uses.
#          Mashed (2020-04-30, McDonald's worker TikTok): hole designed to fit onto the machine; staff pop the spoon off and serve it;
#            "not faulty, square straws".
#          TODAY / NBC (2021-05-02): McDonald's gave a free McFlurry (May 4, 2021, via the app) to anyone who thought the spoon was a straw.
#          Yahoo/ca.news.yahoo: same free-McFlurry apology promo.
#          TODAY (Oct 2023) / NBC10 + KUTV (2023-10-26): McDonald's US replaced the hollow spoon with a reusable spindle cleaned after
#            each McFlurry, customers get a smaller black spoon, to cut single-use plastic.
#          Fox News / QSR Web (2021-04-27/28): hollow handle connects to the machine for mixing; free McFlurry May 4, 2021.
TITLE = "Why Was the McFlurry Spoon Hollow? 🍦"
HOOK_TEXT = "WHY WAS IT\nHOLLOW?!"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why was the McFlurry spoon hollow?"),
    ws("No, it wasn't a broken straw."),
    ws("Look at the top of the handle: there was a square hole."),
    ws("That hole clipped right onto the McFlurry machine."),
    ws("Workers snapped the spoon onto a spinning mixer, and the spoon itself stirred in the toppings."),
    ws("Then they popped it off and handed it to you, right in the cup."),
    ws("So there was no blade to wash: your spoon was the blade."),
    ws("And so many people tried sipping through it that McDonald's gave away free McFlurries in") + [W("2021", "twenty twenty-one")] + ws("to anyone who thought it was a straw."),
    ws("Then in") + [W("2023,", "twenty twenty-three,")] + [W("McDonald's"), W("in"), W("the"), W("U.S.", "U-S")] + ws("swapped it for a metal mixer that's cleaned after every McFlurry, to cut plastic."),
    ws("So that weird hollow spoon you remember was the mixer the whole time."),
]
