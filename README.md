# Quizkort-questions

Danish quiz questions for the Quizkort app. Questions only, no app code.

- `index.json` – what the app reads: every category with count, checksum and update time.
- `questions/` – one file per category, built by `merge.py`. Do not edit by hand.
- `sources/` – the files to add or edit. One `#game|category` heading, then `question|answer` per line.

After changing `sources/`, run `python3 merge.py`, then commit and push.

Most questions are written by AI and only partly fact-checked, so expect mistakes.
