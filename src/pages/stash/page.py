from gi.repository import Adw, Gio, Gtk

from ...components import Grid


def newest_first(first, second, *args):
    return (first.added_at < second.added_at) - (first.added_at > second.added_at)


@Gtk.Template(resource_path='/io/github/riyaniii/Chelsea/pages/stash/page.ui')
class StashPage(Adw.Bin):
    __gtype_name__ = "ChelseaStashPage"

    stack = Gtk.Template.Child()
    grid = Gtk.Template.Child()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.jellyfin = Gio.Application.get_default().jellyfin
        self.model = Gtk.SortListModel(model=self.jellyfin.library, sorter=Gtk.CustomSorter.new(newest_first))
        self.jellyfin.connect("notify::serverStarting", lambda *args: self.update_state())
        self.grid.bind_model(self.model, get_meta=lambda item: item.meta)
        self.model.connect("items-changed", lambda *args: self.update_state())
        self.update_state()

    def update_state(self):
        if self.model.get_n_items():
            self.stack.set_visible_child_name("grid")
        elif self.jellyfin.serverStarting:
            self.stack.set_visible_child_name("starting")
        else:
            self.stack.set_visible_child_name("empty")
