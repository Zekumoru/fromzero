# JFZ Study Companion for Anki Desktop

## Update an existing six-deck installation

If the six-deck add-on is already set up, install the new archive below over the existing installation and restart Anki. No Setup rerun, TSV reimport or full sync is needed for this update. The internal package ID remains `jfz_furigana` so Anki replaces the existing add-on instead of installing a second copy.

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

Kanji Words presents kanji and kana as matching animated SVG cells, with stroke numbers and individual click-to-replay. Small kana retain the smaller shape supplied by KanjiVG. Transparent backgrounds and outlined strokes work in light/dark mode. These animations appear only on the non-reversed Kanji Words direction; its reverse shows the written word, complete reading, audio and source details on the answer. Missing media falls back to a character-sized text cell; retain the existing kanji media when migrating. Setup installs the bundled kana media.

Reverse questions contain only the source English Meaning. Japanese answers appear at the top of the back with readings and other source details; Japanese audio plays on the answer only. Original vocabulary answers retain fully annotated pronunciation. Kanji answers retain access to **Original readings** when progressive furigana changes examples.

## TSV imports / maintenance

Continue importing only lesson TSVs into `JFZ Vocab` or `JFZ Kanji`, with **Existing notes → Update** and **Match scope → Note type**. Use the existing five-column vocabulary / four-column kanji mappings. Leave **Audio and all add-on fields unmapped**. The first field remains the original stable note identifier. Repository TSV destinations now use the renamed parents.

The add-on refreshes new/updated notes automatically after import. It always regenerates display data from original fields. Do not manually maintain the `JFZ*`, `StudyFront` or `StudyBack` fields. Existing source cards keep their deck placement when reimported; move them manually if their source priority changes. Derived cards are routed automatically.

Run `python3 anki-addon/build.py` from the repository root to rebuild the archive using the checked-in Python and kana SVG assets. Kana stroke data comes from official KanjiVG revision `610091ce618cf757ed1357a8954cd65283e015d6`; each SVG includes attribution and CC BY-SA 3.0 licensing, matching the existing kanji animation style.

Focused backend verification (macOS, Anki 26.09.4):

```sh
PYTHONPATH=/Applications/Anki.app/Contents/Resources/app_packages /opt/homebrew/bin/python3.13 -B anki-addon/verify.py
```

This uses a disposable collection and never opens your live profile.
