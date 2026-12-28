# 3D "look inside" videos (first one: the claw machine, made in chat on 2026-12-27/28 as a test the user has to approve)
Why: vidIQ + TikTok research on Dec 27 found small accounts breaking out with real-3D videos that ask a question about an everyday object, cut it open, and end on a silly joke.
How it is built: three.js in headless Chrome, one mp4 per shot, same method as ../blocky3d. Work folder was /home/claude/cw/www (paths are hard-coded).
- models.js: fur(), Bear, Claw (cut-open shell, copper coil, sliding rod, linked fingers), Kid (style buns or boss). sets.js: machine, toy pile, control board. main.js: shots, gauge, captions.
- voice: ElevenLabs Jessica (cgSgspJ2msm6clMCkdW9), eleven_v4, 1 take, about 300 credits; voice_jess.py speeds it up 1.1x without changing pitch and adds pauses.
- mix.py: mystery bed + lounge loop for the last joke. sheet2.sh tiles test frames.
Sources for the facts are in script_data.py.
Lessons: cut-away in the middle, a face or a character in most shots, a gauge that shows the idea without words, a dumb twist at the end that loops to the start. Never let a character look like a famous one (first owner design had a red cap and mustache: changed).
