def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: 3 things invented for something completely different (2026-12-27): high heels, lava lamp, Super Soaker
# Sources: heels: Popular Science, Today (E. Semmelhack, Bata Shoe Museum: 10th-century Persia, men on horseback, stirrups), Mental Floss (Louis XIV), The Week, 99% Invisible.
#          lava lamp: History.com, Smithsonian, MIT Lemelson (Edward Craven Walker, egg timer in an English pub, glass shaker, ball of wax floats up = egg done).
#          Super Soaker: Smithsonian, Biography, Invent.org (National Inventors Hall of Fame), MIT Lemelson, The Henry Ford (cooling system using water, bathroom sink, stream across the room, top-selling toy).
# Left out: red-heel law, date men stopped, "taller" motive, NASA as his 1982 employer (he was in the Air Force), sales totals: sources disagree or single-source.
TITLE = "3 Things That Were Invented for Something Else"
HOOK_TEXT = "INVENTED\nFOR WHAT?!"


def ws(text):
    return [W(x) for x in text.split()]


SENTENCES = [
    ws("What were high heels really invented for?"),
    ws("Fashion? Nope! For riding horses!"),
    ws("About a thousand years ago, men in Persia wore them to keep their feet steady in the stirrups."),
    ws("Then fancy European guys copied the look. Even the king of France wore heels!"),
    ws("And your lava lamp? It started out as an egg timer!"),
    ws("In an English pub, a man saw a blob of wax in a glass, heating up next to a boiling egg."),
    ws("When the wax floated up, your egg was done."),
    ws("But the wildest one is the Super Soaker."),
    ws("An engineer named Lonnie Johnson was building a cooling system that ran on water."),
    ws("He tested it at his bathroom sink, and boom! Water shot across the whole room."),
    ws("He thought: that would make a great water gun! And it became the number one toy in America."),
    ws("So next time you put on your shoes, ask yourself:"),
]
