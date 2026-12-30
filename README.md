# Мъничко

**Open the app: https://hiweller.github.io/mnichko/**

A small app for learning Bulgarian a few minutes at a time. It works on a phone, with or without a signal.

## Adding or removing words

Edit the [Google Sheet](https://docs.google.com/spreadsheets/d/1Mic0tKfpnE4qebj2y7ZPT_zfRRmMrx2brbuJr4l7aDo/edit).

| Column | What goes in it |
|---|---|
| `bulgarian`, `english` | The only ones you need. |
| `topic` | Optional. Left empty, the row goes into a section for the month it was added, such as "Added December 2026". A new topic name makes a new section. |
| `active` | `no` hides a row. |
| `stress` | Optional. The same text with the stressed vowel as a capital: `котарАк`. |
| `tip` | Optional. A short note shown with the card. |
| `slot_options` | For a sentence with a blank (`___`). Either choices, `хляб=bread\|мляко=milk`, or a whole section: `#food`. A sentence with a blank stays out of the app until it has at least two choices. |

Leave `id` and `type` empty in new rows. If you change the wording of a row that has no `id`, the app treats it as a new card.

- **To see new words straight away:** in the app, Settings > Update words.
- **Audio for new words** is made once a day. To get it sooner, open the Actions tab here, choose "Update the app", then "Run workflow".
- Then open the app twice: the first time it downloads the new version, the second time it shows it.
- A word without its own row can still be tapped, but shows no meaning. Give it a row and it will.

## Phrases from the family

Add them to the same sheet, with only the Bulgarian and English filled in. For a sentence with a blank, someone fills in `slot_options` later, with each noun in the form the sentence needs: `ключовете ми=my keys`.

## Levels

A card is remembered after 1 day, 3 days, 1 week and 1 month. Each level needs that long a wait, plus three right answers in a row or one right answer of each kind of question. A miss starts the count again.

"Pronouns & verbs" is a course: rows P01 to P40 are five lessons that can be picked and repeated in any order, and other rows with the topic `pronouns` follow as lessons of eight.

## Order of topics

New cards come from the basics first, then from the monthly sections, oldest first. A topic moves to the bottom once 90% of its cards are remembered after a week. Any topic can be put away from its own page.

## Adding a recording

1. Record one word or sentence per file on a phone.
2. Name the file after the text, exactly as in the sheet. Capitals and punctuation don't matter: `котката е гладна.m4a`.
3. Open the `recordings` folder here, choose Add file > Upload files, and commit.

It replaces the computer voice for that card. To go back, delete the file from both `recordings` and `audio`.

## How it works

`.github/workflows/update.yml` runs on every change and once a day. It downloads the sheet, makes any missing audio, and publishes the site.

- `content/`: the page, a copy of the sheet, stress marks and word meanings
- `audio/`: one clip per word or sentence
- `tools/`: the scripts that build the site
- `web/`: icons and offline support

Voice: Piper "dimitar" (CC0). Progress is stored only in the browser; Settings has a code for moving it.
