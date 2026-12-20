"""Everything that touches Chrome: starting it, logging in, finding and clicking things."""

from __future__ import annotations

import logging
import random
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

log = logging.getLogger(__name__)

BASE_URL = "https://www.neopets.com"
NEOPASS_URL = "https://neopass.neopets.com/"   # only used if the NeoPass button can't be found

# --- NeoPass login (the default) -------------------------------------------------------
# The "log in with NeoPass" button on neopets.com/login/, in dailies.py's alternatives format.
# Going through this button (instead of straight to NeoPass) is what makes NeoPass send
# you back to Neopets.com afterwards.
NEOPASS_BUTTON = (
    "log in with neopass", "login with neopass", "sign in with neopass", "continue with neopass",
    "css:a[href*='neopass.neopets.com/login'], a[href*='oauth2/auth']",
    "css:a:has(img[alt*='neopass' i]), button:has(img[alt*='neopass' i])",
    "neopass",
)

# Returns the best clickable element for a list of alternatives (see dailies.py).
# Real buttons are preferred over links so a sidebar link can't beat the actual button.
FIND_JS = r"""
const els = [...document.querySelectorAll(
  'input[type=submit],input[type=button],input[type=image],button,[role=button],a,area,div[onclick],span[onclick]')];
const label = e => ((e.value || '') + ' ' + (e.innerText || '') + ' ' + (e.alt || '') + ' ' + (e.title || '') + ' ' +
                    (e.getAttribute('aria-label') || '')).toLowerCase().replace(/\s+/g, ' ').trim();
const visible = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
  return (r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none') || e.tagName === 'AREA'; };
const rank = e => (e.tagName === 'A' || e.tagName === 'AREA') ? 1 : 0;
for (const w of arguments[0]) {
  if (w.startsWith('css:')) {
    try { const el = [...document.querySelectorAll(w.slice(4))].find(visible); if (el) return el; } catch (e) {}
    continue;
  }
  if (w.startsWith('url:')) continue;
  const lw = w.toLowerCase();
  const hits = els.filter(e => visible(e) && label(e).includes(lw)).sort((a, b) => rank(a) - rank(b));
  if (hits.length) return hits[0];
}
return null;
"""

# The page's main submit button (fallback for dailies with `any_submit=True`).
SUBMIT_JS = r"""
const c = document.querySelector('#content, .content, #container__2020, main') || document.body;
return [...c.querySelectorAll('input[type=submit],button[type=submit],form button')]
  .find(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 &&
               !/search|log ?in|log ?out|go$/i.test(e.value || e.innerText || ''); }) || null;
"""

TEXT_JS = r"""
const c = document.querySelector('#content, .content, #container__2020, main, body');
return (c ? c.innerText : document.body.innerText).replace(/\s+/g, ' ').trim();
"""


def human_pause(low: float = 3.5, high: float = 7.5) -> None:
    """Random delay so the timing isn't robotic."""
    time.sleep(random.uniform(low, high))


class Browser:
    """A thin wrapper around one Chrome window."""

    def __init__(self, driver: WebDriver, logs_dir: Path | None = None):
        self.driver = driver
        self.logs_dir = logs_dir          # where snapshot() saves pages that need fixing

    @classmethod
    def launch(cls, logs_dir: Path | None = None) -> "Browser":
        opts = Options()
        opts.add_argument("--window-size=1200,900")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        opts.add_experimental_option("detach", True)  # keep the window open if the script crashes
        return cls(webdriver.Chrome(options=opts), logs_dir)   # Selenium Manager fetches chromedriver

    # --- navigation / reading --------------------------------------------------------
    def open(self, path: str) -> None:
        self.driver.get(BASE_URL + path)

    @property
    def url(self) -> str:
        return self.driver.current_url

    def page_text(self) -> str:
        return self.driver.execute_script(TEXT_JS) or ""

    def on_neopass(self) -> bool:
        """True while the window is on NeoPass's own site (neopass.neopets.com)."""
        try:
            return (urlparse(self.url).hostname or "").startswith("neopass.")
        except WebDriverException:
            return False

    # --- login -------------------------------------------------------------------------
    def is_logged_in(self) -> bool:
        """Checks the current page without navigating, so it never interrupts typing."""
        try:
            if self.on_neopass():                     # still signing in over on NeoPass
                return False
            if self.driver.get_cookie("neologin"):
                return True
            if "login" in self.url.lower():
                return False
            return bool(self.driver.execute_script("return !!document.querySelector('a[href*=\"logout\"]')"))
        except WebDriverException:
            return False

    def wait_for_login(self, neopass: bool = True, timeout_s: int = 600, poll_s: float = 2.0) -> bool:
        """Opens Neopets. If logged out, takes you to the NeoPass sign-in (or the classic
        login page) and waits for you to log in."""
        self.open("/")
        human_pause(1.5, 2.5)
        if self.is_logged_in():
            log.info("Already logged in.")
            return True

        if neopass:
            self.go_to_neopass()
        else:
            self.open("/login/")

        where = "on NeoPass" if neopass and self.on_neopass() else "in the browser window"
        log.info(">>> Log in %s. I'll start automatically once you're back on Neopets.", where)
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            time.sleep(poll_s)
            if self.is_logged_in():
                log.info("Logged in - starting in 3 seconds...")
                time.sleep(3)
                return True
        log.error("Timed out waiting for login.")
        return False

    def go_to_neopass(self) -> None:
        """Opens the Neopets login page and clicks its NeoPass button for you."""
        self.open("/login/")
        human_pause(1.5, 3.0)
        if self.on_neopass():                         # Neopets already sent us there
            return
        button = self.find(NEOPASS_BUTTON)
        if button is not None:
            self.click(button)
            try:
                WebDriverWait(self.driver, 15).until(lambda _: self.on_neopass())
                return
            except TimeoutException:
                pass
        saved = self.snapshot(self.logs_dir, "login page") if self.logs_dir else None
        log.warning("Couldn't find the NeoPass button on the Neopets login page, so I opened NeoPass "
                    "directly. If NeoPass shows its own page after you sign in, open Neopets.com from there.%s",
                    f" (Saved the login page as {saved} in neo_logs so the button can be fixed.)" if saved else "")
        self.driver.get(NEOPASS_URL)

    # --- finding & clicking --------------------------------------------------------------
    def find(self, alternatives: tuple[str, ...]) -> WebElement | None:
        return self.driver.execute_script(FIND_JS, list(alternatives))

    def find_submit(self) -> WebElement | None:
        return self.driver.execute_script(SUBMIT_JS)

    def click(self, el: WebElement) -> None:
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'})", el)
        human_pause(1.0, 2.2)
        try:
            el.click()
        except WebDriverException:            # e.g. something overlapping the button
            self.driver.execute_script("arguments[0].click()", el)

    # --- debugging -----------------------------------------------------------------------
    def snapshot(self, folder: Path, label: str) -> str:
        """Saves a screenshot + the page HTML so a broken daily can be fixed later."""
        folder.mkdir(parents=True, exist_ok=True)
        slug = "".join(ch for ch in label.lower().split(" (")[0] if ch.isalnum() or ch == " ").replace(" ", "-")
        stem = folder / f"{datetime.now():%Y%m%d-%H%M%S}-{slug}"
        try:
            self.driver.save_screenshot(f"{stem}.png")
            Path(f"{stem}.html").write_text(self.driver.page_source, encoding="utf-8")
        except WebDriverException:
            pass
        return stem.name

    def close(self) -> None:
        try:
            self.driver.quit()
        except WebDriverException:
            pass
