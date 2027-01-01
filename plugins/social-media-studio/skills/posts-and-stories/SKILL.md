---
name: posts-and-stories
description: >
  This skill should be used when the user asks for "Instagram stories", "picture posts", "carousel",
  "wallpaper post", "quiz story", "greeting post", "festival post", "story daalo", or wants something between
  reels. It makes pictures and short stories that keep followers close.
---

# Stories and picture posts

Read `${CLAUDE_PLUGIN_ROOT}/references/ground-rules.md`. Reels bring new people; stories and posts keep the ones who came. They are quick, and they still go out when video uploads are limited.

Give each post or story its own row: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/next_step.py "<channel folder>" --add "Title" "Topic" "carousel"` (or `picture`, `story`), then `--set <id> made` when the files are in `1-coming`. The quality-checker looks at pictures too.

## Stories (1080x1920, two a day is plenty)
Rotate, so the page feels alive:
- a greeting tied to the day, with one useful line
- a 10 to 15 second teaser that stops before the answer, with the time of the reel
- a quiz in the morning, the answer in the evening, as a story or a video
- "choose the next one: A or B"
- one small habit for today
- behind the work: a sketch beside the finished picture

One thought per story, big text in the middle two thirds. Add poll, link and question stickers in the phone app when the web tool has none; otherwise ask for a reply. Make the next set before the last one goes out, and save good ones as highlights.

## Picture posts
- **Wallpaper**: one striking picture, clean middle for the clock, no text, say it is free to save. Say HD only if it is.
- **Carousel**: 5 to 8 pictures. First: the question. One point each. Last: save it or send it to someone.
- **Date post**: prepared days ahead, no promise of luck.

Instagram 1080x1350. Make one master photo or painting and crop it for each platform. Slides with text are drawn once per size. Draw text with code, not with the picture tool, and check the spelling. Write one sentence of alt text for every picture.

## Replies
Follow the Replies part of `ground-rules.md`.

Post with `schedule-posts`.
