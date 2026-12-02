def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why are Takis rolled? (2026-12-02)
# Sources: Wikipedia "Takis": made by Barcel (Grupo Bimbo), Mexico; "The shape of Takis is fashioned after the taquito";
#            first sold in Mexico in 1999 as "Taquis" (cites USPTO Taquis registration + bag specimen), renamed Takis;
#            Fuego = hot chili pepper and lime, introduced 2006, purple packaging, most popular / best-selling flavor.
#          Sporked "What Are Takis?" (2023): rolled tortilla chips "designed to imitate taquitos"; Fuego most popular, purple bag.
#          Sporked "Who Invented Takis?" (2024): Barcel, Mexico, around 1999; look like mini taquitos.
#          SnackHistory "Takis": 1999 Mexico, came out as Taquis; taquito-style small rolled tortilla; Fuego 2006 purple, best-selling.
#          Wikipedia "Taquito" / Dictionary.com "taquito": small tortilla rolled around a filling and fried crisp.
# Cut (unverified): who invented them, crunch/seasoning reasons for the roll, exact US launch year.
TITLE = "Why Are Takis Rolled Up? 🌶️"
HOOK_TEXT = "WHY ARE THEY\nROLLED?!"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why are Takis rolled up?"),
    ws("It's not just to look cool."),
    ws("They're copying a famous Mexican food called a taquito."),
    ws("A taquito is a small tortilla, rolled tight around a filling, and fried crispy."),
    ws("In") + [W("1999,", "nineteen ninety-nine,")] + ws("the Mexican snack company Barcel made a chip shaped just like one."),
    ws("Basically a tiny taquito, just without the filling inside."),
    ws("Here's the twist: early bags weren't even spelled Takis."),
    ws("They said Taquis, with a") + [W("Q-U,", "Q-U,")] + ws("just like taquito."),
    ws("Then in") + [W("2006", "two thousand six")] + ws("came Fuego, the chili and lime one in the purple bag, and it became the top seller."),
    ws("So every Taki is a mini taquito, and that's why Takis are rolled up."),
]
