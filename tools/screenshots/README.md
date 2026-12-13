# Taking screenshots of Prose for the site

These scripts run a separate copy of Prose on a copy of the Demo Novel, with its own settings, so nothing touches your real settings or projects.

1. `python3 setup_shots.py <folder>` copies `~/Prose/Demo Novel` (Manuscript, Characters, Scenes, Research) to `<folder>/Gullhaven`, writes a Project called Gullhaven for it in `<folder>/projects`, and prints the Project's id. It rewrites Chapter 1 and adds sample drafts to the Manuscript: back from Sam (Word) and Priya (PDF), out with Jo (Prose package), and a merged "Readers' notes" draft with each change credited. It also sets up a settings folder with the Prose Lamplight theme and "You" as the comment author.
2. Start Prose on it (port 9344 for the DevTools protocol):

   ```bash
   R=<folder>; PROSE_USER_DATA=$R/settings PROSE_OPEN_PROJECT=<id> PROSE_PROJECTS_DIR=$R/projects PROSE_SCRATCH_DIR=$R/scratch PROSE_DEBUG_PORT=9344 /Applications/Prose.app/Contents/MacOS/Prose
   ```

3. For the two-pane sidebar, run `localStorage.setItem('prose.twoPane','true')` with `cdp.mjs eval`, then reload. Drive it with `node cdp.mjs click <x> <y>` or `node cdp.mjs eval '<js>'`. Sidebars use macOS vibrancy, which captures as black, so give them a solid colour first with an injected style (`--bg-sidebar`).
4. `node shots.mjs 1280 800 <out>` saves `<out>-light.png` and `<out>-dark.png` at 2x.
5. Convert for the site with `cwebp -q 84 -resize 2000 0`.

Stop only the copy you started (the process listening on port 9344).
