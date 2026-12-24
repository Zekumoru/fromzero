"""Opt-in desktop integration for the private trainer, scoped to one Anki profile."""
import sys

from aqt.operations import QueryOp
from aqt.qt import QApplication, qconnect
from aqt.utils import askUser, getText, openLink, showInfo, showWarning, tooltip

from .keychain import keychain
from .trainer import SITE, TrainerError, account, events, open_code, pairing_request, upload

ENABLED = "jfz_trainer_account"


class DesktopLink:
    def __init__(self, window, menu):
        self.window = window
        self.busy = False
        self.pending = False
        self.closing = False
        if sys.platform == "darwin":
            menu.addSeparator()
            for title, action in (("Connect JFZ Kanji", self.connect),
                                  ("Upload kanji reviews now", self.manual),
                                  ("Disconnect JFZ Kanji", self.disconnect)):
                qconnect(menu.addAction(title).triggered, lambda checked=False, fn=action: fn())

    def identity(self):
        pm = self.window.pm
        if sys.platform == "darwin" and pm.profile and self.window.col:
            current = account(pm.profileFolder())
            if pm.profile.get(ENABLED) == current:
                return current
        return None

    def connect(self):
        if self.busy or not self.window.col:
            return tooltip("Wait for the current operation to finish.")
        if not askUser("Send forward JFZ Kanji review times, characters, grades, review types and current intervals "
                       "to your private JFZ Kanji site after Desktop sync?\n\n"
                       "The pairing request will be copied to the clipboard. "
                       "Paste it into the site, then copy the encrypted code back here.",
                       parent=self.window):
            return
        try:
            private, request = pairing_request()
        except Exception:
            return showWarning("Could not start pairing with the Mac’s OpenSSL tool.")
        QApplication.clipboard().setText(request)
        openLink(SITE + "/?connect=anki")
        code, ok = getText("Paste the encrypted code from JFZ Kanji.\n"
                           "If needed, click your avatar → Anki Desktop on the site.",
                           parent=self.window, title="Connect JFZ Kanji")
        if not ok:
            return
        pm = self.window.pm
        user = account(pm.profileFolder())
        try:
            keychain(user, "write", open_code(private, code))
        except TrainerError as exc:
            return showWarning(str(exc))
        except Exception:
            return showWarning("Could not save access in macOS Keychain. Unlock it and try again.")
        pm.profile[ENABLED] = user
        pm.save()
        self.manual()

    def disconnect(self):
        user = self.identity()
        if not user:
            return tooltip("This profile is not connected.")
        if not askUser("Stop future uploads and remove this profile’s Keychain entry?", parent=self.window):
            return
        self.window.pm.profile.pop(ENABLED, None)
        self.window.pm.save()
        self.pending = False
        try:
            keychain(user, "delete")
        except Exception:
            return showWarning("Uploads stopped. Remove the JFZ Study Companion entry in Keychain Access.")
        showInfo("Uploads stopped. You can also revoke access in the site’s Anki Desktop menu.")

    def manual(self):
        if not self.identity():
            return showInfo("Choose Tools → JFZ Study Companion → Connect JFZ Kanji first.")
        self.run(manual=True)

    def run(self, manual=False, closing=False):
        user = self.identity()
        if not user:
            return
        window, collection = self.window, self.window.col
        if self.busy and not closing:
            self.pending = True
            if manual:
                tooltip("JFZ upload queued.")
            return

        def send(rows):
            try:
                token = keychain(user)
            except Exception:
                raise TrainerError("Check macOS Keychain or reconnect JFZ Kanji.") from None
            return upload(rows, token)

        if closing:
            # Anki immediately unloads the collection after the close-sync hook.
            # Capture just the read-only rows now. Never hold a live collection
            # in the network operation or open a dialog while quitting.
            try:
                rows = events(collection)
                window.taskman.run_in_background(lambda: send(rows), uses_collection=False)
            except Exception:
                pass  # The next open-sync reconciles the complete history.
            return

        self.busy = True

        def done(message, warning=False):
            self.busy = False
            if window.col is not collection or self.identity() != user or self.closing:
                self.pending = False
                return
            if manual:
                (showWarning if warning else showInfo)(message, parent=window)
            elif warning:
                tooltip(message, period=6500, parent=window)
            if self.pending:
                self.pending = False
                self.run()

        def failed(error):
            done(str(error) if isinstance(error, TrainerError) else
                 "JFZ upload failed. The next sync will retry.", True)

        def captured(rows):
            if collection is not window.col or self.identity() != user or self.closing:
                return done("Upload canceled.")
            if not rows:
                return done("No forward JFZ Kanji reviews yet.")

            def success(result):
                added, missing = result
                message = f"JFZ Kanji synced. {added} new reviews added."
                if missing:
                    message += f" {missing} kanji need to be added to the site’s library."
                done(message, bool(missing))

            QueryOp(parent=window, op=lambda _: send(rows), success=success).without_collection().failure(
                failed).run_in_background()

        def capture(col):
            if col is not collection or self.closing:
                return []
            return events(col)

        QueryOp(parent=window, op=capture, success=captured).failure(failed).run_in_background()
