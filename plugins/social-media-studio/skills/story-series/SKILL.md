---
name: story-series
description: >
  This skill should be used when the user wants one story told in several parts: "story series", "reel series
  with parts", "part 1 part 2", "thriller reels", "cliffhanger", "kahani ke parts banao", "web series for
  Instagram". It plans the story, fixed characters, cliffhangers, production and posting.
---

# A story people come back for

Read `${CLAUDE_PLUGIN_ROOT}/references/ground-rules.md` and `what-works.md`. No channel folder yet: make it as in `start`, step 2. Later parts usually get fewer views than part 1, so each part must also work for someone who sees it first.

## 1. Write the truth before the parts
- **One line**: who wants what, what strange rule or event stands in the way, what it costs. If the line does not make someone say "and then?", change it.
- **The truth**: what really happened, in order. Every clue must be fair.
- **Rules of the world**: at most 5, never broken.
- **Clues** for people who watch again: a clock, a ring, a person who is never surprised.
- **One object or sound** that returns and changes meaning.

Save all this and the list of parts in `6-working-files/series-plan.md`; for a series it takes the place of `research.md`. Give each part a row: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/next_step.py "<channel folder>" --add "Part 1: title" "<series name>" "series" date=YYYY-MM-DD`.

Use 5 to 10 parts of 40 to 60 seconds. Familiar life plus one impossible thing works better than a big fantasy world. Original plot, names and looks.

## 2. Each part
| Time | What |
|---|---|
| 0 to 3 s | the strangest moment of this part, already happening |
| by 8 s | where we are, in one line, for a new viewer |
| middle | one step forward, one thing gets worse, new shot every 1 to 3 s |
| last 5 s | an answer that opens a worse question; stop at the tense moment |
| end | "Part 3 tomorrow" and the fixed time; a small "Part 2 of 5" has been on screen since the first seconds |

Cliffhangers that work: the caller is already in the room; the recording shows two of her; the helper knows too much; the list has one more name. Never cheat by undoing the cliffhanger in the next part.

Silence is allowed in the saddest scene. Show phone screens and messages large and for long enough to read.

## 3. Characters
Make a sheet for each person in `3-characters`: front, side, back, close-up, and one line of looks that is pasted into every prompt (hair, clothes, one object). One voice each. In every shot compare face, clothes and objects with the sheet. Without a picture tool, write the line of looks and draw simple figures in code.

## 4. Make
Write all the parts. Make part 1, look at it hard, show it if the owner wants to see batches, and change the story or style now while it is cheap. Part 1 goes out at least 3 days from now, so the rest can be made and watched in a row first. Use the script-writer, video-producer and quality-checker agents; tell the checker the rules, looks and clues.

## 5. Post
One part a day at a fixed time, part number on the cover, a pinned comment with the way to the previous part, all parts in a YouTube playlist or an Instagram highlight. For each part cut a 10 to 15 second teaser for stories that stops before the answer. Caption: one tense line, one question people can argue about, "fiction".

After part 3 read the comments. Viewers' favourites can get longer scenes; the truth stays as it is. At the end leave one small open door, and make season 2 only if people ask.
