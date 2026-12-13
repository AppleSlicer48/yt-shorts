def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: The real Flamin' Hot Cheetos story (2026-12-13) - told as "the story everyone knows vs what Frito-Lay says"
# Sources: Wikipedia "Richard Montanez": janitor at Frito-Lay's Rancho Cucamonga, Calif. plant; says a Cheetos machine broke and he
#            took home unflavored snacks, seasoned them with spices akin to Mexican street corn (elote), called CEO Roger Enrico;
#            LA Times (May 2021) investigation; Flamin' Hot test-marketed in 1990 (Chicago, Detroit...); Enrico did not join
#            Frito-Lay until 1991; 2023 film "Flamin' Hot" directed by Eva Longoria; Montanez says his work went undocumented.
#          Biography.com (2023): unflavored batch; Eva Longoria's directorial debut; Frito-Lay: created at its Texas corporate HQ;
#            Lynne Greenfeld got the assignment in 1989; Enrico arrived early 1991, "nearly six months after the Flamin' Hot
#            products were already invented".
#          D Magazine (May 2021): team "starting in 1989, in the corporate offices of Frito-Lay's headquarters in Plano, Texas";
#            Frito-Lay: "None of our records show that Richard was involved in any capacity in the Flamin' Hot test market".
#          Dallas Morning News (May 18, 2021): Frito-Lay calls it an "urban legend"; Montanez disputes it.
#          NPR (2021, editor's note): first products on sale in the Midwest; Frito-Lay later said "He was a part of it."
TITLE = "Who Really Invented Flamin' Hot Cheetos? \U0001F525"
HOOK_TEXT = "WHO REALLY\nINVENTED THEM?"

NUM = {"2021,": "twenty twenty-one,", "1989.": "nineteen eighty-nine.", "1990.": "nineteen ninety.", "1991.": "nineteen ninety-one."}

def ws(text):
    return [W(x, NUM.get(x)) for x in text.split()]

SENTENCES = [
    ws("Who really invented Flamin' Hot Cheetos?"),
    ws("Most people say it was a factory janitor."),
    ws("Richard Montañez says a machine broke, leaving a batch of Cheetos with no cheese dust."),
    ws("He says he spiced them up like Mexican street corn and pitched them to the CEO."),
    ws("It even became a movie by Eva Longoria."),
    ws("But in 2021, Frito-Lay said its records tell a different story."),
    ws("A team at its Texas headquarters started on Flamin' Hot in 1989."),
    ws("And they were already being tested in stores in 1990."),
    ws("The twist? That CEO didn't even join Frito-Lay until 1991."),
    ws("Montañez says his part just never got written down. So who do you think really invented Flamin' Hot Cheetos?"),
]
