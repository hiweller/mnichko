# Мъничко

**Open the app: https://hiweller.github.io/mnichko/**

A small app for learning Bulgarian a few minutes at a time. It works on a phone, with or without a signal.

## Adding or removing words

Edit the [Google Sheet](https://docs.google.com/spreadsheets/d/1Mic0tKfpnE4qebj2y7ZPT_zfRRmMrx2brbuJr4l7aDo/edit).

| Column | What goes in it |
|---|---|
| `bulgarian`, `english`, `topic` | The only ones you need. A new topic name makes a new section. |
| `active` | `no` hides a row. |
| `stress` | Optional. The same text with the stressed vowel as a capital: `котарАк`. |
| `tip` | Optional. A short note shown with the card. |
| `slot_options` | For a sentence with a blank (`___`). Either choices, `хляб=bread\|мляко=milk`, or a whole section: `#food`. |

Leave `id` and `type` empty in new rows. If you change the wording of a row that has no `id`, the app treats it as a new card.

- **To see new words straight away:** in the app, Settings > Update words.
- **Audio for new words** is made once a day. To get it sooner, open the Actions tab here, choose "Update the app", then "Run workflow".
- Then open the app twice: the first time it downloads the new version, the second time it shows it.
- A word without its own row can still be tapped, but shows no meaning. Give it a row and it will.

## Phrases from the family

Phrases go on the second tab of the sheet: English, Bulgarian and a note, with `___` for a blank. In the note, say what can go in the blank, or "anything". That tab is not read automatically. Now and then the new rows are checked, the blanks filled, matching nouns added, and the lot moved into `content/added-words.csv` as a section named after the month, such as `added december 2026`.

## Adding a recording

1. Record one word or sentence per file on a phone.
2. Name the file after the text, exactly as in the sheet. Capitals and punctuation don't matter: `котаракът е гладен.m4a`.
3. Open the `recordings` folder here, choose Add file > Upload files, and commit.

It replaces the computer voice for that card. To go back, delete the file from both `recordings` and `audio`.

## How it works

`.github/workflows/update.yml` runs on every change and once a day. It downloads the sheet, makes any missing audio, and publishes the site.

- `content/`: the page, a copy of the sheet, stress marks and word meanings
- `audio/`: one clip per word or sentence
- `tools/`: the scripts that build the site
- `web/`: icons and offline support

Voice: Piper "dimitar" (CC0). Progress is stored only in the browser; Settings has a code for moving it.
