---
name: schedule-posts
description: >
  This skill should be used when the user asks to "schedule these", "post this reel", "upload to YouTube",
  "post on Instagram and Facebook", "fill my calendar", "reel upload karo", "check what is scheduled", or
  when captions, labels or dates on the platforms need checking or fixing.
---

# Schedule and publish

Read `${CLAUDE_PLUGIN_ROOT}/references/ground-rules.md`, `posting-checklist.md` and `platform-facts.md`. Publishing is public, so nothing goes out without the owner's yes or a standing yes in `channel.md`.

## Plan the slots
- Same video, same day, same time on every platform.
- New channel: 1 a day. Steady and good: up to 3. More rarely helps and brings limits.
- Put the strongest video in the best slot. Use the platform's own "active times" and the hour table of `review_numbers.py`. Until there are about 5 posts per slot, the best hour is a guess.
- Keep 3 to 7 days ready. Leave a slot free for a date or a hot topic.

Write the plan in `tracker.csv`, one row per video and platform, and run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check_schedule.py <tracker.csv>`. Without a standing yes, show the owner a short table (video, day, time, platforms, first caption line) and ask for one yes for the batch.

## Put it in
Use a connected official tool first (Buffer, Metricool, Postiz or similar). Otherwise use the owner's signed-in browser with Meta Business Suite and YouTube Studio, if `channel.md` allows it, following the checklist. The publisher agent can do this after the yes.

If a file is too large for the browser tool, make a smaller copy (about 2,500 kbps is fine for a 1080x1920 reel) or ask the owner to choose the file in the upload window.

No browser: give a ready pack instead, with each video, caption and time in order, and short phone steps.

## YouTube details
Typed words first in the title. Two useful description lines, then source and AI note. Correct playlist, language, kids setting and AI answer. Link a Short to a long video with "related video". Pin a question as a comment where comments are on.

## Afterwards
Read back every post on the platform, update the tracker and run the check again. Report only what was seen on screen. If something is blocked, say what, since when, and when it will be tried again.
