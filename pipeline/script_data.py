def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Ovaltine's name came from a spelling mistake (2026-12-16)
# Sources: Wikipedia "Ovaltine": developed in Bern, Switzerland, 1904, by chemist Albert Wander; known by its original name
#            Ovomaltine, from ovum (Latin for egg) and malt; original advertising "malt, milk, eggs, flavoured with cocoa";
#            exported to Britain as Ovaltine in 1909; still Ovomaltine in Switzerland.
#          Twinings (UK maker of Ovaltine), twinings.co.uk/pages/ovaltine: 1904 Swiss chemist, barley malt with milk, egg and cocoa;
#            first exported to Britain in 1909, name misspelled on the trademark application form, "why it's called Ovaltine in
#            all English-speaking countries".
#          Swiss IPI (ige.ch) "120 years of Ovomaltine": 1904 Bern; ovo (Latin egg) + malt; initially sold in pharmacies to boost
#            the health and strength of sick and weak people; Ovaltine in the English-speaking world.
#          Helvetic Kitchen "Ovomaltine": initially sold in pharmacies; name misspelled on its British trademark registration.
#          Foods of England "Ovaltine": English name "is said to come from an accidental mis-spelling" (hedged -> attributed in script).
# Left out: inventor's first name (sources disagree Albert/Georg), "Vital One" anagram, Everest/Olympics (not needed).
TITLE = "Why Is It Called Ovaltine? \U0001F95B"
HOOK_TEXT = "WHY IS IT CALLED\nOVALTINE?"

NUM = {"1904,": "nineteen oh four,", "1909,": "nineteen oh nine,"}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("Why is the chocolate malt drink called Ovaltine?"),
    ws("It has nothing to do with ovals."),
    ws("In 1904, a chemist in Bern, Switzerland, mixed malt with milk, eggs and cocoa."),
    ws("At first, it was sold in pharmacies to help sick and weak people get stronger."),
    ws("Its name was Ovomaltine: ovo, Latin for egg, plus malt."),
    ws("Then in 1909, it was shipped to Britain."),
    ws("And Ovaltine's British makers say the name got misspelled on the trademark form."),
    ws("Two letters vanished, and Ovomaltine became Ovaltine."),
    ws("The typo stuck in English-speaking countries, but in Switzerland, it's still Ovomaltine."),
    ws("So the egg is still hiding in the name, and that's why it's called Ovaltine."),
]
