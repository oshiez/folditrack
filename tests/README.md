# Tests
They open the real app in a browser with made-up data. Needs Python and `pip install playwright && playwright install chromium`. Run them from this folder, for example `python3 features.py`. Lines starting with FAIL or ERR are problems.

- `features.py` goes through every feature. `menus.py` covers right-click menus, deleting, filters, page animations and the color picker. `tour.py` covers the setup and tour.
- `late_night.py` checks practice after midnight and reminders. `shared_copy.py` checks opening someone else's copy in Claude.
- `random_use.py 0 9` clicks around at random with nine different seeds. `contrast.py` checks that text is readable in every theme.
- `alone.py` checks the version on its own: offline, updates, backups. `frontpage.py` checks the front page. `install.py` installs it for real in a visible Chrome (needs Xvfb, xdotool and ImageMagick on Linux).
- `accounts/` tests login and syncing against the real server software. `be.sh` starts it. It expects Postgres, plus the `postgrest` and Supabase `auth` programs unpacked in `/tmp/be`. Then run `acc.py`.
- `h.py` is the stand-in for Claude that the others share.
