HOOK_TEXT = ""
def L(s, **sp):
    return [(w, sp.get(w.strip(',.!?').lower().replace("'", ''), w.lower().replace("’","'"))) for w in s.split(' ')]
_T = """In this town, almost everyone lives in the same building.
My best friend lives two floors up.
My teacher lives one floor down.
So I can't fake being sick.
She can hear my video games.
And this town is real.
It's Whittier, Alaska.
One tower. Fourteen floors.
About 270 people.
We've got a post office, a little grocery store, and even a church.
I go shopping in my socks.
In winter, we can get twenty feet of snow.
But I walk to school in slippers.
Because there's a tunnel from our building to class.
I haven't worn a coat since October.
There's just one problem.
Nobody here can keep a secret.
I tried to plan a surprise party for my mom.
By nine, the grocery guy knew.
By ten, the whole hallway knew.
By lunch, Mom asked what flavor the cake was.
So Dad drove me out of town to get a secret cake.
There's only one road out.
It's one lane, through a mountain, and you share it with trains.
And late at night, it closes.
Miss it, and you're stuck till morning.
We made it with one minute left.
I snuck the cake into the elevator.
Then I peeked inside.
It had MY name on it.
The doors opened.
SURPRISE!
The whole town was there.
270 people kept one secret.
From me.
My teacher even gave me a new video game.
Then she said, keep it down.
I live right under you."""
EMPH = {('It','MY'):'my*', ('From','me.'):'me*.', ('Then','down.'):'down*.', ('My','up.'):'up*.', ('My','down.'):'down*.',
        ('It\'s','Whittier,'):'whittier;', ('By','nine,'):'nine.', ('By','ten,'):'ten.', ('It\'s','lane,'):'lane;', ('Miss','it,'):'it.', ('By','lunch,'):'lunch:'}
SENTENCES = []
for ln in _T.split('\n'):
    s = []
    for w in ln.split(' '):
        sp = w.lower()
        if w.startswith('270'):
            sp = 'two hundred seventy'
        sp = EMPH.get((ln.split(' ')[0], w), sp)
        s.append((w, sp))
    SENTENCES.append(s)
