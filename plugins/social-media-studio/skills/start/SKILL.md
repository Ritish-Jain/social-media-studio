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
Ask these on one card, with suggestions to tap, and skip what is already answered:
1. **Topic**, and who it is for. Suggest three narrow ones if they are unsure: "money tips for first-year students" beats "finance".
2. **Language**: Hindi, Hinglish, Punjabi, English or another.
3. **Tone**: funny, calm teacher, emotional, suspense, bold, or "you choose".
4. **Posting**: "Post everything by yourself" (suggested) or "Show me each batch first". Explain in one line that the first means videos go public without being shown, and that they can change it any time by saying so.

Choose everything else and say it in a few plain lines: name, style, length, one video a day, all three platforms, picture budget 0. Everything can be changed later. Write the answers in `channel.md`; the first posting answer means `Schedule or publish: yes`.

If the topic is for children use `kids-channel` as well. For one story in parts use `story-series`.

## 2. Prepare the folder
Use the folder the person connected, or ask for one. Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/init_channel.py "<folder>/<channel name>"` and fill in `channel.md`, with 3 themes, similar accounts, and up to three sentences the owner really wrote or said, so the page sounds like them. Look at which tools are available (`references/tools.md`) and note the choice there.

## 3. Make the first video before the accounts
Open `dashboard.html` from the channel folder for the owner, or tell them where it is: they can watch the work there. Run the router and let the agents make the first video now. Show it with one line. Do not wait for an opinion unless the owner chose to see each batch. If they say what feels wrong, fix that and write it into `channel.md`.

## 4. Accounts
Prepare 10 names and check what can be checked, a profile picture, a cover and a short bio that says who it is for and what comes when. The person does these, one step at a time:
- create the accounts and sign in, in Chrome or the app's browser
- turn on 2-step verification and add a recovery email and phone on every account
- switch Instagram to a professional account and link it to the Facebook Page
- verify the YouTube channel by phone at youtube.com/verify

If the channel will regularly show realistic AI-made people, also turn on the AI-generated profile label.

Then three things that make it run by itself, each once, each optional, in this order. Say what the owner gets from each:
1. **Posting**: connect Buffer from Claude's connector list (free) for Instagram and Facebook. For YouTube choose Metricool (paid) or the owner's own browser. Meta and YouTube restrict automated access outside their own tools, so the browser carries some risk to the account; use it only after they agree, and note it in `channel.md`.
2. **Voice and pictures**: one Gemini key, saved by the owner in `private/gemini-key.txt`. Voice has a free tier. Pictures cost about 0.25 USD a reel, so ask for a monthly limit and write it in `channel.md`.
3. **Research**: connect vidIQ (free plan) to see what is trending on the topic.

Never ask for a password or code. Then offer to fill in the profiles for them, and do it after a yes.

## 5. Let it run
Create the scheduled tasks from `autopilot`, after one yes for all of them, and continue with `autopilot`. It decides by itself which agent works next.

End with what exists now, what goes out when, and what, if anything, is still missing from the list above.
