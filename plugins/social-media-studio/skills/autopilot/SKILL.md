---
name: autopilot
description: >
  This skill should be used when the user wants Claude and its agents to run a channel end to end: "run my
  channel", "do all the social media work", "make the next batch", "autopilot", "sab kaam khud karo", "find
  ideas, make videos, schedule, analyse and improve". It gives each step to an agent, sets up daily tasks and
  keeps the loop going.
---

# Autopilot: a team that runs the channel

Read `${CLAUDE_PLUGIN_ROOT}/references/ground-rules.md`, then the channel's `channel.md` and the end of `learnings.md`. No channel folder yet: use `start`.

## The plugin chooses the next agent
Do not choose from memory. Ask the router, which reads the state of every video on disk:

`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/next_step.py "<channel folder>"`

It prints `NEXT` (the agent), `TASK`, `VIDEOS`, and `OWNER` for anything waiting for a yes. Then:
1. Show it on the dashboard: `next_step.py "<channel folder>" --work <agent> "one plain sentence in the owner's language"`. Do this also when you do the job yourself, and again at each new stage (script done, voice, drawing, building), or the page shows old news. Then start that agent with that task for those videos, and the files the agent before it left.
2. Wait for its report, then check the result yourself: open the file, read the row.
3. Save the status with the same script; it answers with the next agent: `next_step.py "<channel folder>" --set c001 made`. Add a platform name for one platform only, and `"note=..."` for a reason. New ideas: `--add "Title" "Topic" "reel"`, with `date=YYYY-MM-DD` when it must go out on that day. Do not edit or read `tracker.csv` whole by hand.
   `NOT SAVED` means the work behind a status is missing. Get it done by the agent it belongs to. Never write the file yourself to get past it.
   After POST or `checked`, change nothing more in the video or plan. Small wishes wait for the next one. If something really has to change, set it back to `fix`, so that it is checked again.
4. Repeat until it says `nobody`, or only the owner can move things on.

Each agent works from what the one before it left in `6-working-files/<id>/`:

| Agent | Reads | Leaves |
|---|---|---|
| trend-scout | the live web, `learnings.md` | `trends.csv`: every video looked at; `research.md`: the ones that count, why they work, facts |
| script-writer | `research.md` | `script.md`: which trend it is built on, the words, the video plan |
| video-producer | `script.md` with its "Built on" part | pictures, voice, the finished video, cover, caption |
| quality-checker | the finished video and both files | `check.md` (the main session saves it) |
| publisher | video, caption, tracker | posts that were read back |
| growth-analyst | the numbers | lessons in `learnings.md`, which trend-scout reads next |

**Research needs a way to see real videos with date and views**: a tool such as vidIQ, or a browser (Claude's own one in the desktop app is enough). Plain web search rarely shows them. If you have neither, stop there. No `plan.md`, no list of ideas, no sample script from general knowledge, even if the owner asked for "only a plan": they would take it for research. Tell the owner in one line to open this in the Claude desktop app or to connect vidIQ (free plan), and park the idea as the router says.

**Only a plan** (`Make videos and captions: no`): the router goes as far as script, video plan, date and a check of the plan. If the quality-checker says FIX, let the script-writer repair it, then have it checked again and replace `plan-check.md`. When the owner says "make the video", write `yes` and go on.

Before the publisher, look yourself whether a posting tool or an allowed signed-in browser is there. If not, do not start the agent: set the row to `approved` with `wait_until=` 12 hours later and the reason in `note`, which shows on the dashboard, and go on. In the report give the owner the file, the caption file and the time, so they can post it by phone. When the owner has connected something, clear it with `wait_until=`.

With `Schedule or publish: yes` do not stop between steps. Go round until the router says `nobody`.

Show `OWNER` lines to the owner once as one question for the whole batch, and keep working meanwhile. Write their yes as status `approved` with the date in `note`.

After every step the script also rewrites `dashboard.html` in the channel folder: who works now, every video, the week, the results. Tell the owner once to open it; it refreshes itself. In the Claude app, where the folder is not on their computer, send the file or publish it as a private artifact and update that one.

`stopped` is for videos that were dropped. One video has one `id` and one row per platform, and all its rows move together until posting. Give one script-writer 3 to 5 ideas at once, and write a single script yourself: starting an agent costs more than it saves for one small job. The quality-checker is always a separate agent. Publishing never runs in parallel, because two agents would fight over one account.

With a new style, voice or format, make one video first and look at it critically before making more. Show it if the owner wants to see batches. Then work in batches of 3 to 5.

## Briefing an agent
Agents start empty. Give each one: the channel folder path, the plugin's references path, its exact task and count, the permissions that apply, where to save, and what to report. An agent's "done" is a claim.

If agents cannot be started here, do each job yourself with the agent's file as your brief, in the order the router gives. Do the quality check last and from the finished file alone, as if you had never seen it.

## Making new agents
When a channel needs a role the team lacks (a scripture or science fact checker, a translator, a songwriter, a comment helper, a thumbnail artist), create it:
1. Write `team/<role>.md` in the channel folder: goal, inputs, steps, what it may never do, output form.
2. Start a general agent with that file as its brief.
3. After two good uses note the role in `channel.md`. Improve the file when it makes a mistake, and delete roles nobody uses.

A new role gets no more permission than the owner has given. Only add one that does a job better alone; more agents cost more of the owner's usage.

## Permissions
Follow the Permission part of `channel.md`. A standing yes covers only what it names (kind of post, platforms, times). The list of things that still need a question is in ground-rules.md. Claude's own permission prompts still appear, and that is normal.

## Keep it going while the owner is away
One scheduled task a day does everything. Several tasks would start empty each time, read the same files again and get in each other's way.

**First settle where the channel folder is**, because a scheduled run starts in a new chat and sees none of this chat's files:
- On the owner's computer: create the task so that it needs this computer, with the channel folder attached. The computer must be awake. Posts already scheduled on a platform go out without it.
- Only in Claude's cloud workspace: a scheduled task cannot open it. Ask once for a folder on the computer and copy the channel there. Until then plan a message back into this same chat for tomorrow, and plan the next one at the end of each run. Tell the owner that the cloud copy is not kept for ever.

Pick a time at least 3 hours before the first posting slot, in the owner's time zone. Task text, with the real values filled in:

> Run my channel for today. Channel folder: `<full path>`. Use the Social Media Studio plugin, skill `autopilot`.
> 1. Read `channel.md` and the last two entries of `learnings.md`. If days were missed, cover them in one entry.
> 2. No entry for today yet: do the `daily-review`. On `<weekday>` do `grow` as well. If a test is already running, continue it and start no second one.
> 3. Posts that went live since the last log entry: caption right, AI label set where needed.
> 4. Run the router and follow it until it says `nobody` or only the owner can go on. Make at most 2 new videos in this run, and scripts only for those; other ideas wait as `idea`.
> 5. End with at most 6 lines: posted, made, learned, needs me. They replace the reports named in the other skills.
> Keep to the Permission part of `channel.md`. Never type a password, spend over the limit, delete, or change account settings. Folder cannot be opened: say so and stop. Plugin missing: say so and stop. Browser, connector or numbers missing: note it, go on with the rest, and never invent a number.

Create it after a yes ("do everything by yourself" is one), then start it once by hand if the tool allows that, and check that the run found the folder. If a row has been `posting` for less than 2 hours, another run is at work, so leave accounts and browser alone.

## Report
At most 8 short lines: what was made, what goes out when, what was learned, what waits for the owner.
