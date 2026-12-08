#!/usr/bin/env python3
"""Playwright test suite for PROOF SNAP — the poidh bounty camera."""

import functools
import http.server
import os
import shutil
import socketserver
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def run_viewport_suite(browser, base_url, name, viewport, is_mobile=False):
    results = []

    def check(label, cond, detail=""):
        status = "PASS" if cond else "FAIL"
        msg = f"[{name}] {status}: {label}"
        if detail and not cond:
            msg += f" ({detail})"
        print(msg)
        results.append(cond)

    context = browser.new_context(
        viewport=viewport,
        device_scale_factor=2 if is_mobile else 1,
        has_touch=is_mobile,
        is_mobile=is_mobile,
    )
    page = context.new_page()

    console_errors = []
    page_errors = []
    external_requests = []

    page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on(
        "request",
        lambda req: external_requests.append(req.url)
        if not req.url.startswith(base_url) and not req.url.startswith("data:")
        else None,
    )

    page.goto(f"{base_url}/index.html", wait_until="load")
    page.wait_for_timeout(150)

    # 1. Footer bounty link check (visible on start menu)
    bounty_href = page.locator("#footer-bounty-link").get_attribute("href")
    check(
        "Footer bounty link has correct href",
        bounty_href == "https://poidh.xyz/base/bounty/1584",
        f"got {bounty_href}",
    )

    # 2. Start button works, mode becomes playing
    initial_state = page.evaluate("window.__ps.state()")
    check("Initial mode is menu", initial_state["mode"] == "menu", f"got {initial_state['mode']}")

    page.click("#btn-start")
    page.wait_for_timeout(100)
    play_state = page.evaluate("window.__ps.state()")
    check("Start button enters playing mode", play_state["mode"] == "playing", f"got {play_state['mode']}")
    check("Round 1 starts with 1 required and 6 claimers", play_state["round"] == 1 and play_state["required"] == 1 and len(play_state["claimers"]) == 6, str(play_state))

    # 3. Tapping a wrong claimer reduces hearts
    wrong_idx = next(i for i, c in enumerate(play_state["claimers"]) if not c["matched"])
    page.evaluate(f"window.__ps.tap({wrong_idx})")
    page.wait_for_timeout(80)
    after_wrong = page.evaluate("window.__ps.state()")
    check(
        "Tapping wrong claimer reduces hearts from 3 to 2",
        after_wrong["hearts"] == 2 and after_wrong["combo"] == 1,
        f"hearts={after_wrong['hearts']}, combo={after_wrong['combo']}",
    )

    # 4. Tapping a matching claimer increases score and captured (and completes round 1)
    # Test real pointer click on canvas at the matching claimer's coordinates in Round 1
    match_claimer = next(c for c in after_wrong["claimers"] if c["matched"])
    box = page.locator("#game-canvas").bounding_box()
    page.mouse.click(box["x"] + match_claimer["x"], box["y"] + match_claimer["y"])
    page.wait_for_timeout(100)
    after_match = page.evaluate("window.__ps.state()")
    check(
        "Tapping matching claimer increases score and captured",
        after_match["score"] >= 100 and after_match["captured"] == 1,
        f"score={after_match['score']}, captured={after_match['captured']}",
    )
    check(
        "Completing required captures enters roundWon",
        after_match["mode"] == "roundWon",
        f"mode={after_match['mode']}",
    )

    # 5. Completing a round advances to next round (wait ~1.95s for auto-advance)
    page.wait_for_timeout(1950)
    round2_state = page.evaluate("window.__ps.state()")
    check(
        "Auto-advances to Round 2 after CLAIM SUBMITTED",
        round2_state["mode"] == "playing" and round2_state["round"] == 2,
        f"mode={round2_state['mode']}, round={round2_state['round']}",
    )

    # Verify tapping first matching claimer in Round 2 (which requires 2) increments captured to 1 without ending round yet
    r2_match_idx = next(i for i, c in enumerate(round2_state["claimers"]) if c["matched"])
    score_before_r2 = round2_state["score"]
    page.evaluate(f"window.__ps.tap({r2_match_idx})")
    page.wait_for_timeout(80)
    mid_r2 = page.evaluate("window.__ps.state()")
    check(
        "Round 2 partial capture increments captured and score",
        mid_r2["mode"] == "playing" and mid_r2["captured"] == 1 and mid_r2["score"] > score_before_r2,
        f"mode={mid_r2['mode']}, captured={mid_r2['captured']}, score={mid_r2['score']}",
    )

    # 6. Timer reaching 0 ends the run
    page.evaluate("window.__ps.setTime(0.05)")
    page.wait_for_timeout(200)
    over_state = page.evaluate("window.__ps.state()")
    check(
        "Timer reaching 0 ends the run",
        over_state["mode"] == "gameover" and over_state["timeLeft"] == 0,
        f"mode={over_state['mode']}, timeLeft={over_state['timeLeft']}",
    )

    # 7. Restart works via HUNT AGAIN button
    page.click("#btn-restart")
    page.wait_for_timeout(100)
    restart_state = page.evaluate("window.__ps.state()")
    check(
        "Restart works and resets state",
        restart_state["mode"] == "playing"
        and restart_state["round"] == 1
        and restart_state["score"] == 0
        and restart_state["hearts"] == 3,
        str(restart_state),
    )

    # 8. Zero console errors, page errors, and external network requests
    check("Zero console errors", len(console_errors) == 0, str(console_errors))
    check("Zero page errors", len(page_errors) == 0, str(page_errors))
    check("Zero external network requests", len(external_requests) == 0, str(external_requests))

    context.close()
    return all(results)


def find_chromium_executable():
    nix_chrom = Path.home() / ".nix-profile" / "bin" / "chromium"
    if nix_chrom.exists():
        return str(nix_chrom)
    which_chrom = shutil.which("chromium")
    if which_chrom:
        return which_chrom
    cache_dir = Path.home() / ".cache" / "ms-playwright"
    for pattern in ["chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell", "chromium-*/chrome-linux64/chrome"]:
        found = sorted(cache_dir.glob(pattern))
        if found:
            return str(found[-1])
    return None


def main():
    httpd, port = start_server()
    base_url = f"http://127.0.0.1:{port}"
    all_ok = True
    try:
        with sync_playwright() as p:
            exe = find_chromium_executable()
            browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
            ok_desktop = run_viewport_suite(
                browser, base_url, "Desktop 1280x800", {"width": 1280, "height": 800}, is_mobile=False
            )
            ok_mobile = run_viewport_suite(
                browser, base_url, "Mobile 390x844", {"width": 390, "height": 844}, is_mobile=True
            )
            all_ok = ok_desktop and ok_mobile
            browser.close()
    finally:
        httpd.shutdown()

    if all_ok:
        print("\nALL CHECKS PASSED")
        sys.exit(0)
    else:
        print("\nSOME CHECKS FAILED")
        sys.exit(1)


if __name__ == "__main__":
    main()
