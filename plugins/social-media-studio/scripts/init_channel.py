#!/usr/bin/env python3
"""Create the working folder for one channel. Existing files are never overwritten.
Usage: python3 init_channel.py "/path/to/My Channel"
"""
import csv, sys
from pathlib import Path
from trends import COLUMNS as TRENDS

FOLDERS = ["1-coming", "2-posted", "3-characters", "4-audio/voices", "4-audio/music",
           "5-pictures-and-clips", "6-working-files", "private", "team"]
COLUMNS = ["id", "title", "topic", "format", "platform", "date", "time", "status", "caption_file",
           "realistic_ai", "ai_label", "length_s", "views", "viewers", "watch_pct", "stayed_pct",
           "likes", "comments", "saves", "shares", "follows", "read_at", "tries", "wait_until", "source", "note"]

CHANNEL = """# Channel

- Name:
- One-line promise (who it is for, what they get, how often):
- Language (and script, for example Hinglish):
- Tone:
- Three sentences the owner really wrote or said:
- Themes (3) and the share of each:
- Similar accounts to watch:
- Goal (followers, income, customers) and by when:
- Platforms and handles:
- Tools to use (pictures, voice, posting, research):
- Made for kids: yes / no
- Time zone:

## Look and sound
- Picture style line (paste into every picture prompt):
- Colours, font, key-word colour:
- Voices (one per character, never changed):
- Recurring characters: see 3-characters/

## Posting
- Slots:
- Most uploads in one day per platform: 5
- Most uploads in one go: 5

## Permission (what may be done without asking each time)
- Make videos and captions: yes      (no = only plans: research, script, video plan, dates, and a check of the plan)
- Schedule or publish: ask      (yes = everything on the channel's topic goes out by itself)
- Use my own browser on Facebook and Instagram: ask
- Reply to comments: ask
- Monthly limit in USD: 0

## Never
- Topics, words, people or claims to avoid:
"""
LEARN = """# Learnings

Read the last entries before making anything. Newest at the bottom. Date every number.

## Rules that hold so far (with the evidence)

## Being tested now (one change at a time)

## Daily log
"""

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).expanduser()
    for f in FOLDERS:
        (root / f).mkdir(parents=True, exist_ok=True)
    made = []
    for name, text in {"channel.md": CHANNEL, "learnings.md": LEARN, "ideas.md": "# Ideas\n\n| Score | Idea | First 2 seconds | Words people type | Why now | Status |\n|---|---|---|---|---|---|\n"}.items():
        p = root / name
        if not p.exists():
            p.write_text(text, encoding="utf-8"); made.append(name)
    g = root / ".gitignore"
    if not g.exists(): g.write_text("private/\n")          # keys never leave this folder
    for name, columns in (("tracker.csv", COLUMNS), ("trends.csv", TRENDS)):
        t = root / name
        if not t.exists():
            with t.open("w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerow(columns)
            made.append(name)
    print("Folder ready:", root)
    print("New files:", ", ".join(made) or "none, everything was already there")

if __name__ == "__main__":
    main()
