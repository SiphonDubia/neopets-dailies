# neopets-dailies

This is a Selenium bot that gets [Neopets](https://www.neopets.com) dailies done. Giant Jelly, Omelette, Tombola, Fruit Machine, Coltzan's Shrine, bank interest(if possible) and some others in a browser window. 

```
$ python -m neodailies
>>> Log in on NeoPass. I'll start automatically once you're back on Neopets.
Logged in - starting in 3 seconds...
Neopian date 2026-12-15 - 22 dailies

  OK   Giant Jelly                    You take some Strawberry Jelly...
  OK   Giant Omelette                 You approach the Giant Omelette...
  OK   Fruit Machine                  Spin, spin, spin!...
  --   Snowager                       awake - not nap time, left the page
  OK   Bank Interest                  You have collected your interest...
  ...
20 done, 0 failed. Progress is kept in ./NEO
```

> **Disclaimer:** I'm of the opinion that Neopets' Terms of service does not allow automation tools. There's a chance an account can be frozen for using this. This project is for LEARNING BROWSER AUTOMATION and POTENTIAL USE-CASE APPLICATION. Use it at your own risk.

## Features

- **Login.** You should log in (yourself) in the bot's window, the bot will assess and start once you login. Be aware, that cloudflare is used for the login page with neopass, I cannot test an account that predated neopass as I  migrated to using it and automating the login causes the cloud flare check to fail. Logging in is the only work that has to be done after running the script.
- **Memory.** Re-running only does what's left. 
- **Skips finished dailies** instead of erroring.
- **Human pacing:** random 3–8s pauses, and a 22s wait for the Fruit Machine spin.
- **Self-documenting failures:** if a button can't be found, a screenshot and the page HTML are saved to `NEO/neo_logs/` so the entry can be fixed.
- **Easy to extend:** every daily is one line in [`neodailies/dailies.py`](neodailies/dailies.py).

## Install

Requires Python 3.10+ and Google Chrome.

```bash
git clone https://github.com/SiphonDubia/neopets-dailies.git
cd neopets-dailies
pip install -r requirements.txt
```

Selenium downloads the matching ChromeDriver on its own.

## Usage

```bash
python run.py                               # same as python -m neodailies
python -m neodailies                        # log in, then collect everything left today
python -m neodailies --list                 # what's on/off and done today
python -m neodailies --only jelly omelette  # just some dailies (match the name)
python -m neodailies --force                # attempt to redo ones already collected today
python -m neodailies --data-dir D:\NEO      # keep progress somewhere else (default: ./NEO)
```

## How it works

| Module | Job |
|---|---|
| [`dailies.py`](neodailies/dailies.py) | The list of dailies and how to collect each one |
| [`browser.py`](neodailies/browser.py) | Chrome: launching, finding and clicking buttons |
| [`runner.py`](neodailies/runner.py) | Collects one daily, then loops through the list |
| [`state.py`](neodailies/state.py) | Saves what's been done today, reset by Neopian date |
| [`cli.py`](neodailies/cli.py) | Command-line options |


**Finding buttons.** Neopets pages differ a lot, so each daily lists *alternatives*, and the first one found is clicked:

```python
Daily("Deserted Tomb", "/worlds/geraptiku/tomb.phtml",
      (("open the door",),             # step 1
       ("continue on", "continue")))   # step 2: either wording works
```

An alternative can be text on a button or link (`"grab some jelly"`), a CSS selector (`"css:#btn-fire"`), or a link to open directly (`"url:/halloween/applebobbing.phtml?bobbing=1"`). The search runs as JavaScript inside the page and prefers real buttons over links, so a sidebar link that mentions "Jelly" can't beat the actual *Grab some Jelly* button.

**Done detection.** If there's nothing to click and the page says something like *come back tomorrow*, the daily counts as done. The Snowager is simply left alone when it's awake.

## Adding a daily

Add one line to `DAILIES` in `neodailies/dailies.py`:

```python
Daily("My New Daily", "/path/to/page.phtml", (("text on the button",),)),
```

Options: `wait=20` (stay longer after clicking), `any_submit=True` (fall back to the page's main button), `months=(12,)` (seasonal), `enabled=False` (turn off).

Not included: wheels, Lunar Temple, Trudy's Surprise, lottery, Food Club and quests, because they need real decisions or HTML5 games.

## Development

```bash
pip install pytest
pytest
```

Inspired by [SunnyNeo's dailies list](https://www.sunnyneo.com/dailies.php).

## License

[MIT](LICENSE)



