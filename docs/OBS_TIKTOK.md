# OBS + TikTok LIVE routes (legit only)

## OBS
1. Canvas 1080×1920 (vertical), 30 fps is a good start.
2. Sources → Browser → URL `http://127.0.0.1:8765/overlay`, 1080×1920.
   Transparent background is built in. Green screen: `/overlay?bg=green`.
3. Audio: the control page speaks by default. To capture speech inside OBS,
   open `/overlay?audio=1` as the Browser Source and enable its audio in the
   OBS mixer ("Control audio via OBS" if available), or capture desktop audio.
4. Start Virtual Camera in OBS to feed other apps.

## TikTok
Eligibility (age of majority, follower threshold, region, account standing) is
decided by TikTok and changes — verify on your own account. Routes:
- **TikTok LIVE Studio**: sign in, add camera = OBS Virtual Camera, or window
  capture of the stage. No stream key needed.
- **OBS direct**: only if TikTok's producer page gives your account a server
  URL + stream key. OBS → Settings → Stream → Custom → paste both. Never share
  the key; reset it if leaked.
- No key and no LIVE Studio access = no legitimate desktop route. This project
  does not scrape chat, automate login, or bypass eligibility.

## Quality starting points
720×1280 or 1080×1920, 30 fps, hardware encoder if available, ~4000 kbps
video for 1080p vertical (lower it first if viewers buffer), wired connection
preferred, test with a private/unlisted rehearsal where the platform allows.
