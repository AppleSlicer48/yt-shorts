# "Why" videos in the clean 3D look (Remotion). Saturday, Sunday, Monday.
William saw a 15-second sample (manhole covers) on Dec 30, 2026 and said yes to using this look for the "Why" videos. He did not like the old free voice or the dreamy humming music in the first sample.
This folder is that sample, complete. Read src/ before you start: it is the quality bar, not a template to refill.

## Look
- One small, bright 3D street, room or table. The object the question is about is the star, has a face (big eyes, simple mouth) and reacts. Second objects get faces too.
- Soft shadows, rounded edges, clean solid colors, light sky. No smudge layer, no film grain, no banner box, no wooden mannequins, no logos, no characters that look like famous ones.
- Frame 0: the object is big and already moving. A new action, camera move or cut about every 1 to 1.5 seconds.
- Show the reason, don't only say it: cut-aways, arrows that grow between two real points of the scene (Ruler in Measurements.tsx), numbers in rounded labels. Every number must be true and must match what is drawn.
- Captions: Captions.tsx as is (Montserrat, 2-4 words, yellow pill on the spoken word). Set SPLIT for the new sentences. Keep faces and labels out of y 1290-1450, and nothing important below y 1500.
- Use new sets, colors and objects for each video. Don't reuse the street every time.

## Script
FIRST read pipeline/OPENINGS.md and do it: write three openings, score them, use the best one. Record the voice only after that.
35-45 seconds, about 9-10 sentences, 100-130 words, same structure and fact rules as the daily task's "Why" sections (question, wrong guess, real reason step by step, twist, last line leads back to the start). Don't open with "Why are": it is heard as "wire". Use "Why do", "Why is" or put the object first.

## Voice: Adam (ElevenLabs), same as the story days
Follow steps 1-6 of story_voice.txt with these changes: script_data.py goes in /home/claude/why/ and `build_voice.sh <saved result>` replaces the build step. About 350 credits per video. If ElevenLabs is missing or fails, use the free voice as story_voice.txt says, and say so in the final message.

## Music and sounds
See music_choice.txt. tools/mix_example.py makes voice + music + effects (`python3 mix_example.py B`: William picked B, chill piano and a slow beat). Copy it to /home/claude/why/, set the total length, and write new effect times (P(...) lines) for the new scenes. Keep it original. No humming or whistling lead. Finish with loudnorm to -14 LUFS, true peak -1.5.

## Build
1. mkdir -p /home/claude/why && cp -r pipeline/remotion_why /home/claude/why/app && cd /home/claude/why/app && npm ci
2. Script, facts, voice, then src/timeline.json (build_voice.sh writes it).
3. Write the new scenes: motion.ts (where things are at time t), World.tsx (3D), Measurements.tsx (arrows, labels), Root.tsx (durationInFrames = total x 30; keep id "WhyVideo"). Everything is a function of the frame: no useFrame, no CSS animation, random() from remotion only. Set warp()'s VOICE and SCENE to the same numbers, or write scene times straight from the voice. npx tsc --noEmit must be clean.
4. ./render.sh stills "0,20,40,..." for every shot. Look at them. Fix. Repeat.
5. Render in parts of 300 frames, one after another, as background commands or one command each (300 frames take about 6 minutes; a 40-second video takes about 25). Then ./render.sh join. Never end the turn while a part is still rendering.
6. Add the sound: ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -shortest <Title>.mp4
7. Do the daily task's VIEWER REVIEW (step 4b), check the transcript, then publish. Save the video's own src files and script under pipeline/remotion_why/done/<topic>/ (no node_modules, no video).
If it can't be finished or fails its checks twice, make the video in the old cartoon style instead so there is still a post, and say so.
