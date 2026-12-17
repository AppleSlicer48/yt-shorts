import json
# (display word, start, explicit_end or None) per sentence, from vidIQ word-level transcription of Jessica's voiceover
S = [
 [("Why",.12),("do",.26),("students",.46),("in",.84),("Japan",1.04),("eat",1.28),("KitKats",1.80),("right",2.40),("before",2.80),("big",3.10),("tests?",3.38,3.90)],
 [("And",4.28),("no,",4.50,4.95),("it's",5.12),("not",5.44),("for",5.76),("the",6.00),("sugar",6.12),("rush.",6.40,6.80)],
 [("It's",7.20),("because",7.46),("of",7.70),("the",7.90),("name.",8.02,8.40)],
 [("In",8.98),("Japan,",9.12),("Kit",9.44,9.90),("Kat",10.14),("sounds",10.32),("almost",10.68),("exactly",11.04),("like",11.80,12.10),("kitto",12.20),("katsu.",12.62,13.10)],
 [("And",13.40),("kitto",13.64),("katsu",13.94),("means...",14.28,14.75),("you",14.84,15.30),("will",15.50),("surely",15.68),("win!",16.18,16.72)],
 [("So",17.16),("KitKats",17.32),("became",17.88),("good",18.24),("luck",18.54),("charms,",18.80,19.16),("and",19.54),("every",19.68),("January,",20.10,20.80),("during",21.02),("exam",21.12),("season,",21.46,21.80),("sales",21.88,22.40),("would",22.64),("jump.",22.98,23.52)],
 [("Then",23.78,24.10),("it",24.20),("got",24.46),("even",24.72),("crazier.",24.98,25.72)],
 [("In",26.30),("2009,",26.42,27.20),("Nestlé",27.68),("even",27.94),("teamed",28.22),("up",28.54),("with",28.78),("Japan",28.96),("Post,",29.36,29.66),("so",29.66,30.10),("you",30.36),("could",30.50),("mail",30.64),("a",30.96),("KitKat",31.18),("like",31.58),("a",31.82),("postcard.",31.94,32.60)],
 [("Japan",32.84),("has",33.14),("also",33.36),("made",33.70),("over",34.02),("300",34.26),("KitKat",34.98,35.60),("flavors,",35.84,36.10),("like",36.14,36.60),("wasabi,",36.90,37.60),("soy",37.90),("sauce,",38.12,38.60),("and",38.72),("sweet",38.86),("potato.",39.10,39.44)],
 [("For",39.96),("a",40.12),("while,",40.26,40.70),("it",40.90),("was",41.00),("Japan's",41.14),("best-selling",41.64,42.40),("candy.",42.48,42.98)],
 [("So",43.44),("if",43.62),("you",43.92),("see",44.02),("a",44.24),("student",44.38),("in",44.68),("Japan",44.90),("with",45.18,45.50),("a",45.58),("KitKat",45.68,46.15),("before",46.24),("a",46.52),("test...",46.72,47.10),("now",47.22,47.70),("you",48.04),("know",48.24),("why.",48.36,48.90)],
]
TOTAL = 49.6
sents = []
for i, s in enumerate(S):
    words = []
    for k, w in enumerate(s):
        t0 = w[1]
        if len(w) > 2:
            t1 = w[2]
        else:
            t1 = s[k + 1][1] if k + 1 < len(s) else t0 + 0.4
        words.append({'w': w[0], 't0': round(t0, 3), 't1': round(t1, 3)})
    sents.append({'i': i, 't0': words[0]['t0'], 't1': words[-1]['t1'], 'words': words})
json.dump({'total': TOTAL, 'sentences': sents}, open('/home/claude/vid4/voice/timeline.json', 'w'), indent=1)
for s in sents:
    print(s['i'], s['t0'], s['t1'], ' '.join(w['w'] for w in s['words']))
