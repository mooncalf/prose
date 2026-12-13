# Sets up a throwaway copy of the Demo Novel for screenshots.
# Usage: python3 setup_shots.py <folder>   (prints the Project id to open)
# The Demo Novel is copied as it is, drafts and comments included.
# Nothing in ~/Prose is changed.
import json, os, shutil, sys, uuid

src = os.path.expanduser('~/Prose/Demo Novel')
root = sys.argv[1]
novel = os.path.join(root, 'Gullhaven')
if os.path.exists(root): shutil.rmtree(root)
os.makedirs(root)
shutil.copytree(src, novel, ignore=shutil.ignore_patterns('.DS_Store'))

os.makedirs(os.path.join(root, 'settings', 'themes'))
shutil.copy(os.path.expanduser('~/Developer/prose-themes/Prose Lamplight.css'), os.path.join(root, 'settings', 'themes'))
json.dump({'authorName': 'You', 'theme': 'user:Prose Lamplight.css', 'appearance': 'light'},
          open(os.path.join(root, 'settings', 'state.json'), 'w'))

# Allow AI for each folder, so the Prose Companion can work on the copy.
allowed = {}
for f in ('Manuscript', 'Characters', 'Scenes', 'Research'):
    allowed[json.load(open(os.path.join(novel, f, '.prose', 'project.json')))['id']] = '2026-12-01T09:00:00.000Z'
json.dump({'allowed': allowed}, open(os.path.join(root, 'settings', 'ai.json'), 'w'))

pid = str(uuid.uuid4())
os.makedirs(os.path.join(root, 'projects'))
json.dump({'format': 1, 'id': pid, 'name': 'Gullhaven', 'order': 1,
           'folders': [os.path.join(novel, f) for f in ('Manuscript', 'Characters', 'Scenes', 'Research')],
           'targets': {'project': {'words': 90000}, 'session': {'words': 1000}},
           'created': '2026-12-01T09:00:00.000Z', 'updated': '2026-12-01T09:00:00.000Z'},
          open(os.path.join(root, 'projects', pid + '.json'), 'w'), indent=2)
print(pid)
