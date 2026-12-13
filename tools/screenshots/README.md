# Taking screenshots of Prose for the site

These scripts run a separate copy of Prose on a copy of the Demo Novel, with its own settings, so nothing touches your real settings or projects.

1. `python3 setup_shots.py <folder>` copies `~/Prose/Demo Novel` as it is, drafts and comments included, to `<folder>/Gullhaven`, writes a Project called Gullhaven for it in `<folder>/projects`, and prints the Project's id. It also sets up a settings folder with the Prose Lamplight theme and "You" as the comment author. Nothing in `~/Prose` is changed.
2. Start the dev build of Prose on it (port 9344 for the DevTools protocol), from the app's repository:

   ```bash
   R=<folder>; cd ~/Developer/WordUp/apps/desktop && PROSE_USER_DATA=$R/settings PROSE_OPEN_PROJECT=<id> PROSE_PROJECTS_DIR=$R/projects PROSE_SCRATCH_DIR=$R/scratch PROSE_DEBUG_PORT=9344 npx electron-vite dev
   ```

3. For the two-pane sidebar, run `localStorage.setItem('prose.twoPane','true')` with `cdp.mjs eval`, then reload. Drive it with `node cdp.mjs click <x> <y>` or `node cdp.mjs eval '<js>'`. Sidebars use macOS vibrancy, which captures as black, so give them a solid colour first with an injected style (`--bg-sidebar`).
4. `node shots.mjs 1200 750 <out>` saves `<out>-light.png` and `<out>-dark.png` at 2x.
5. Convert for the site with `cwebp -q 84 -resize 2000 0`.

Stop only the copy you started: the Electron process listening on port 9344 and the `electron-vite dev` process above it.

## The Prose Companion

The companion section pairs Prose, showing Claude's suggestions, with the companion window. Claude's answers are real; only the way they reach the page differs.

1. Set up and start Prose as above. `setup_shots.py` already allows AI for each folder.
2. Copy `~/Developer/WordUp/apps/companion` to a scratch folder. In its `dev/shim.js`, make `sample.json` push the prompt, then wait for `dev/answer-<n>.json` (n counts the prompts from 1) and return it, in place of the canned answer. Run its `dev/serve.mjs` (port 5317).
3. Open `http://127.0.0.1:5317/`, put the test copy's settings folder in Settings, choose a focus and click Suggested edits. Save the prompt (`window.__prompts[0].prompt`), run it with `claude -p "$(cat prompt.txt)" --model sonnet < /dev/null`, and save the JSON line it prints as `dev/answer-1.json`. The suggestions then appear in Prose.
4. Take the Prose shot with `shots.mjs`.
5. `node dark-vars.mjs > dark.json` reads Prose's dark theme values. Then `node companion-shot.mjs <scratch> <settings folder> "$(cat dark.json)"` runs the same action in a throwaway headless Chrome and saves `companion-light.png` and `companion-dark.png` at 444 × 696 @2x. The answer file is still there, so this run adds the same suggestions to Prose again; take the Prose shot first.
