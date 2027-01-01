---
name: start
description: >
  This skill should be used when someone wants to begin or set up social media with no experience: "start a
  YouTube channel", "make me an Instagram page", "I want to grow on social media", "mera channel bana do",
  "reels kaise shuru karu", "do everything for me", or runs the plugin for the first time. It sets up the
  channel and makes the first video.
---

# Start: from nothing to a first video

Read `${CLAUDE_PLUGIN_ROOT}/references/ground-rules.md` first. The person may know nothing. Lead, decide, and show results early. A finished first video matters more than a perfect plan.

## 1. Ask once, then never again
Ask only these three, on one card, with suggestions to tap. Skip what is already answered; if all three are, ask nothing. If the person said "do everything" or is not there, choose the missing answers yourself and go on:
1. **Topic**, and who it is for. Suggest three narrow ones if they are unsure: "money tips for first-year students" beats "finance".
2. **Language**: Hindi, Hinglish, Punjabi, English or another.
3. **Tone**: funny, calm teacher, emotional, suspense, bold, or "you choose".

Choose everything else and say it in a few plain lines: name, style, length, one video a day, all three platforms, picture budget 0. Everything can be changed later. Write the answers in `channel.md`.

Do not ask about posting. `Schedule or publish` stays on `ask`, and you say in one line: "Nothing is posted before you say yes. Say 'post by yourself' if you never want to be asked." Only when they say that in their own words, write `yes`. If they want only ideas, scripts or a plan for now, write `Make videos and captions: no`; the router then stops at a checked plan with dates.

If the topic is for children use `kids-channel` as well. For one story in parts use `story-series`.

## 2. Prepare the folder
Scripts are run one at a time as plain `python3 "..."` commands (see ground-rules.md). Use the folder the person connected, otherwise a new one where you are working. Daily runs need the folder on the owner's own computer, so if this session can ask for access to one, ask once and do not wait for it. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/init_channel.py "<folder>/<channel name>"` and fill in `channel.md` (always the time zone as `Area/City`, such as Asia/Kolkata), with 3 themes and, if there are any, up to three sentences the owner really wrote or said, so the page sounds like them. Leave similar accounts to the trend-scout. Look at which tools are available (`references/tools.md`) and write the choice in `channel.md` under Tools.

## 3. Make the first video before the accounts
Follow `autopilot` from here. **Do not pick the first idea yourself**, not even an easy one: the router calls the trend-scout first and refuses a script that does not rest on current trends. Research comes before any idea, also when the owner wants "only a plan". Open `dashboard.html` for the owner, or tell them where it is: they can watch the work there. Let the agents make the first video now. Show it with one line. Do not wait for an opinion unless the owner chose to see each batch. If they say what feels wrong, fix that and write it into `channel.md`.

## 4. Accounts
Check whether the channel's name is still free as a handle and keep 3 spare ones. Prepare a profile picture, a cover and a short bio that says who it is for and what comes when. The person does these, one step at a time:
- create the accounts and sign in, in Chrome or the app's browser
- turn on 2-step verification and add a recovery email and phone on every account
- switch Instagram to a professional account and link it to the Facebook Page
- verify the YouTube channel by phone at youtube.com/verify

If the channel will regularly show realistic AI-made people, also turn on the AI-generated profile label.

Then three things that make it run by itself, each once, each optional, in this order. Say what the owner gets from each:
1. **Posting**: connect Buffer from Claude's connector list (free) for Instagram and Facebook. For YouTube choose Metricool (paid) or the owner's own browser. Meta and YouTube restrict automated access outside their own tools, so the browser carries some risk to the account; use it only after they agree, and note it in `channel.md`.
2. **Better voice, and painted pictures**: a free voice for Hindi, English and Punjabi is built in and needs nothing, so every video speaks from the first day. One Gemini key, saved by the owner in `private/gemini-key.txt`, adds a more natural voice, above all for Punjabi, and painted pictures. The Claude app also has to allow the site: Settings, Capabilities, "Use the internet while making files" on, Allowed websites, Manage, Add a website `generativelanguage.googleapis.com`, then a new chat (not offered on Claude's Free plan; Claude Code on a computer needs no such step). Gemini's voice has a free tier. Pictures cost about 0.25 USD a reel, so ask for a monthly limit and write it in `channel.md`.
3. **Research**: connect vidIQ (free plan) to see what is trending on the topic.

Never ask for a password or code. Then offer to fill in the profiles for them, and do it after a yes.

## 5. Let it run
Create the daily task from `autopilot` and continue with `autopilot`. It decides by itself which agent works next. "Do everything by yourself" covers it; otherwise ask for one yes.

End with what exists now, what goes out when, and what, if anything, is still missing from the list above.
