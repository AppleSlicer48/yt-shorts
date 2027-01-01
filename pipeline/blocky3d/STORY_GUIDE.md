# Story days: blocky 3D "In this town..." Shorts
Quality bar: the Whittier video (this folder is its full source). Match its look, pace and sound.

## Story
- First person, told by a kid (Leo and his friends are ours; reuse them). 55-75 s, about 210-250 words, 34-40 short sentences.
- FIRST read pipeline/OPENINGS.md and do it: write three openings, score them, use the best one. Record the voice only after that.
- Line 1 is the whole hook: "In this town, <the strange true thing>." Say the place's real name by about second 9 ("And this town is real.").
- The strange fact causes a problem for the kid. A joke, new fact or new picture every 2-4 s. A twist near the end. The last line calls back to a joke from the first 10 s and loops into line 1.
- The kid, family and plot are invented. EVERY claim about the place must be true, checked in 2+ sources. Say "almost everyone", "about", "can get". Leave out what sources disagree on. Never name or draw a real resident.
- Light and funny only: no deaths, disasters, crime, war, illness. Don't mock the people who live there.
- Change the plot every time. Never reuse the surprise party or the dig-your-own-room circle, or swap a new place into an old script: YouTube limits repetitive, template-made channels.
- Title: "In This Town, <strange thing>", under 60 characters, no hashtags. Description names the place and says the characters are made up.

## Look
- Our own characters only (kit.js Guy). Never Roblox's logo, name, avatars or faces, and nobody's real likeness. Don't put "Roblox" in titles or tags.
- 45-60 shots, a cut about every 1.3 s, on word times. Mix extreme face close-ups, wide shots and moving cameras. Build new sets in sets.js for each place; reuse kit.js, and reuse only sets that fit.
- Captions stay at y about 1420 and must not cover a face (use capY per shot). Nothing important in the bottom 350 px.
- No hard-coded times: use S[i].t0, S[i].t1, w(i,k), a(i).

## Voice (user feedback Dec 26: "sounded like one continuous line", and "lives" was said like "nine lives")
- FIRST CHOICE: Adam from ElevenLabs. Follow story_voice.txt in the repo root (voice_eleven.py replaces tts.py, assemble.py and voice.py). The next lines about Kokoro are the backup.
- Backup: Kokoro am_adam 0.90, then voice.py (speed and pitch up 1.38x). About 4.4 words/s while speaking.
- A real breath after every sentence: 0.25-0.5 s, 0.5-0.85 s before a twist. Fill the GAP list in voice.py with one number per sentence.
- Commas need a real pause. If voice.py stops with "not quiet", change that word's spoken mark to ; : or . in EMPH and record again.
- Add * to a spoken word to stress it (my*). tts.py prints every two-way word (live, read, close...): check each one. Use word=2 for the other reading.

## Sound
- Original music only (mix.py loop). Change chords, tempo or melody a little for each video. Never copy a real song.
- mix.py's effects are tied to Whittier's sentence numbers: rewrite them for the new story. Keep effects off the words.
- Run mixcheck.py. If the full mix is misheard but voice.wav alone is not, remove one sound at a time until it is clear. About -14.5 LUFS.

## Steps
1. mkdir -p /home/claude/wt && cp -r pipeline/blocky3d/. /home/claude/wt/ && cd /home/claude/wt && npm init -y && npm i three && cp "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf" mont.ttf
2. Write /home/claude/vid4/script_data.py (see script_data_whittier.py). Voice: follow story_voice.txt (Adam). Backup only: in vid4 tts.py am_adam 0.90, then assemble.py, then voice.py in wt. Then check.py. Write env.json (voice loudness per frame, see make_env.py).
3. Start `python3 -m http.server 8123` in wt in the background. Write shots in main.js.
4. `node snap.js all .06,.4,.75,.97 .4` then `python3 strip.py`: LOOK at every strip and fix problems. Then a few full-size stills.
5. mix.py, mixcheck.py.
6. Render once: `node render.js 0 2` and `node render.js 1 2` together, 30-40 minutes. Wait for DONE in both; never end the turn while it runs.
7. Join seg/*.mp4 with the concat demuxer (-c copy) and mix.wav (aac 256k). Check length, loudness, black frames and a contact sheet.
8. Save the new story's files as pipeline/blocky3d/stories/<place>/ (script_data.py, main.js, sets.js, mix.py, timeline.json). Keep shared fixes in kit.js. Don't overwrite Whittier's files.

## Place queue (take the first unchecked; every hook is a LEAD to verify, not a fact; skip it if it isn't true or isn't light)
- [x] Whittier, Alaska: almost everyone lives in one building (made 2026-12-26)
- [x] Coober Pedy, Australia: many people live underground (made 2026-12-30; kid digs his own room, digs in a circle)
- [x] Green Bank, West Virginia: radio quiet zone, cell phones barely work (made 2027-01-01; kid thinks a buzz is aliens, it's his dog's broken bed heater)
- [ ] Mackinac Island, Michigan: no cars, horses instead
- [ ] Rabbit Hash, Kentucky: the mayor is a dog
- [ ] Monowi, Nebraska: a town of one (never use the resident's name or story details)
- [ ] Point Roberts, Washington: you drive through another country to reach the rest of the state
- [ ] Rjukan, Norway: giant mirrors bring the winter sun
- [ ] Supai, Arizona: the mail comes by mule (be respectful of the Havasupai community)
- [ ] Giethoorn, Netherlands: canals instead of roads
- [ ] Baarle-Nassau and Baarle-Hertog: the border runs through houses
- [ ] Setenil de las Bodegas, Spain: houses under a giant rock
- [ ] Casey, Illinois: the world's biggest everyday things
- [ ] Tashirojima, Japan: more cats than people
- [ ] Longyearbyen, Svalbard: months without sun
