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
1. Start that agent with that task for those videos, and the files the agent before it left.
2. Wait for its report, then check the result yourself: open the file, read the row.
3. Save the status with the same script; it answers with the next agent: `next_step.py "<channel folder>" --set c001 made`. Add a platform name for one platform only, and `"note=..."` for a reason. New ideas: `--add "Title" "Topic" "reel"`, with `date=YYYY-MM-DD` when it must go out on that day. Do not edit or read `tracker.csv` whole by hand.
4. Repeat until it says `nobody`, or only the owner can move things on.

Each agent works from what the one before it left in `6-working-files/<id>/`:

| Agent | Reads | Leaves |
|---|---|---|
| trend-scout | the live web, `learnings.md` | `research.md`: trending videos on the topic, why they work, facts |
| script-writer | `research.md` | `script.md` |
| video-producer | `script.md` | pictures, voice, the finished video, cover, caption |
| quality-checker | the finished video and both files | `check.md` (the main session saves it) |
| publisher | video, caption, tracker | posts that were read back |
| growth-analyst | the numbers | lessons in `learnings.md`, which trend-scout reads next |

Before the publisher, look yourself whether a posting tool or an allowed signed-in browser is there. If not, do not start the agent: set the row to `approved` with `wait_until=` 12 hours later and the reason in `note`, which shows on the dashboard, and go on. When the owner has connected something, clear it with `wait_until=`.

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
After a yes, set up scheduled tasks with the session's scheduling tool:
- **Daily**: `daily-review`, reading only
- **After each post goes live**: AI label where needed, caption check
- **Twice a week**: make the next batch when fewer than 3 days are planned (`check_schedule.py` shows this)
- **Weekly**: `grow`

Each task first catches up: compare today with the last log date, then run the router. If a row has been `posting` for less than 2 hours, another task is at work, so leave accounts and browser alone.

Every task text stands alone: channel folder, accounts to use, steps, what it must not do, and what to do if the computer or browser is off (skip, note it, go on). Tell the owner that tasks which use their browser need the computer awake, while posts already scheduled on the platforms go out with it off.

## Report
At most 8 short lines: what was made, what goes out when, what was learned, what waits for the owner.
