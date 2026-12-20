"""The list of dailies and how to collect each one.

Each daily has a list of *steps* (clicks done in order). Each step is a tuple of
*alternatives*; the first one found on the page is used. An alternative can be:

    "some text"         a visible button/link whose label contains this text
    "css:<selector>"    the first visible element matching a CSS selector
    "url:<path>"        no click - just open this link (some dailies collect that way)

URLs come from https://www.sunnyneo.com/dailies.php
"""

from __future__ import annotations

from dataclasses import dataclass

Step = tuple[str, ...]


@dataclass(frozen=True)
class Daily:
    name: str
    path: str
    steps: tuple[Step, ...] = ()
    enabled: bool = True
    wait: float = 0.0                   # extra seconds to stay after the last click
    any_submit: bool = False            # fall back to the page's main submit button
    months: tuple[int, ...] = ()        # only run in these months (empty = all year)
    if_missing: str | None = None       # message when there's nothing to click (not an error)

    def matches(self, words: list[str]) -> bool:
        """True if any word appears in the name (used by --only)."""
        name = self.name.lower()
        return any(w.lower() in name for w in words)


DAILIES: tuple[Daily, ...] = (
    # --- free stuff: one click ---------------------------------------------------
    Daily("Giant Jelly", "/jelly/jelly.phtml", (("grab some jelly",),)),
    Daily("Giant Omelette", "/prehistoric/omelette.phtml", (("grab some omelette",),)),
    Daily("Tombola", "/island/tombola.phtml", (("play tombola",),)),
    Daily("Fruit Machine", "/desert/fruitmachine.phtml", (("spin, spin, spin", "spin"),), wait=22),
    Daily("Coltzan's Shrine", "/desert/shrine.phtml", (("approach the shrine",),)),
    Daily("Healing Springs", "/faerieland/springs.phtml", (("heal my pets", "heal all", "heal"),), any_submit=True),
    Daily("Discarded Plushie (TDMBGPOP)", "/faerieland/tdmbgpop.phtml", (("talk to the plushie", "visit the plushie"),)),
    Daily("Fishing Vortex", "/water/fishing.phtml", (("reel in your line", "reel in"),)),
    Daily("Apple Bobbing", "/halloween/applebobbing.phtml",
          (("css:#bob_button", "css:a[href*='bobbing=1']", "bob for apples",
            "url:/halloween/applebobbing.phtml?bobbing=1"),)),
    Daily("Anchor Management", "/pirates/anchormanagement.phtml",
          (("css:#btn-fire", "css:#form-fire-cannon button", "css:#form-fire-cannon input[type=submit]",
            "css:form[action*='anchormanagement'] button", "css:form[action*='anchormanagement'] input[type=image]",
            "fire the cannon", "fire"),), any_submit=True),
    Daily("Deserted Tomb", "/worlds/geraptiku/tomb.phtml", (("open the door",), ("continue on", "continue"))),
    Daily("Bank Interest", "/bank.phtml", (("collect interest",),)),
    Daily("Altador Gift", "/altador/council.phtml", (("collect", "gift"),)),
    Daily("Meridell Rubbish Dump", "/medieval/rubbishdump.phtml", (("oh well, let's see", "see what's", "rummage"),)),
    Daily("Forgotten Shore", "/pirates/forgottenshore.phtml", (("search", "shore"),)),
    Daily("Grave Danger", "/halloween/gravedanger/index.phtml", (("send", "dig"),), enabled=False),

    # --- just visiting the page collects these ----------------------------------------
    Daily("Shop of Offers (Slorg)", "/shop_of_offers.phtml?slorg_payout=yes"),
    Daily("Obsidian Quarry", "/magma/quarry.phtml"),
    Daily("Island Mystic", "/island/mystichut.phtml"),
    Daily("Tarla's Toolbar Treasures", "/freebies/tarlastoolbar.phtml"),
    Daily("Monthly Freebies", "/freebies/"),

    # --- seasonal / conditional -----------------------------------------------------
    Daily("Advent Calendar", "/winter/adventcalendar.phtml",
          (("collect your prize", "css:form[action*='adventcalendar'] input[type=submit]",
            "css:form[action*='adventcalendar'] button", "css:a[href*='adventcalendar.phtml?']",
            "css:.advent-door, .door.today, .today", "open the door", "click here"),),
          any_submit=True, months=(12,)),
    Daily("Snowager", "/winter/snowager.phtml",
          (("attempt to steal", "css:a[href*='snowager2.phtml']", "css:a[href*='steal']", "steal a piece", "steal"),),
          if_missing="awake - not nap time, left the page"),
)
# Not included: wheels, Lunar Temple, Trudy's Surprise, lottery, Food Club, quests -
# they need real decisions or HTML5 games.
