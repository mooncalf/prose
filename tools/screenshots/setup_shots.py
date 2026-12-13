import json, os, shutil, random, string, sys
src = os.path.expanduser('~/Prose/Demo Novel')
root = sys.argv[1]
novel = os.path.join(root, 'Gullhaven')
proj = os.path.join(novel, 'Manuscript')
if os.path.exists(root): shutil.rmtree(root)
os.makedirs(root)
shutil.copytree(src, novel)
meta = os.path.join(proj, '.prose')
for d in ('drafts', 'comments'):
    shutil.rmtree(os.path.join(meta, d), ignore_errors=True)
    os.makedirs(os.path.join(meta, d))
os.makedirs(os.path.join(root, 'settings', 'themes'))
shutil.copy(os.path.expanduser('~/Developer/prose-themes/Prose Lamplight.css'), os.path.join(root, 'settings', 'themes'))
json.dump({'authorName': 'You', 'theme': 'user:Prose Lamplight.css', 'appearance': 'light'}, open(os.path.join(root, 'settings', 'state.json'), 'w'))

doc = '75vha2octdan'
chapter = os.path.join(proj, 'Part One', 'Chapter 1 – The Lamp Goes Dark.md')
base = """# The Lamp Goes Dark

## The storm

The storm came in sideways, the way it always did on Gullhaven. Mara Quill climbed the hundred and twelve steps of the lighthouse with a lantern in her teeth and found the great lamp **cold**.

Her father, Bram Quill, was nowhere in the tower. His logbook lay open on the desk, the last entry only half written.

She struck a match. The wind took it. She struck another and cupped it close, and for a moment the brass of the lamp gave back her own face, small and frightened.

## The reef

Out past the point, a ship's bell rang once, then twice, then not at all.

Mara knew every rock on that reef by name. Her father had taught them to her the way other fathers taught prayers.

## The logbook

The last entry was dated the night before. *Wind north-east, rising. Lamp trimmed at six. A ship without lights off the Teeth, and a man on the shore with a lantern, signalling.*

### The missing page

The page after it had been cut out with a knife, close to the spine, so neatly that she nearly missed it.

She read the entry three times. Then she closed the book, put it inside her coat, and went down the hundred and twelve steps to find out who had been on the shore.
"""
open(chapter, 'w').write(base)

rid = lambda n=12: ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(n))
SAM = [('came in sideways, the way', 'came in sideways off the sea, the way'),
       ('the last entry only half written.', 'the last entry stopping mid-word.')]
PRI = [('and for a moment the brass', 'and the brass'),
       ('small and frightened.', 'small and afraid.'),
       ('then twice, then not at all.', 'then twice, and then not at all.')]

def apply(text, edits, author, spans):
    for old, new in edits:
        assert text.count(old) == 1, old
        i = text.index(old)
        p = 0
        while p < min(len(old), len(new)) and old[p] == new[p]: p += 1
        s = 0
        while s < min(len(old), len(new)) - p and old[-1 - s] == new[-1 - s]: s += 1
        ins = new[p:len(new) - s]
        text = text[:i] + new + text[i + len(old):]
        at = i + p
        if spans is not None:
            if ins:
                spans.append((at, at + len(ins), author, False))
            else:
                spans.append((at - 1, at + 1, author, True))
    return text

def anchor(text, a, b):
    return {'quote': text[a:b], 'prefix': text[max(0, a - 32):a], 'suffix': text[b:b + 32], 'offset': a}

def make_draft(name, who, status, source, text, spans=None, comments=(), extra=None):
    did = 'd_' + rid()
    d = os.path.join(meta, 'drafts', did)
    for sub in ('base', 'text'): os.makedirs(os.path.join(d, sub))
    open(os.path.join(d, 'base', doc + '.md'), 'w').write(base)
    open(os.path.join(d, 'text', doc + '.md'), 'w').write(text)
    rec = {'id': did, 'name': name, 'for': who, 'from': None, 'previous': None, 'docs': [doc], 'status': status,
           'source': source, 'created': '2026-12-10T09:00:00.000Z', 'updated': '2026-12-12T16:00:00.000Z'}
    json.dump(rec, open(os.path.join(d, 'draft.json'), 'w'), indent=2)
    if spans:
        os.makedirs(os.path.join(d, 'attribution'))
        out = []
        for a, b, author, deleted in spans:
            sp = {'anchor': anchor(text, a, b), 'author': author, 'at': '2026-12-11T14:00:00.000Z'}
            if deleted: sp['deleted'] = True
            out.append(sp)
        json.dump({'spans': out}, open(os.path.join(d, 'attribution', doc + '.json'), 'w'), indent=2)
    for quote, author, body in comments:
        os.makedirs(os.path.join(d, 'comments', doc), exist_ok=True)
        a = text.index(quote); t = 't_' + rid()
        th = {'id': t, 'doc': doc, 'anchor': anchor(text, a, a + len(quote)), 'resolved': None,
              'posts': [{'id': 'p_' + rid(), 'author': {'name': author, 'kind': 'human'}, 'created': '2026-12-11T14:05:00.000Z',
                         'edited': None, 'body': body}], 'updated': '2026-12-11T14:05:00.000Z'}
        json.dump(th, open(os.path.join(d, 'comments', doc, t + '.json'), 'w'), indent=2)
    if extra: extra(d)
    return did

C_PRI = ('**cold**', 'Priya', 'Is “cold” enough? Maybe “dark and cold”.')
C_SAM = ('the way other fathers taught prayers', 'Sam', 'Love this line. Don’t touch it.')
make_draft('Sam — Chapter 1', 'Sam', 'returned',
           {'kind': 'docx', 'sent': '2026-12-10T09:00:00.000Z', 'returned': '2026-12-11T15:00:00.000Z', 'file': 'Chapter 1 — Sam.docx', 'returnedFile': 'Chapter 1 — Sam.docx'},
           apply(base, SAM, 'Sam', None), comments=[C_SAM])
make_draft('Priya — Chapter 1', 'Priya', 'returned',
           {'kind': 'pdf', 'sent': '2026-12-10T09:00:00.000Z', 'returned': '2026-12-11T18:00:00.000Z', 'file': 'Chapter 1 — Priya.pdf', 'returnedFile': 'Chapter 1 — Priya.pdf'},
           apply(base, PRI, 'Priya', None), comments=[C_PRI])
def jo_sent(d):
    os.makedirs(os.path.join(d, 'sent'))
    json.dump({'kind': 'prose', 'file': 'Chapter 1 — Jo.prosedraft', 'text': '', 'docs': [], 'package': 'k_' + rid()}, open(os.path.join(d, 'sent', 'export.json'), 'w'))
make_draft('Jo — Chapter 1', 'Jo', 'sent', {'kind': 'prose', 'sent': '2026-12-12T10:00:00.000Z', 'file': 'Chapter 1 — Jo.prosedraft'}, base, extra=jo_sent)
spans = []
t = apply(base, SAM, 'Sam', spans)
t = apply(t, PRI, 'Priya', spans)
# spans were recorded against the text at the time; recompute positions against the final text by quote search
final_spans = []
for a, b, author, deleted in spans:
    final_spans.append((a, b, author, deleted))
# Sam's edits come before Priya's in the text order only partly, so re-locate each by its quote in the final text
fixed = []
for (a, b, author, deleted), (old, new) in zip(spans, SAM + PRI):
    i = t.index(new)
    p = 0
    while p < min(len(old), len(new)) and old[p] == new[p]: p += 1
    s = 0
    while s < min(len(old), len(new)) - p and old[-1 - s] == new[-1 - s]: s += 1
    at = i + p; ins = new[p:len(new) - s]
    fixed.append((at, at + len(ins), author, False) if ins else (at - 1, at + 1, author, True))
make_draft('Readers’ notes', None, 'local', {'kind': 'local'}, t, spans=fixed, comments=[C_PRI, C_SAM])
import uuid
pid = str(uuid.uuid4())
os.makedirs(os.path.join(root, 'projects'), exist_ok=True)
json.dump({'format': 1, 'id': pid, 'name': 'Gullhaven', 'order': 1,
           'folders': [os.path.join(novel, f) for f in ('Manuscript', 'Characters', 'Scenes', 'Research')],
           'targets': {'project': {'words': 90000}, 'session': {'words': 1000}},
           'created': '2026-12-01T09:00:00.000Z', 'updated': '2026-12-01T09:00:00.000Z'},
          open(os.path.join(root, 'projects', pid + '.json'), 'w'), indent=2)
print(pid)
