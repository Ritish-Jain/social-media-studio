---
name: daily-review
description: >
  This skill should be used when the user asks for a "daily review", "daily reel review", "check my numbers
  today", "how did my reels do", "aaj ke views batao", or when a scheduled daily task starts it. It reads views
  and comments on every platform, studies other accounts, writes the log and gives the next two ideas. It reads
  only.
---

# Daily review

Read `${CLAUDE_PLUGIN_ROOT}/references/ground-rules.md`. This is a **read-only** job: no posting, uploading, editing, deleting, following, liking, replying, boosting or settings, on any site. Found problems are reported, not fixed, unless the owner asks.

## Steps
1. **Start from memory.** If days were missed, cover them in one entry. Read `channel.md`, the last two entries of `learnings.md` and `tracker.csv`. Note the last totals and the time they were read.
2. **Read the platforms** through a connected official tool, or in the owner's signed-in browser in a new tab if `channel.md` allows it. Check the account name first.
   - Instagram: views of each reel; insights of reels from the last 7 days (viewers, skip rate, % watched, likes, comments, saves, shares, follows); followers
   - YouTube Studio: engaged views (a plain view now counts from the first frame), subscribers, stayed to watch, average view duration, where views come from, search words
   - Facebook: reel views and Page insights
   Unreachable or signed out: say which, skip it, go on. Put the numbers in `tracker.csv` with `read_at` as `YYYY-MM-DD HH:MM`.
3. **Read the comments.** What do people like, ask for or complain about? Draft up to 5 replies by the rules in ground-rules.md; the owner says yes or no to all at once.
4. **Check for trouble:** empty slots in the next 2 days, missing captions, posts without the AI label, failed uploads, strikes or warnings, and once a week Account Status on Instagram. Run `check_schedule.py`.
5. **Look at the similar accounts listed in `channel.md`. Read the comments there too: questions people ask are ideas.** At most 3 recent posts that did far better than that account's usual and are not in the notes yet. Method only.
6. **Judge.** Run `review_numbers.py`. Compare reels of similar age and the change per day. A fast first hour is not a hit, and a slow first day is not a failure. Correct yesterday's conclusion if today disagrees.
7. **Write one dated entry** at the end of the Daily log in `learnings.md`: table of numbers, change since last time, what seems to work, what was learned outside, next ideas. Keep older text. With more than 14 entries, shorten the oldest into one summary.
8. **Tell the owner in at most 10 short lines:** views per platform and the change; the best video and a possible reason; anything useful in the comments; what needs fixing today; one lesson from outside; two next ideas, each with a title, the first 2 seconds and one change to test.

## Make it run every day
Offer this once. After a yes, create a daily scheduled task, mid-morning in the owner's time zone. Scheduled runs start empty, so the task text needs: the channel folder path, the account links, the instruction to use this skill, the read-only rule, the sites to skip, and "if the browser cannot be reached, say so, check the files instead and do not invent numbers". The computer must be awake with the browser open for the numbers to be read.

The daily review looks; `grow` decides and changes.
