# Posting checklist

Before
- [ ] The owner has said yes to this batch, or channel.md gives a standing yes that covers it
- [ ] check_video.py passes, the contact sheet was looked at, the caption was read. For pictures: every one was opened at full size, spelling and edges are right
- [ ] It is not a near-copy of one of the last 10 videos
- [ ] Music is made for us, licensed or from the platform's library. A Short over 60 seconds has no copyright claim
- [ ] Every picture has one sentence of alt text, kept at the end of the caption .txt under "ALT TEXT" and not pasted into the caption
- [ ] Title begins with words people type; caption has no website link on Instagram or Facebook
- [ ] The right account name is on screen
- [ ] "Made for kids" and the AI answer are decided

Scheduling (use an official connector or the platform's own scheduler, so the computer can be off)
- [ ] Set the row to `posting` in tracker.csv before each upload. A row that already says `posting` may be uploaded: look in Scheduled and Published first
- [ ] On YouTube upload as private, wait for the checks, then set the date. Always choose the visibility yourself
- [ ] Instagram and Facebook together in Meta Business Suite first, then YouTube for the same date and time. If Meta blocks an upload for the day, note it and let YouTube go out alone.
- [ ] At most 5 videos in one go. Wait for 100% before setting the date.
- [ ] No boost, no paid promotion, no extra songs added by a stray click

After
- [ ] Open the Scheduled list and read back date, time and caption on each platform
- [ ] Update tracker.csv, then run check_schedule.py
- [ ] When it goes live: add the AI label on Instagram and on Facebook if the picture or voice looks or sounds real, reopen the post to confirm, and set ai_label to yes
- [ ] Switch the browser back to the account that was open before
