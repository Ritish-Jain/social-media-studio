---
name: make-reel
description: >
  This skill should be used when the user asks to "make a reel", "make a Short", "create a video", "make a
  YouTube video", "reel bana do", "video banao", "turn this into a reel", or wants to fix or improve one. It
  goes from idea to a finished, checked video file with voice, captions, cover and caption text.
---

# Make a reel, Short or long video

Read `${CLAUDE_PLUGIN_ROOT}/references/ground-rules.md`, `what-works.md` and `tools.md`. In a channel folder, read `channel.md` and `learnings.md` too.

## 1. Script
In a channel folder the router decides: an idea of your own starts with the trend-scout, one the owner asked for is added with `source=owner`.

Use the script-writer agent or follow its format. Before going on, test it:
- With the sound off, does frame one make a stranger curious?
- What is new at second 3 and at second 7?
- Can one sentence say what the video is about?
- Who would send this to whom?

## 2. Pictures and clips
Show real scenes with characters, not text on a background. Bright, clear pictures unless the story needs night. Keep one style line. One picture can give several shots: wide, close on the face, close on a hand. Mix two or three moving clips into stills if the tools allow.

Look at every picture before using it.

## 3. Voice and music
One natural voice, native to the language. Record all lines in one take with long pauses, cut them, and name them in order. Music without words, quiet under the voice. Use sound effects for events: a door, a bell, thunder.

`scripts/media.py voice` always tries the best voice first and falls back to the free built-in one (Hindi, English and Punjabi). Write Hindi lines in Devanagari with numbers as words, even when the captions are Hinglish. **Every video speaks.** All words on screen are also spoken, the title too. `make_reel.py` stops if the plan has no voice; `silent` with a reason is only for the case that no voice can be made at all.

Make the voice **first**: `media.py` prints the length of every line, then cut or draw each shot to its line. If the pictures exist already, give each line `fit` seconds, and `at` in the plan. Music and effects sink by themselves while somebody speaks; `make_reel.py` prints how far the voice stands above them and warns where it is hard to understand. Punjabi without a Gemini key has a Hindi speaker's accent: tell the owner once.

Most people listen on a phone, which plays no bass. Give every drum, hit and chord a part between 300 and 3000 Hz; `check_video.py` finds moments that are silent on a phone.

No picture tool: draw moving scenes with code. `examples/drawn-reel` in the plugin folder is a complete reel made that way (`draw.py` draws characters with faces, water, hands and light; `sound.py` makes the effects; run both with `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/toolbox.py run draw.py`, which brings skia along). Reuse its helpers and draw new scenes. Things must move, a face makes people care, and the picture fills the whole frame: no empty strip under the characters, and a different place or view in at least every third shot.

## 4. Build
Write a `plan.json` and run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/make_reel.py plan.json`. The script's head explains every field. Shots can start on a voice line, so cuts land on words. Typical:

```json
{"out": "../1-coming/c001 - Who rang the bell.mp4", "title": "Who rang the bell?", "keywords": ["bell"],
 "voice": [{"file": "l1.wav", "text": "At night the bell rang by itself."}, {"file": "l2.wav", "text": "Nobody was there."}],
 "shots": [{"src": "bell.png", "line": 0, "zoom": [1.0, 1.15]}, {"src": "face.png", "start": 1.8, "focus": [0.5, 0.3]}, {"src": "yard.mp4", "line": 1}],
 "sfx": [{"file": "bell.wav", "at": 0.9}], "music": "night.mp3"}
```

For a long video use `"size": [1920, 1080]`. Join several short stories rather than stretching one. Put the best moment first, add chapters, and make the thumbnail a big face, at most 4 words, and an empty bottom right corner.

## 5. Check
Run `check_video.py`, open the contact sheet, and repair what you see. In a channel folder stop here: the router sends the video to the quality-checker next. For a single video outside a channel, use the quality-checker agent now, then hand the video over. Tell it if the video is for children.

## 6. Finish
Save video, cover and caption text with one name. Caption: first sentence in typed words, one line that invites an answer, source or fiction note, "link in profile" instead of a link, at most 5 hashtags. In a channel folder add or update one row per platform in `tracker.csv` with status `made`. Use `next_step.py`, never an editor.

## Fixing a weak reel
Change the first 3 seconds first: new opening picture, the question on frame one, voice earlier. Next the still stretches. Change the topic last, because then it is a different video.
