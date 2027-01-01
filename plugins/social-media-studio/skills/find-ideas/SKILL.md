---
name: find-ideas
description: >
  This skill should be used when the user asks "what should I post", "find ideas", "what is trending", "study
  this reel" or "study this page", "reel ideas do", "viral topic batao", or needs a content plan. It finds
  proven demand and turns it into original, scored ideas.
---

# Find ideas that people already want

Read `${CLAUDE_PLUGIN_ROOT}/references/ground-rules.md` and `what-works.md` beside it. Use the trend-scout agent when agents are available, or follow its steps. An idea is only called trending when `trends.py` says PROVEN or TRENDING; with TRENDING, tell the owner that the reason is a guess.

## Where to look
1. **The channel itself**: comments, and the posts with the most saves and shares. A winner deserves a second part or a sibling on the same feeling.
2. **Search suggestions**: type the start of 10 phrases on YouTube. Note the exact words, including how people spell them.
3. **Strong posts from the last 30 days**, each one a row in `trends.csv`, judged against that account's usual numbers. A small page with one post at 50 times its normal tells more than a big page's average day.
4. **The calendar**: festivals, exams, seasons and first days in the next 3 weeks. Date posts can rise fast but do not hit every time.

## Study a post
Write down: first 2 seconds, first spoken line, length, seconds between new pictures, text style, ending, caption's first line, numbers and the account's usual. If only some moments could be seen, say so. Keep the method; leave their pictures, words, sound and characters.

## Shapes that turn a topic into a video
- A person with one trouble asks, and gets a short answer
- "Why ...?" about something everyone has seen
- The part of a known story nobody tells
- An impossible event, then the cause
- A serious question with a silly answer (comedy explainer, 20 to 30 s, own jokes)
- A ladder: 10, 20, 30 ... and the surprise at the top
- A numbered list with a counter on screen
- Before and after; two choices, which one?

## Output
Save to `ideas.md`. In a channel folder also add each chosen idea with `next_step.py "<channel folder>" --add "Title" "Topic" "reel"`, which gives it an id, and put its `research.md` in that id's folder. An idea the owner brought gets `source=owner` at the end and needs no trend. Show the best 5: score, title, first 2 seconds, typed words, why now. Aim for a mix: about half close to what already works, a third new angles, the rest brave tries. Recommend one and say why. Write down which ideas the owner liked or refused, so the next list fits better.
