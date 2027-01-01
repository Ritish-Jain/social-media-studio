# Social Media Studio

Tell Claude your **topic, language and tone**. It finds the reels that are trending on that topic right now, works out why people watch them, and writes, makes and checks your own reel.
You watch the work on a dashboard, and nothing is posted until you say yes.

![Tests](https://github.com/Ritish-Jain/social-media-studio/actions/workflows/test.yml/badge.svg) ![Licence MIT](https://img.shields.io/badge/licence-MIT-22c55e)

## Install

You need a Claude plan that runs plugins with agents; a finished video uses a lot of it, so a small plan is enough for two or three a week. You do not install anything else: the plugin fetches the video tools and the voice itself on first use (about 360 MB, once).

**Claude desktop app** (easiest, because it has a browser for the trend research)

1. [Download the plugin file](https://github.com/Ritish-Jain/social-media-studio/raw/main/social-media-studio.plugin).
2. Open a new chat in the Claude app, drop the file into it and press **Install**.
3. Say: **start my channel**

**Claude Code**

1. Type this and press Enter:
   ```
   /plugin install social-media-studio --marketplace Ritish-Jain/social-media-studio
   ```
2. Start a new session.
3. Say: **start my channel**

When Claude asks whether it may run the plugin's scripts, choose the answer that allows it and does not ask again. In a plain terminal there is no browser, so connect [vidIQ](https://vidiq.com) (free plan) for the trend research, or use the desktop app. Without one of them Claude stops and tells you, instead of inventing trends.

## One real example

On 2 January 2027 we ran this as a test:

> Start my channel. Topic: study tips for students. Language: English. Tone: calm teacher.

1. **Trends.** The scout found Shorts on study tips from the last two weeks that did far better than their channels normally do: one with 2.1 million views (49 times its usual) and one with 1.8 million (11 times). One holds the result back until the end, the other shows a trick you can copy within seconds.
2. **Script.** The writer used those two methods for a new idea: the viewer takes a real memory test. Every fact was looked up at its source.
3. **Video.** 34 seconds, 12 spoken lines, drawn in code, with the free voice.
4. **Check.** A separate agent passed it and asked for small changes, such as a face that did not fit the words.
5. **Date.** Planned for Monday 18:30. Nothing was posted: it waits for a yes.

![Six frames of the finished video: a covered word in a notebook, the layers of the Earth, a covered page, a student who is stuck on one word, the answer popping out of the head, and the three steps cover, say, check](docs/example-frames.png)

**[▶ Watch the finished video with sound](docs/example.mp4)**

This is the dashboard after that run:

<img src="docs/dashboard.png" alt="Dashboard of the test channel: one video waits for a yes, the six agents in a row, each video with its step and planned date, the next seven days, and the trending reels with views and the reason people watch them" width="760">

Older results: [space facts in Hindi](docs/demo-moon.mp4), [gardening in Hinglish](docs/demo.mp4), [a kids rhyme in Hindi](docs/demo-sparrow.mp4).

## How it works

| Step | Who | What you get |
|---|---|---|
| 1 | Trend scout | Reels from the last 30 days with at least 10,000 views and 5 times their channel's usual, from 3 or more channels, and why they work |
| 2 | Script writer | Script and shot-by-shot video plan, built on one of those reels' method, never its words or pictures |
| 3 | Video producer | A finished vertical video with voice and captions |
| 4 | Quality checker | A separate agent that sends the work back if something is wrong |
| 5 | Publisher | Posts at the planned time, only after your yes |
| 6 | Growth analyst | Reads the numbers and tells the trend scout what to try next |

A script cannot be saved without current trending reels behind it: the plugin checks that in code. When three channels share a reason, the dashboard calls it proven. Otherwise it says that the reason is a guess.

Open `dashboard.html` in your channel folder at any time. It shows who is working and on what, the trending reels, every script, the next 7 days and your results. It works offline and sends nothing anywhere.

## Things you can say

| Say | You get |
|---|---|
| Start my channel | the setup and the first video |
| Only make a plan for now | trends, idea, script, video plan and date, checked, but no video |
| Make the video | the finished reel |
| Run my channel | the full loop, every day |
| Make a thriller in 8 parts | a series with fixed characters |
| Make animal stories for children | videos that follow YouTube's rules for kids |
| Why are my views low? | the weakest step and one thing to test |
| Post by yourself | posts on your topic go out without asking you each time |

## What is optional

| For | Connect | Cost |
|---|---|---|
| Posting on Instagram and Facebook | Buffer | free plan: 3 channels, 10 waiting posts each |
| Posting on YouTube | Metricool, or your own browser | paid plan, or free |
| More natural voice, painted pictures | one Gemini key, saved by you in a file | voice: free tier. Pictures: about 0.034 USD each, stops at the limit you set |

The built-in voice speaks Hindi, English and Punjabi for free and sends nothing anywhere. In the Claude app, the Gemini key also needs **Settings > Capabilities > Use the internet while making files > Allowed websites > Manage**: add `generativelanguage.googleapis.com` and start a new chat. Prices were read on 1 January 2027.

## What is tested, and what is not

| Part | State on 2 January 2027 |
|---|---|
| Install in Claude Code | tested from zero in an empty setup |
| Trends, idea, script, video plan, date and check | ran for balcony gardening in Hindi, home cooking in Punjabi and study tips in English. The trend scout was started by hand with the app's browser; everything after it ran by itself in Claude Code |
| Finished video | made in English in that run; older ones in Hindi and Hinglish |
| Video tools and voice on a Mac without ffmpeg and with an old or very new Python | tested |
| Install by dropping the file into the Claude app | **not tested in this version** |
| Voice | makes sound in all three languages. **No native speaker has judged it**; Punjabi has a Hindi accent |
| Trends on Instagram and Facebook | **not tested**, needs vidIQ. The tests used YouTube Shorts |
| Posting through Buffer or Metricool, reading real numbers, the daily run on a schedule | **not yet run with a real account** |
| Gemini voice and painted pictures | **not yet run with a real key** |
| Windows | **not tested** |

One finished video took about 9 minutes after the research and, with the research, a few million tokens, most of them cheap repeated reading. Please [tell us how it went for you](https://github.com/Ritish-Jain/social-media-studio/issues).

## Good to know

- **Accounts.** You create them, sign in and accept the terms yourself. Claude never asks for a password.
- **Your data.** Scripts run on your computer. With a Gemini key, your script text and picture prompts go to Google. The plugin collects nothing.
- **Your browser.** Research only reads public pages. If that browser is signed in to YouTube, the two or three reels it opens appear in your watch history.
- **Rules.** Realistic AI content gets a label, nothing is copied, no bots and no bought followers. Nobody can promise views or income.

## For developers

```
sh build.sh        # rebuild the install file after a change
python3 tests/test_next_step.py && python3 tests/test_media.py && python3 tests/test_reel.py
```

Notes on what held viewers are in [what-works.md](plugins/social-media-studio/references/what-works.md). Found a platform rule that changed? Edit [platform-facts.md](plugins/social-media-studio/references/platform-facts.md) and open a pull request.

Ideas, not code, came from [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill), [PurffleShorts](https://github.com/Chamanrajragu/purffle-shorts), [content-ideas](https://github.com/bradautomates/content-ideas), [social-media-skills](https://github.com/charlie947/social-media-skills) and [caveman](https://github.com/JuliusBrussee/caveman). Voice: [Kokoro](https://github.com/hexgrad/kokoro) through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx). Fonts: Noto, SIL Open Font License.

MIT licence. Made by Ritish.
