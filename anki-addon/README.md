# JFZ Furigana for Anki Desktop

## Install and set up

1. In Anki Desktop 26.09.4 or later, open the profile with your JFZ decks. Sync first if you have progress on AnkiWeb.
2. Choose **Tools → Add-ons → Install from file**, select [`dist/jfz-furigana.ankiaddon`](../dist/jfz-furigana.ankiaddon), and restart Anki.
3. Choose **Tools → JFZ Furigana → Setup / initialize note types**. This adds `StudyFront` and `StudyBack` to the existing JFZ note types, updates the templates and initializes the display fields. Existing card IDs and scheduling are preserved.
4. Sync again. Adding fields changes Anki’s collection schema and can prompt a one-time full sync. If prompted, choose **Upload to AnkiWeb** after confirming that Desktop already has your latest review progress.

## Study and sync

Furigana disappears for kanji in Review and returns while they are in Relearning. Shared furigana stays visible until every kanji in the ruby is learned. The vocabulary answer shows its full original pronunciation. Open **Original readings** on a kanji answer to see its full furigana when a reading example has changed.

On Desktop, reviews update the display fields automatically. After studying on AnkiWeb, sync to Desktop. If Anki displays **JFZ furigana updated**, sync once more to upload the display changes, then reload AnkiWeb.

## Import and maintain

Import the existing TSVs using their usual mappings. Leave `StudyFront`, `StudyBack`, and any `Audio` field unmapped. To update existing notes, use **Existing notes → Update**. After each import, the add-on refreshes new and updated notes from the original fields. **Tools → JFZ Furigana → Rebuild furigana from current kanji progress** is also available for a manual refresh.

From the repository root, run `python3 anki-addon/build.py` to rebuild `dist/jfz-furigana.ankiaddon`.
