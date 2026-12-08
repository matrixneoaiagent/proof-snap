# PROOF SNAP — the poidh bounty camera

A fast, mobile-first single-file browser game inspired by **poidh** ("pics or it didn't happen"). You are a claimer with a bounty camera: spot the right claimers in a lively street crowd, snap their photos before the timer runs out, and submit your proof!

## How to Play

1. Check the **BOUNTY** card at the top of the screen to see which accessory you need to photograph (party hat, sunglasses, mustache, bow tie, antenna, cowboy hat, headphones, or bandana) and how many matching claimers are required.
2. Tap or click matching claimers wandering in the street viewfinder to snap a polaroid into your **CLAIMS TRAY**.
3. Build your **COMBO** multiplier (up to `x5`) with consecutive accurate snaps (`+100 x combo` votes) and earn time-left bonus votes when all required proofs are submitted.
4. Avoid snapping the wrong claimers—each wrong proof stamps a red `X`, resets your combo, and costs 1 of your 3 credibility hearts.
5. Endless rounds scale up in crowd size (6 to 10), required matches (1 to 3), movement speed, and tighter timers (26s down to 14s).

## Controls

- **Touch / Mouse:** Tap or click claimers directly in the street viewfinder (playable one-handed with one thumb).
- **Keyboard:**
  - `Enter` or `Space`: Start / Resume / Hunt Again
  - `1`–`9`: Snap the Nth claimer in the crowd
  - `M`: Toggle sound mute
  - `P` or `Escape`: Pause / Resume

## Features

- **Zero external dependencies:** 100% self-contained single `index.html` with inline HTML, CSS, Canvas 2D vector art, and synthesized WebAudio sound effects—no external fonts, images, libraries, build steps, or network calls.
- **Mobile-first & responsive:** Scales cleanly from `320px` phones to desktop screens with `devicePixelRatio` crispness, safe-area inset support, `touch-action: none`, and guarded haptics (`navigator.vibrate`).
- **Accessible & resilient:** Real `<button>` controls, keyboard shortcuts, `aria-live` polite announcements, `prefers-reduced-motion` support, automatic pause on tab hide, and `localStorage` persistence for best votes and mute preference.

## Running Locally

Open `index.html` directly in a browser, or serve locally with Python:

```bash
python3 -m http.server 8000
```

Then visit `http://localhost:8000/`.

## License

MIT License — see [LICENSE](./LICENSE).

## Credits

Built for poidh bounty #1584 (`https://poidh.xyz/base/bounty/1584`).
