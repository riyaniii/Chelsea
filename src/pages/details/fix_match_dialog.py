import asyncio
from gettext import gettext as _

from gi.repository import Adw, Gio, GLib, Gtk

from ...integrations import models


@Gtk.Template(resource_path='/io/github/riyaniii/Chelsea/pages/details/fix_match_dialog.ui')
class FixMatchDialog(Adw.Dialog):
    __gtype_name__ = "ChelseaFixMatchDialog"

    name_entry = Gtk.Template.Child()
    year_entry = Gtk.Template.Child()
    stack = Gtk.Template.Child()
    results = Gtk.Template.Child()

    def __init__(self, meta: models.Meta, **kwargs):
        super().__init__(**kwargs)
        self.meta = meta
        self.jellyfin = Gio.Application.get_default().jellyfin
        self.matches = []
        self.task = None
        self.name_entry.set_text(meta.name)
        self.year_entry.set_text(meta.release_info[:4])
        self.search()

    def search(self):
        if self.task:
            self.task.cancel()
        self.stack.set_visible_child_name("loading")
        self.task = asyncio.create_task(self.load_matches())

    async def load_matches(self):
        name = self.name_entry.get_text().strip()
        year = self.year_entry.get_text().strip()
        try:
            self.matches = await self.jellyfin.searchMatches(self.meta, name, year)
        except Exception as error:
            print(f"fix match: {error}")
            self.matches = []
        self.results.remove_all()
        for match in self.matches:
            title = match.get("Name") or ""
            if match.get("ProductionYear"):
                title = f"{title} ({match['ProductionYear']})"
            row = Adw.ActionRow(title=GLib.markup_escape_text(title), activatable=True,
                                subtitle=GLib.markup_escape_text(match.get("Overview") or ""),
                                subtitle_lines=2)
            self.results.append(row)
        self.stack.set_visible_child_name("results" if self.matches else "empty")

    @Gtk.Template.Callback()
    def on_search(self, *args):
        self.search()

    @Gtk.Template.Callback()
    def on_result_activated(self, listbox, row):
        match = self.matches[row.get_index()]
        app = Gio.Application.get_default()
        app.activate_action("show_toast", GLib.Variant("s", _("Updating {}").format(match.get("Name") or "")))
        self.jellyfin.runInBackground(self.jellyfin.applyMatch(self.meta, match))
        self.close()
