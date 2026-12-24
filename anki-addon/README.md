# JFZ Study Companion for Anki Desktop

## 2.4.0 · JFZ Kanji review uploads and intervals on macOS

Install [jfz-study-companion.ankiaddon](../dist/jfz-study-companion.ankiaddon) via **Tools → Add-ons → Install from file** and restart Anki. Upgrading from 2.2.1 or 2.3.0 needs no Setup, TSV import, or full sync. If already paired, choose **Tools → JFZ Study Companion → Upload kanji reviews now** once to send current intervals. Skip pairing below. Select the profile containing your JFZ decks.

1. Choose **Tools → JFZ Study Companion → Connect JFZ Kanji** and confirm. Anki copies a temporary public pairing request and opens the private [JFZ Kanji site](https://jfz-kanji-zeku.zekumoru-dgh.chatgpt.site/?connect=anki).
2. Sign in if needed. If the pairing window did not open, select **your avatar → Anki Desktop**. Paste the request made by your Mac and select **Pair Mac**. Only use requests created on your own Mac.
3. Choose **Copy code**, paste it into the waiting Anki dialog, then select **OK**. Approve macOS Keychain access if prompted. The first upload starts immediately. The site supports one paired profile at a time.

Anki Desktop sends a read-only copy of forward JFZ Kanji answers after collection sync. After studying on a phone or AnkiWeb, sync Desktop to bring those reviews in. **Upload kanji reviews now** sends the current local history without starting AnkiWeb sync. An upload while quitting is best effort. The next sync retries from the complete history, and the site ignores duplicate timestamps. Check the last upload under **avatar → Anki Desktop**. Switching to the trainer tab or reloading it refreshes the data.

Only the glyph, review timestamp, rating, review type and current interval in days are sent. The interval is attached to each card’s latest answer, even when that answer was uploaded earlier. The site merges with its existing card library. Brand-new characters need the corresponding library entries and artwork before their reviews can appear. Deleted or undone reviews already uploaded are not automatically removed. No card HTML, vocabulary, reverse cards, Anki credentials or media are uploaded. The trainer keeps its own practice history and never writes back to Anki.

Access is off by default. Pairing uses the Mac's built-in OpenSSL and stores credentials in the login Keychain, scoped to the current profile folder. **Disconnect JFZ Kanji** in Anki removes local access. Use **Disconnect Desktop** on the site to revoke its upload key, including for a lost Mac. Re-pairing replaces the old upload key. Neither action removes review history. Moving or renaming a profile requires pairing again.

## Update an existing six-deck installation

For **2.2.1 Kanji Words Reversed**, install the archive, restart Anki and run **Tools → JFZ Study Companion → Setup / initialize note types** once, then sync. The answer template reuses the animated word already on the note. Upgrading from 2.2.0 requires no TSV import, new fields or manual media copies.

For **2.2.0 contextual kanji**, back up and sync Desktop first. Install the archive below, restart and run **Setup / initialize note types** once to add the toggle styling. Then import the combined four-column JFZ Kanji update with [these mappings](../kanji/README.md#import-into-anki), run **JFZ Refresh** and sync. No vocabulary reimport or new fields are required for an existing 2.1.5 installation. Old kanji rows keep their original prompts until imported.

For **2.1.3 audio restoration**, install the archive, restart Anki and run **Tools → JFZ Study Companion → Setup / initialize note types** once. This restores the original vocabulary answer’s question-row layout, play-button position and answer autoplay after the 2.1.1/2.1.2 regressions. No TSV reimport is needed. The add-on does not change Audio fields, identities, scheduling or presets.

To replay the clip once with **R** while retaining audio on both sides, enable **Deck Options → Audio → Skip question when replaying answer** on the preset used by the vocabulary cards’ actual subdecks. Leave **Don’t play audio automatically** off. These are Anki’s native playback controls; the user applies them manually. See [Anki’s Audio options](https://docs.ankiweb.net/manual/deck-options#audio).

For **2.1.0 compound deconstructions**, back up your collection and sync Desktop to receive your latest mobile/web progress first. Install the archive below and restart Anki, then run **Tools → JFZ Study Companion → Setup / initialize note types** once. Setup appends the derived `StudyBack` field to `JFZ Vocab` and patches existing answer templates in place; it preserves note/card identities, scheduling, Audio and original source fields. The internal package ID remains `jfz_furigana`, so this upgrades the existing add-on.

Import the updated vocabulary TSV(s) using **Existing notes → Update**, **Match scope → Note type**, and the mappings below. Leave Audio and every add-on field unmapped. Display fields refresh automatically after import; **JFZ Refresh** can confirm the result. These are manual user steps; the repository scripts never open or modify your live profile.

The appended field changes the collection schema and **may require a one-time full sync**. After receiving all remote progress before Setup, choose **Upload to AnkiWeb** if prompted to publish the upgraded Desktop collection. Follow any subsequent download prompt on your other devices. No note/card recreation or scheduling reset is required.

## Install / upgrade

1. Sync Desktop first to receive your latest AnkiMobile/AnkiWeb progress.
2. Use **Tools → Add-ons → Install from file** with [`dist/jfz-study-companion.ankiaddon`](../dist/jfz-study-companion.ankiaddon), then restart Anki.
3. Run **Tools → JFZ Study Companion → Setup / initialize note types** once. The existing `JFZ Vocab` and `JFZ Kanji` note types are retained; new fields/templates are appended. Original notes, cards, scheduling, audio and SVG references remain intact. Existing `Japanese From Zero` and `Japanese From Zero Kanji` deck parents are renamed in place. If both an old and new parent already exist, Setup stops before changing anything: resolve that naming conflict first.
4. Sync. Schema changes can require a one-time full sync. After receiving all remote progress **before Setup**, choose **Upload to AnkiWeb** when prompted, then download on other devices if requested. No add-on is needed on mobile or AnkiWeb.

Setup creates these real parent decks with priority subdecks. Set your existing presets / parent daily limits yourself; Setup does not alter presets or daily limits.

| Parent | Unlock condition | Priority subdecks |
| --- | --- | --- |
| JFZ Vocab | Original cards | 10 High, 20 Medium, 30 Low |
| JFZ Vocab Reversed | Original vocabulary learned | Same as vocabulary |
| JFZ Kanji | Original cards | 05 Very High, 10 High, 20 Medium, 30 Low |
| JFZ Kanji Reversed | Original kanji learned | Same as individual kanji |
| JFZ Kanji Words | Vocabulary **and all its kanji** learned | Same as vocabulary |
| JFZ Kanji Words Reversed | Kanji Words card learned | Same as vocabulary |

Each direction has independent scheduling. The four vocabulary card types share one vocabulary note; the two individual-kanji types share one kanji note. Corrections and HyperTTS audio are therefore shared without copied notes. Existing original card deck assignments are retained; generated cards follow their source priority tags, including after corrections.

## Study / Refresh / sync

**Learned = reached Review once.** Review and Relearning cards initialize as learned; recorded review/relearning history also establishes previous graduation. The status is stored in synced note fields and stays learned through forgetting. Generated cards remain available and hidden furigana stays hidden through Relearning. A manual Undo can undo the associated review and add-on update together.

Use **JFZ Refresh** in the main toolbar or **Tools → JFZ Study Companion → Refresh study cards**. It updates progress, unlocks missing cards, refreshes derived displays and priority routing, and reports new-card counts per deck. Manual Refresh shows all six deck counts in a centered **Refresh complete** dialog that stays open until you press **OK**. Automatic refreshes notify only when the add-on changes notes or card routing; ordinary review scheduling updates stay silent. Repeating it creates no duplicates. It also runs automatically after relevant Desktop reviews, successful TSV imports, collection opening and sync completion.

After studying on AnkiMobile or AnkiWeb: **sync Desktop → Refresh (automatic after sync, or press the button) → sync again to upload generated cards and display updates**. Reload AnkiWeb afterward. The add-on never initiates a sync, and collection work runs in Anki's serialized background executor, outside active sync.

Only vocabulary containing kanji can create Kanji Words cards, including mixed forms such as 食べる. Words absent from vocabulary are never synthesized. Kana-only vocabulary can still create Vocab Reversed cards. Constituents come from original Front HTML, excluding ruby annotations. Shared compound ruby stays intact until all its kanji are learned.

Kanji Words presents kanji and kana as matching animated SVG cells, with stroke numbers and individual click-to-replay. Small kana retain the smaller shape supplied by KanjiVG. Transparent backgrounds and outlined strokes work in light/dark mode. Kanji Words Reversed keeps the question English-only. Its answer shows the same animated word immediately below the divider, followed by the audio button and printed Japanese with full furigana, then the original answer details. Missing media falls back to a character-sized text cell; retain the existing kanji media when migrating. Setup installs the bundled kana media.

Compound deconstructions are stored as a separate labeled section of the original vocabulary Back. All four vocabulary directions display the section **only on answers**. Its furigana follows permanently learned individual kanji: split ruby changes independently, while shared whole-word ruby remains until every constituent is learned. The original source stays fully annotated. Outside the section, display behavior is preserved except for the reversed layouts described below. Individual-kanji cards receive no deconstruction. The add-on never invents or translates the explanation; it only derives the display from the imported source.

Vocabulary-derived reverse questions contain only the source English Meaning, which stays above the answer divider. JFZ Vocab Reversed and JFZ Kanji Words Reversed display **Japanese: [play button] [original written word with full furigana]**, preserving alternative readings. Their managed `JFZReverseBack` and `JFZWordsReverseBack` details retain Deconstruction, Usage, Lesson, Priority and other sections with their existing furigana behavior, omitting only the separate Reading and duplicate Meaning rows; no pronunciation explanations are appended. Japanese audio plays on reversed answers only. On non-reversed Kanji Words answers, audio precedes the unchanged animated word; the question and English answer details remain unchanged. Original vocabulary answers retain fully annotated pronunciation, and the original vocabulary and kanji layouts retain Meaning.

Individual kanji answers show up to five contextual meanings selected during lesson processing. Tap any line with hidden furigana to reveal its full readings in place. Tap again to restore the progressive display. Multiple lines can be open at once. Each fresh review starts at the learned state. The original card keeps the English Dictionary below the examples. Kanji Reversed uses only Dictionary as its question, keeps it above the divider and shows the animation, examples, dictionary readings and metadata below. Both directions use the same source note and require no audio.

## TSV imports / maintenance

Continue importing only lesson TSVs into `JFZ Vocab` or `JFZ Kanji`, with **Existing notes → Update** and **Match scope → Note type**. Use the existing five-column vocabulary / four-column kanji mappings. Leave **Audio and all add-on fields unmapped**. The first field remains the original stable note identifier. Repository TSV destinations now use the renamed parents.

The add-on refreshes new/updated notes automatically after import. It always regenerates display data from original fields. Do not manually maintain the `JFZ*`, `StudyFront` or `StudyBack` fields. Existing source cards keep their deck placement when reimported; move them manually if their source priority changes. Derived cards are routed automatically.

Run `python3 anki-addon/build.py` from the repository root to rebuild the archive using the checked-in Python and kana SVG assets. Kana stroke data comes from official KanjiVG revision `610091ce618cf757ed1357a8954cd65283e015d6`; each SVG includes attribution and CC BY-SA 3.0 licensing, matching the existing kanji animation style.

Focused backend verification (macOS, Anki 26.09.5):

```sh
PYTHONPATH=/Applications/Anki.app/Contents/Resources/app_packages /opt/homebrew/bin/python3.13 -B anki-addon/verify.py
```

This uses a disposable collection and never opens your live profile.
Run `anki-addon/verify_trainer.py` in the same environment to check review selection, pairing and simulated upload failures.
