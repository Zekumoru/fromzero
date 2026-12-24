"""Anki Desktop hooks and menu for JFZ Study Companion."""

import aqt
from aqt import gui_hooks
from aqt.import_export.import_dialog import CsvArgs, ImportDialog
from aqt.operations import CollectionOp
from aqt.qt import qconnect
from aqt.utils import showInfo, showWarning, tooltip

from .desktop import DesktopLink
from .collection import KANJI_MODEL, VOCAB_MODEL, RefreshResult, refresh, setup_and_refresh


class StudyCompanionAddon:
    def __init__(self, window):
        self.window = window
        self.syncing = False
        self.closing = False
        self.running = False
        self.scheduled = False
        self.pending = False
        self.setup_pending = False
        self.manual_pending = False
        self.undo_step = 0

        menu = window.form.menuTools.addMenu("JFZ Study Companion")
        setup = menu.addAction("Setup / initialize note types")
        rebuild = menu.addAction("Refresh study cards")
        qconnect(setup.triggered, lambda: self.request(setup=True, manual=True))
        qconnect(rebuild.triggered, lambda: self.request(manual=True))

        self.desktop = DesktopLink(window, menu)

        gui_hooks.top_toolbar_did_init_links.append(self.toolbar_links)
        gui_hooks.collection_did_load.append(self.collection_loaded)
        gui_hooks.profile_will_close.append(self.profile_closing)
        gui_hooks.sync_will_start.append(self.sync_started)
        gui_hooks.sync_did_finish.append(self.sync_finished)
        gui_hooks.reviewer_did_answer_card.append(self.card_answered)
        gui_hooks.operation_did_execute.append(self.operation_finished)

    def toolbar_links(self, links, toolbar):
        links.append(toolbar.create_link(
            "jfz-study-companion-refresh", "JFZ Refresh", lambda: self.request(manual=True),
            tip="Refresh JFZ Study Companion progress, generated cards, and furigana",
        ))

    def collection_loaded(self, _col):
        self.desktop.closing = False
        self.closing = False
        self.request()

    def profile_closing(self):
        self.desktop.closing = True
        self.closing = True
        self.pending = self.setup_pending = self.manual_pending = False
        self.undo_step = 0

    def sync_started(self):
        self.syncing = True
        self.undo_step = 0

    def sync_finished(self):
        self.syncing = False
        self.request()
        self.desktop.run(closing=self.closing)

    def card_answered(self, _reviewer, card, _ease):
        if not self.syncing and card.note_type()["name"] in (KANJI_MODEL, VOCAB_MODEL):
            self.request(undoable=True)

    def operation_finished(self, changes, initiator):
        if initiator is self:
            return
        # TSV imports through Anki's import screen emit this hook after commit.
        # The note flag also covers imports whose window is no longer focused.
        text_import = isinstance(initiator, ImportDialog) and isinstance(initiator.args, CsvArgs)
        if changes.note or changes.card or changes.notetype or changes.deck or text_import:
            self.request(undoable=changes.note)

    def request(self, *, setup=False, manual=False, undoable=False):
        if self.closing or not self.window.col:
            return
        self.pending = True
        self.setup_pending |= setup
        self.manual_pending |= manual
        if undoable and not self.syncing:
            self.undo_step = self.window.col.undo_status().last_step
        self.schedule()

    def schedule(self):
        if self.pending and not (self.closing or self.syncing or self.running or self.scheduled):
            self.scheduled = True
            # Let the reviewer advance and startup sync begin before starting work.
            self.window.progress.single_shot(0, self.run, requires_collection=False)

    def run(self):
        self.scheduled = False
        collection = self.window.col
        if not collection or not self.pending or self.closing or self.syncing or self.running:
            return
        setup, manual, undo_step = self.setup_pending, self.manual_pending, self.undo_step
        self.pending = self.setup_pending = self.manual_pending = False
        self.undo_step = 0
        self.running = True
        deferred = RefreshResult()

        def work(col):
            if col is not collection or self.closing or self.syncing:
                return deferred
            return setup_and_refresh(col) if setup else refresh(col, undo_step)

        def finished(result):
            self.running = False
            if self.window.col is collection and not self.closing:
                if result is deferred:
                    self.request(setup=setup, manual=manual)
                elif manual and not result.ready:
                    showWarning(
                        "Run Tools → JFZ Study Companion → Setup / initialize note types first.",
                        parent=self.window,
                    )
                elif manual:
                    changed = result.updated or result.changes.notetype or result.changes.card
                    summary = "Refresh complete\n\nNew cards:\n" + "\n".join(
                        f"{deck}: {count}" for deck, count in result.generated.items()
                    )
                    summary += ("\n\nSync to upload changes to AnkiWeb." if changed
                                else "\n\nEverything is up to date.")
                    showInfo(summary, title="Refresh complete", parent=self.window,
                             textFormat="plain")
                elif result.updated or result.changes.notetype or result.changes.card:
                    tooltip("JFZ updated. Sync to upload changes.",
                            period=5500, parent=self.window)
            self.schedule()

        def failed(error):
            self.running = False
            showWarning(f"JFZ Study Companion could not update the cards.\n\n{error}", parent=self.window)
            self.schedule()

        # CollectionOp shares the serialized collection executor with Anki sync.
        operation = CollectionOp(parent=self.window, op=work)
        operation.success(finished).failure(failed).run_in_background(initiator=self)


if aqt.mw is not None:
    _addon = StudyCompanionAddon(aqt.mw)
