<div align="center">

# Social Media Studio

**Tell Claude your topic, language and tone. A team of agents does the rest.**

It studies what is trending on your topic, writes, makes the video, checks it, posts it on Instagram, Facebook and YouTube, reads the numbers, and makes the next one better.

<table><tr>
<td align="center"><a href="https://cdn.jsdelivr.net/gh/Ritish-Jain/social-media-studio@946c231/docs/demo-moon.mp4"><img src="docs/demo-moon.gif" alt="A cartoon Moon with a crown boasts that he is the biggest of 2027, then laughs at a small dot that says: I am not a star. Hindi captions" width="165"></a><br><sub>Space facts, Hindi<br><a href="https://cdn.jsdelivr.net/gh/Ritish-Jain/social-media-studio@946c231/docs/demo-moon.mp4"><b>▶ hear it speak</b></a></sub></td>
<td align="center"><a href="https://cdn.jsdelivr.net/gh/Ritish-Jain/social-media-studio@946c231/docs/demo.mp4"><img src="docs/demo.gif" alt="A cartoon money plant shouting that it is drowning because it gets too much water, with Hinglish captions" width="165"></a><br><sub>Home gardening, Hinglish<br><a href="https://cdn.jsdelivr.net/gh/Ritish-Jain/social-media-studio@946c231/docs/demo.mp4"><b>▶ hear it speak</b></a></sub></td>
<td align="center"><a href="https://cdn.jsdelivr.net/gh/Ritish-Jain/social-media-studio@946c231/docs/demo-sparrow.mp4"><img src="docs/demo-sparrow.gif" alt="A cartoon sparrow guards a pile of grain from a hungry blue bird, with a Hindi rhyme as captions" width="165"></a><br><sub>Kids rhyme, Hindi<br><a href="https://cdn.jsdelivr.net/gh/Ritish-Jain/social-media-studio@946c231/docs/demo-sparrow.mp4"><b>▶ hear it speak</b></a></sub></td>
</tr></table>

*Each one started from a short description. Claude drew everything in code with this plugin: no picture tool, no editing by hand. **The moving previews here have no sound. Click "hear it speak": every line on the screen is spoken**, with the free built-in voice.*

![Claude plugin](https://img.shields.io/badge/Claude-plugin-d97757) ![Licence MIT](https://img.shields.io/badge/licence-MIT-22c55e) ![Languages](https://img.shields.io/badge/captions-Hindi_·_Punjabi_·_English-0ea5e9) ![Tests](https://github.com/Ritish-Jain/social-media-studio/actions/workflows/test.yml/badge.svg)

</div>

## Install

In Claude Code:

```
/plugin marketplace add Ritish-Jain/social-media-studio
/plugin install social-media-studio@social-media-studio
```

In the Claude app: [download the plugin file](https://github.com/Ritish-Jain/social-media-studio/raw/main/social-media-studio.plugin), drop it into a chat and press the install button.

Then say **"start my channel"** in any language.

## What happens

You answer one card: topic, language, tone, and whether posts go out by themselves. Then the agents take turns. A small router reads where every video stands and calls the next one.

```mermaid
flowchart LR
  A[You: topic, language, tone] --> B[Trend scout<br>what is trending now, and why]
  B --> C[Script writer<br>3 openings, scored]
  C --> D[Video producer<br>pictures, voice, captions]
  D --> E{Quality checker<br>fresh eyes}
  E -- fix --> D
  E -- pass --> F[Publisher<br>posts and reads it back]
  F --> G[Growth analyst<br>finds the weak step]
  G --> B
```

- **Every video speaks.** The words on screen are also spoken, and music and effects sink while somebody talks. A video without a voice is refused.
- **It learns from real hits.** The scout takes videos that got at least 5 times their channel's usual views, compares them with that channel's ordinary videos, and hands over the reason, not a copy.
- **It checks itself.** The agent that made a video never approves it.
- **It survives interruptions.** Every video's state is on disk. Stop Claude halfway and it carries on, without posting twice.
- **It is honest about numbers.** Small samples are called hints, and a number that was not read is shown as not read.
- **It saves your usage.** Agents write to each other in short notes and open few pages.

### One real run

On 1 January 2027 the agents ran a test channel about space, in Hindi:

1. The **scout** looked at live YouTube and found a Short with 313,000 views on a channel whose usual was about 13,000. Three channels shared the same reason: a sight you can see yourself, on a named night.
2. The **writer** turned that reason into a new story about the supermoon of 22 January, checked the facts with NASA and worked out where Jupiter will stand over India.
3. The **producer** drew a 30 second reel.
4. The **checker** sent it back with three faults. One was a light beam that stopped before it reached Earth. The repaired version passed.
5. The **publisher** found no connected account, so it posted nothing, kept the reel ready and wrote the reason on the dashboard.

The result is the first video at the top of this page.

## Watch the work

Every channel folder has a `dashboard.html`. Open it and see who is working, where every video stands, what goes out this week, what the results are, and whether anything needs you. It refreshes itself, works offline, and sends nothing anywhere.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/dashboard-dark.png"><img src="docs/dashboard.png" alt="Dashboard: six agents in a row with the quality checker lit, videos on the way with their step, a seven day calendar, results per platform and a log" width="760"></picture>

*Sample data.*

## What you can ask for

| Say something like | You get |
|---|---|
| Start a page about home gardening | the whole setup and the first video |
| Run my channel | the full loop, every day |
| What is trending on my topic? | trending videos taken apart, and ideas |
| Make a reel about this | a finished vertical video |
| Make a thriller in 8 parts | a series with fixed characters and cliffhangers |
| Make animal stories for children | kids videos that follow YouTube's kids rules |
| Why are my views low? | the weakest step and one test to fix it |

## What it needs

| For | Use | Cost |
|---|---|---|
| Posting on Instagram and Facebook | Buffer connector | free plan: 3 channels, 10 waiting posts each |
| Posting on YouTube by itself | Metricool connector, or your own browser | paid plan, or free |
| Voice in Hindi, English and Punjabi | built in, runs on your computer; Punjabi has a Hindi accent | free, no key |
| More natural voice | one Gemini API key | free tier |
| Painted pictures | the same key | about 0.034 USD a picture; stops at the monthly limit you set |
| Trend research | vidIQ connector, or web search | free plan with credits, or free |

The first use of the built-in voice downloads about 250 MB. In the Claude app, the Gemini key also needs one setting: **Settings > Capabilities > Use the internet while making files > Allowed websites > Manage**, then add `generativelanguage.googleapis.com` and start a new chat. Claude's Free plan does not offer it. Claude Code on your own computer does not need it.

Nothing in this table is required to make videos. Without it Claude draws the scenes itself, as in the videos above. Videos are built with Python 3 and ffmpeg. Agents need Claude Code or the Claude app where it offers agents; in a plain chat Claude does the steps one after another.

Prices and plans were read on 1 January 2027.

## What is tested, and what is not

| Part | State on 1 January 2027 |
|---|---|
| Research on YouTube, scripts, videos, checking, repairs | ran end to end, with a separate agent for each job, started by hand from this plugin's own agent files |
| Setup, carousels and stories, a series plan in Punjabi, a kids rhyme | ran once each |
| Reading results | ran on made-up numbers |
| Captions and the built-in voice in Hindi, Punjabi and English | automatic tests on every change. A speech recogniser could follow the Hindi voice; **no native speaker has judged the accents yet** |
| Gemini voice and painted pictures | **not yet run with a real key** |
| Posting through Buffer or Metricool | **not yet run with a real account** |
| The daily run and the weekly `grow` | ran once from the task text alone, in a test. Not yet started by a real schedule |
| Research on Instagram | needs the vidIQ connector; not yet run |

**It uses a lot of Claude.** The run above took about 0.9 million tokens for one finished reel and two more scripts. Since then the research step uses about a third less. On a small plan, start with two or three videos a week.

Tried one of the open parts? Please [tell us how it went](https://github.com/Ritish-Jain/social-media-studio/issues).

## What you do yourself, once

Create your accounts, sign in, accept each site's terms, and paste your key into a file. Claude never asks for a password.

## Good to know

- **Your data.** Scripts run on your computer, or in Claude's own workspace when you use the app there. The built-in voice sends nothing anywhere. With a Gemini key, the text of your scripts and your picture prompts go to Google. Connectors see what you connect them to. The plugin itself collects nothing.
- **Your accounts.** Meta and YouTube restrict automated access outside their own tools. Connectors are the safer way; browser posting is used only if you agree.
- **AI labels.** It labels realistic AI content, copies nobody, and uses no bots or fake followers.
- **No promises.** YouTube and Facebook can refuse money for mass-produced videos. Your own ideas and stories matter, and nobody can promise views.

## Inside

10 skills, 6 agents, 8 scripts, the full source of the gardening reel, and notes on what held viewers and what did not, from three small real channels and about 100 studied reels. Start with [what works](plugins/social-media-studio/references/what-works.md).

```
sh build.sh        # rebuild the install file after a change
python3 tests/test_next_step.py && python3 tests/test_media.py && python3 tests/test_reel.py
```

Found a platform rule that changed? Edit [platform-facts.md](plugins/social-media-studio/references/platform-facts.md) and open a pull request.

## Thanks

Ideas, not code, came from [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) (scoring openings), [PurffleShorts](https://github.com/Chamanrajragu/purffle-shorts) (a second pass on every script), [content-ideas](https://github.com/bradautomates/content-ideas) (comments as ideas) and [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills) (the owner's own voice). The short reports between agents follow [caveman](https://github.com/JuliusBrussee/caveman). The built-in voice is [Kokoro](https://github.com/hexgrad/kokoro) through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx). Fonts: Noto, SIL Open Font License.

MIT licence. Made by Ritish.
