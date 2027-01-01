# Tools: pick with what the owner already has

Look first at what is connected and installed. Choose the simplest free route that works and do not present a menu. Names, prices and limits change, so check before use, and get a yes before spending money or credits.

| Job | First choice | Free fallback |
|---|---|---|
| Trend research | The vidIQ connector (free plan with credits): outliers, trending videos, keywords, transcripts, comments | A browser on public YouTube pages (Claude's own one in the desktop app is enough). Web search alone rarely shows dates and views |
| Ideas, scripts, captions | Claude | |
| Pictures | `scripts/media.py picture` with the owner's Gemini key, about 0.034 USD each, 6 to 9 a reel; or a connected picture tool | A picture tool in the owner's browser, then scenes drawn in code |
| Moving shots | The video tool in the owner's plan (Google Flow or Veo, Runway, Kling) | Slow zoom on pictures; make_reel.py does this |
| Voice | `scripts/media.py voice` with the same key: free tier, natural Hindi, Punjabi, English and more | The same command without a key: the built-in voice, free, Hindi, English and Punjabi; less natural, Punjabi with a Hindi accent |
| Music | Gemini music, the platform's own library | ACE-Step (open source) |
| Joining, captions, sound | `scripts/make_reel.py` | any editor |
| Checking | `scripts/check_video.py` and looking at the contact sheet | |
| Posting and numbers | Instagram and Facebook: the Buffer connector from Claude's own directory (free: 3 channels, 10 waiting posts each, takes a video file up to 100 MB). YouTube by itself: Metricool, paid plan, needs a public link to the video | The owner's own browser with Meta Business Suite and YouTube Studio (read the automation part of platform-facts.md first), or the owner's phone |

If no browser, picture tool or voice tool can be reached, still make everything that needs none: ideas, scripts, a drawn video with the built-in voice, and captions ready to paste.

## Getting good results
- **Characters:** make one sheet per character first (front, side, back, close-up). Put one fixed line of looks and one fixed style line in every prompt. Use the sheet as reference in every shot.
- **Pictures:** about 8 in one chat, then start a new chat. Count hands, people and objects. Look for invented text and logos.
- **Clips:** animate a finished picture. Ask for one movement. Test one before making ten. If sound fails, ask for "nobody speaks" and record the line separately.
- **Voice:** write lines with a long pause between them, record once, cut at the pauses. Check each piece is the right line, because voices also pause inside a line.
- **Downloads:** count the files afterwards; zips can leave some out.
- **Missing tool:** leave the video at its last true status and write what is missing in `note`. Nothing half-made counts as made.
- **The Gemini key** is one key for voice and pictures. The owner makes it at aistudio.google.com/apikey and saves it in `private/gemini-key.txt` in the channel folder. Never open, print, copy or ask for it in chat. `media.py` reads it alone. Free use sends the text to Google for improving its products, and Google does not say clearly whether free voices may be used in videos that earn money; turning on billing for the key is the safe choice then. Paid pictures need billing anyway.
- **Connectors:** check whether one can set the AI label. If it cannot, add the label on the post after it goes live. Say the price before the owner signs up.
- **Refusals:** use plainer words once. If the tool still refuses, change the scene. Do not try to trick it.

## Running the scripts
They sit in the plugin's `scripts` folder, beside this `references` folder. Use the real path you read this file from. Run each without arguments for help. They need Python 3. `toolbox.py` gets the rest (ffmpeg with captions, the voice, skia for drawing) into a private folder; never ask the owner to install anything, and never `pip install` into the computer's own Python. Use a font that has the letters of the language, and look at one frame to confirm.
