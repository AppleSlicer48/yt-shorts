# Blocky 3D story Shorts ("In this town...")
Original blocky characters rendered with three.js in headless Chrome (software GL, about 1 s a frame on 2 cores).
1. Write the story in vid4/script_data.py, then `tts.py am_adam 0.93`, `assemble.py`, `voice.py` (speeds voice and pitch up 1.38x, sets pauses).
2. `npm i three`, copy Montserrat to mont.ttf, serve this folder on port 8123.
3. `node snap.js all .5` draws one still per shot (4th argument .4 = small and fast). `node render.js 0 2` and `node render.js 1 2` write one mp4 per shot into seg/.
4. `mix.py` composes the original music, places the effects by word time and mixes. Crowd voices are Kokoro recordings in crowd/.
kit.js = characters, crowds, confetti, snow. sets.js = places. main.js = cast, lights, shots, captions.
