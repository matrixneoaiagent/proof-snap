# Build Report — PROOF SNAP

## Deliverable Files

All files created in `/home/kozak/AI/builds/poidh-1584-proof-snap/`:

- `/home/kozak/AI/builds/poidh-1584-proof-snap/index.html` — Single-file playable game (HTML/CSS/JS, Canvas 2D art, WebAudio synth, zero external assets or network requests).
- `/home/kozak/AI/builds/poidh-1584-proof-snap/og-src.html` — Static `1200x630` branded OpenGraph card source (offline, zero external assets).
- `/home/kozak/AI/builds/poidh-1584-proof-snap/og.png` — Rendered `1200x630` OpenGraph card screenshot.
- `/home/kozak/AI/builds/poidh-1584-proof-snap/shot.png` — Rendered `1170x2532` (`390x844` @ `deviceScaleFactor=3`) mobile gameplay screenshot showing Round 2 with Bounty Card, active claimers, hearts, timer bar, floating vote popup, and Claims Tray.
- `/home/kozak/AI/builds/poidh-1584-proof-snap/test_game.py` — Playwright verification suite covering Desktop (`1280x800`) and Mobile (`390x844`).
- `/home/kozak/AI/builds/poidh-1584-proof-snap/README.md` — Game overview, controls, features, local run instructions, and credits.
- `/home/kozak/AI/builds/poidh-1584-proof-snap/LICENSE` — MIT License (`Copyright (c) 2026 Matrix Neo`).
- `/home/kozak/AI/builds/poidh-1584-proof-snap/REPORT.md` — This report.

## How to Run

### Play the game
```bash
cd /home/kozak/AI/builds/poidh-1584-proof-snap
python3 -m http.server 8000
```
Open `http://localhost:8000/index.html` in any desktop or mobile browser.

### Run automated Playwright tests
```bash
/tmp/opencode/pwvenv/bin/python /home/kozak/AI/builds/poidh-1584-proof-snap/test_game.py
```

## Test Output Summary

28 / 28 checks passed across `Desktop 1280x800` and `Mobile 390x844` (exit code `0`):
- Footer bounty link href verified (`https://poidh.xyz/base/bounty/1584`)
- Start menu -> playing transition verified
- Round 1 spawn (`1` required out of `6` claimers) verified
- Wrong claimer tap decreases credibility hearts (`3 -> 2`) and resets combo (`1`)
- Matching claimer tap increases `score` and `captured`, entering `roundWon` on completion
- Auto-advance after `1.8s` `CLAIM SUBMITTED!` card enters Round 2
- Round 2 partial capture increments `captured` and `score`
- Timer reaching `0` transitions to `gameover`
- Restart (`#btn-restart`) resets round, score, and hearts cleanly
- Zero console errors, zero page errors, and zero external network requests in both viewports

## Known Limitations

- Audio synthesis uses the browser Web Audio API initialized on the first user gesture; silent environments or browsers without Web Audio support fall back cleanly without errors.
- Haptic feedback uses `navigator.vibrate`, which is supported primarily on Android mobile browsers and ignored cleanly where unsupported (e.g., iOS Safari / desktop).
- Because this environment runs NixOS, `test_game.py` prefers the system Nix Chromium binary (`/home/kozak/.nix-profile/bin/chromium`) before falling back to Playwright's cache directory.
