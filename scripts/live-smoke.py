#!/usr/bin/env python3
"""Smoke-test the portfolio at desktop and mobile widths."""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from urllib.parse import quote

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

SITE_URL = os.environ.get("PORTFOLIO_SITE_URL", "https://kaushikkuberanathan.github.io/").rstrip("/") + "/"
DEPLOY_WAIT_SECONDS = int(os.environ.get("PORTFOLIO_DEPLOY_WAIT_SECONDS", "300"))
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESUME_PDF_NAME = "Kaushik Kuberanathan - Resume.pdf"
RESUME_PDF_URL = f"{SITE_URL}{quote(RESUME_PDF_NAME)}"


@dataclass
class ViewportResult:
    width: int
    height: int
    active_tab: str
    resume_link_count: int
    resume_pdf_on_disk: bool
    resume_pdf_status: int
    document_overflow_px: int
    console_errors: list[str]


def fetch_status(url: str, timeout: int = 30) -> int:
    separator = "&" if "?" in url else "?"
    cache_busted = f"{url}{separator}smoke={int(time.time() * 1000)}"
    request = urllib.request.Request(
        cache_busted,
        headers={
            "Accept": "*/*",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
            "User-Agent": "portfolio-live-smoke/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            response.read(64)
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


def fetch_text(url: str, timeout: int = 30) -> tuple[int, str]:
    separator = "&" if "?" in url else "?"
    cache_busted = f"{url}{separator}smoke={int(time.time() * 1000)}"
    request = urllib.request.Request(
        cache_busted,
        headers={
            "Accept": "text/html,application/json,text/css,*/*",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
            "User-Agent": "portfolio-live-smoke/1.0",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.status, response.read().decode("utf-8", errors="replace")


def wait_for_live_deployment() -> dict:
    deadline = time.monotonic() + DEPLOY_WAIT_SECONDS
    last_error = "deployment not checked"

    while time.monotonic() < deadline:
        try:
            site_status, site_html = fetch_text(SITE_URL)
            css_status = fetch_status(f"{SITE_URL}assets/product-activity.css")
            font_status = fetch_status(f"{SITE_URL}assets/fonts/inter-400.woff2")
            favicon_status = fetch_status(f"{SITE_URL}favicon.ico")
            gate_css_status = fetch_status(f"{SITE_URL}assets/confidential-gate.css")
            gate_js_status = fetch_status(f"{SITE_URL}assets/confidential-gate.js")
            gate_json_status = fetch_status(f"{SITE_URL}assets/confidential-projects.json")

            deployed = all(
                [
                    site_status == 200,
                    css_status == 200,
                    font_status == 200,
                    favicon_status == 200,
                    gate_css_status == 404,
                    gate_js_status == 404,
                    gate_json_status == 404,
                    "assets/confidential-gate.js" not in site_html,
                    "Request a deeper brief" not in site_html,
                    "confidential-projects.json" not in site_html,
                    'id="tab-overview"' in site_html,
                    'class="confidential-figure"' in site_html,
                    'role="img"' in site_html,
                    'name="theme-color"' in site_html,
                    'id="theme-toggle"' in site_html,
                    'aria-label="Switch to dark theme"' in site_html,
                    'localStorage.getItem("theme")' in site_html,
                    'setAttribute("data-theme", "dark")' in site_html,
                ]
            )
            if deployed:
                return {
                    "siteStatus": site_status,
                    "cssStatus": css_status,
                    "fontStatus": font_status,
                    "faviconStatus": favicon_status,
                    "retiredGateCssStatus": gate_css_status,
                    "retiredGateJsStatus": gate_js_status,
                    "retiredGateJsonStatus": gate_json_status,
                }
            last_error = "live endpoints responded but did not contain the expected portfolio markers"
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            last_error = f"{type(error).__name__}: {error}"

        time.sleep(10)

    raise RuntimeError(f"Portfolio did not expose the expected experience within {DEPLOY_WAIT_SECONDS}s: {last_error}")


def make_driver(width: int, height: int) -> webdriver.Chrome:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument(f"--window-size={width},{height}")
    options.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    driver = webdriver.Chrome(options=options)
    # --window-size sets the outer browser window, not the CSS viewport --
    # the gap between the two varies by platform/Chrome build and produces
    # false-positive overflow readings. Force the exact viewport via CDP.
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": width < 768},
    )
    return driver


def assert_theme_toggle(driver: webdriver.Chrome) -> None:
    """The toggle, the blocking head script, and the theme-color meta."""
    state = driver.execute_script(
        r"""
        const button = document.getElementById('theme-toggle');
        const meta = document.querySelector('meta[name="theme-color"]');
        const scripts = [...document.scripts].map((node) => node.textContent || '').join('\n');
        const rect = button ? button.getBoundingClientRect() : { width: 0, height: 0 };
        const root = document.documentElement;
        let stored = null;
        try { stored = localStorage.getItem('theme'); } catch (error) { stored = 'blocked'; }
        return {
          present: !!button,
          label: button ? (button.getAttribute('aria-label') || '') : '',
          pressed: button ? button.getAttribute('aria-pressed') : null,
          title: button ? (button.getAttribute('title') || '') : '',
          width: rect.width,
          height: rect.height,
          themeColor: meta ? (meta.getAttribute('content') || '') : '',
          hasHeadScript: scripts.includes('localStorage.getItem("theme")') && scripts.includes('data-theme'),
          dataTheme: root.getAttribute('data-theme'),
          stored,
          overflow: Math.max(0, root.scrollWidth - root.clientWidth),
        };
        """
    )

    failures: list[str] = []
    if not state["present"]:
        failures.append("theme toggle button is missing")
    if "theme" not in state["label"].lower():
        failures.append(f"theme toggle aria-label missing: {state['label']!r}")
    if state["width"] < 44 or state["height"] < 44:
        failures.append(f"theme toggle target is {state['width']:.0f}x{state['height']:.0f}, need at least 44x44")
    if not state["title"]:
        failures.append("theme toggle is missing its title")
    if not state["hasHeadScript"]:
        failures.append("head theme script is missing")
    if not state["themeColor"]:
        failures.append("theme-color meta is missing")
    if state["overflow"] > 1:
        failures.append(f"theme check saw overflow of {state['overflow']}px before toggling")

    if failures:
        raise AssertionError("; ".join(failures))

    driver.execute_script("document.getElementById('theme-toggle').click()")
    dark = driver.execute_script(
        r"""
        const button = document.getElementById('theme-toggle');
        const meta = document.querySelector('meta[name="theme-color"]');
        const root = document.documentElement;
        let stored = null;
        try { stored = localStorage.getItem('theme'); } catch (error) { stored = 'blocked'; }
        let focusVisible = false;
        try {
          button.focus({ focusVisible: true });
          const style = getComputedStyle(button);
          focusVisible = style.outlineStyle !== 'none' && parseFloat(style.outlineWidth) >= 2;
        } catch (error) {
          focusVisible = false;
        }
        return {
          label: button.getAttribute('aria-label') || '',
          pressed: button.getAttribute('aria-pressed'),
          themeColor: (meta && meta.getAttribute('content')) || '',
          dataTheme: root.getAttribute('data-theme'),
          stored,
          overflow: Math.max(0, root.scrollWidth - root.clientWidth),
          focusVisible,
        };
        """
    )
    if dark["dataTheme"] != "dark" or dark["pressed"] != "true":
        failures.append(f"dark theme did not apply: data-theme={dark['dataTheme']!r} aria-pressed={dark['pressed']!r}")
    if "light" not in dark["label"].lower():
        failures.append(f"dark toggle aria-label should name the switch to light: {dark['label']!r}")
    if dark["themeColor"].lower() != "#10151e":
        failures.append(f"dark theme-color is {dark['themeColor']!r}")
    if dark["stored"] != "dark":
        failures.append(f"localStorage theme is {dark['stored']!r}")
    if dark["overflow"] > 1:
        failures.append(f"dark theme overflows by {dark['overflow']}px")
    if not dark["focusVisible"]:
        failures.append("theme toggle has no visible focus ring")

    driver.execute_script("document.getElementById('theme-toggle').click()")
    light = driver.execute_script(
        r"""
        const button = document.getElementById('theme-toggle');
        const meta = document.querySelector('meta[name="theme-color"]');
        return {
          label: button.getAttribute('aria-label') || '',
          pressed: button.getAttribute('aria-pressed'),
          themeColor: (meta && meta.getAttribute('content')) || '',
          dataTheme: document.documentElement.getAttribute('data-theme'),
          stored: localStorage.getItem('theme'),
        };
        """
    )
    if light["dataTheme"] is not None or light["pressed"] != "false":
        failures.append(f"light theme did not restore: data-theme={light['dataTheme']!r} aria-pressed={light['pressed']!r}")
    if "dark" not in light["label"].lower():
        failures.append(f"light toggle aria-label should name the switch to dark: {light['label']!r}")
    if light["themeColor"].lower() != "#172033":
        failures.append(f"light theme-color is {light['themeColor']!r}")
    if light["stored"] != "light":
        failures.append(f"localStorage theme after returning to light is {light['stored']!r}")

    if failures:
        raise AssertionError("; ".join(failures))


def smoke_viewport(width: int, height: int) -> ViewportResult:
    driver = make_driver(width, height)
    try:
        smoke_url = f"{SITE_URL}?smoke={int(time.time() * 1000)}#tab-experience"
        driver.get(smoke_url)
        wait = WebDriverWait(driver, 45)
        wait.until(EC.presence_of_element_located((By.ID, "tab-experience")))
        wait.until(lambda browser: "active" in browser.find_element(By.ID, "panel-experience").get_attribute("class").split())

        state = driver.execute_script(
            r"""
            const root = document.documentElement;
            const activeButton = document.querySelector('.tab-button.active');
            const panel = document.getElementById('panel-experience');
            const resumeLinks = [...document.querySelectorAll('a')].filter((anchor) => {
              const href = (anchor.getAttribute('href') || '').toLowerCase();
              let decoded = href;
              try { decoded = decodeURIComponent(href); } catch (error) { decoded = href; }
              const label = (anchor.textContent || '').replace(/\s+/g, ' ').trim().toLowerCase();
              return anchor.classList.contains('resume')
                || href.includes('.pdf')
                || decoded.includes('resume.pdf')
                || label.includes('résumé')
                || label.includes('resume');
            });
            return {
              activeTab: activeButton ? activeButton.id : null,
              panelActive: panel.classList.contains('active'),
              resumeLinkCount: resumeLinks.length,
              documentOverflowPx: Math.max(0, root.scrollWidth - root.clientWidth),
            };
            """
        )

        assert_theme_toggle(driver)

        console_errors = [
            entry.get("message", "")
            for entry in driver.get_log("browser")
            if entry.get("level") == "SEVERE"
        ]

        resume_pdf_on_disk = os.path.isfile(os.path.join(REPO_ROOT, RESUME_PDF_NAME))
        resume_pdf_status = fetch_status(RESUME_PDF_URL)

        failures: list[str] = []
        if state["activeTab"] != "tab-experience" or not state["panelActive"]:
            failures.append("Experience tab did not activate from the URL hash")
        if state["resumeLinkCount"] != 0:
            failures.append(f"Résumé link should be absent, found {state['resumeLinkCount']}")
        if resume_pdf_on_disk:
            failures.append(f"Résumé PDF should be gone from the repo: {RESUME_PDF_NAME}")
        if resume_pdf_status != 404:
            failures.append(f"Résumé PDF should be gone (expected HTTP 404): {resume_pdf_status}")
        if state["documentOverflowPx"] > 1:
            failures.append(f"Document overflows viewport by {state['documentOverflowPx']}px")
        if console_errors:
            failures.append(f"Browser console contains severe errors: {console_errors}")

        if failures:
            raise AssertionError("; ".join(failures))

        return ViewportResult(
            width=width,
            height=height,
            active_tab=state["activeTab"],
            resume_link_count=state["resumeLinkCount"],
            resume_pdf_on_disk=resume_pdf_on_disk,
            resume_pdf_status=resume_pdf_status,
            document_overflow_px=state["documentOverflowPx"],
            console_errors=console_errors,
        )
    except TimeoutException as error:
        raise AssertionError(f"Timed out waiting for the portfolio dashboard at {width}x{height}") from error
    finally:
        driver.quit()


def main() -> int:
    endpoint_result = wait_for_live_deployment()
    narrow_mobile = smoke_viewport(320, 1400)
    mobile = smoke_viewport(390, 1400)
    desktop = smoke_viewport(1280, 900)

    print(
        json.dumps(
            {
                "endpoints": endpoint_result,
                "narrowMobile": asdict(narrow_mobile),
                "mobile": asdict(mobile),
                "desktop": asdict(desktop),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:  # noqa: BLE001 - smoke test should emit one clear failure
        print(f"LIVE SMOKE FAILED: {type(error).__name__}: {error}", file=sys.stderr)
        raise
