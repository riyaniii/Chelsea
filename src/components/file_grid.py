from gi.repository import Adw, Gio, GObject, Gtk, Pango

ICON_SIZE = 96
CELL_WIDTH = 120


def file_icon(name: str, is_folder: bool = False) -> Gio.Icon:
    if is_folder:
        return Gio.ThemedIcon.new("folder")
    content_type, uncertain = Gio.content_type_guess(name, None)
    return Gio.content_type_get_icon(content_type)


class FileCell(Gtk.Box):
    __gtype_name__ = "ChelseaFileCell"

    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6, valign=Gtk.Align.START,
                         width_request=CELL_WIDTH, css_classes=["file-cell"])

        self.icon = Gtk.Image(pixel_size=ICON_SIZE, css_classes=["file-icon"])
        self.name = Gtk.Label(wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR, lines=3,
                              ellipsize=Pango.EllipsizeMode.MIDDLE, justify=Gtk.Justification.CENTER,
                              width_chars=12, max_width_chars=12)
        for widget in (self.icon, self.name):
            self.append(widget)

    def show_file(self, name: str, icon: Gio.Icon):
        self.name.set_label(name)
        self.set_tooltip_text(name)
        self.icon.set_from_gicon(icon)


@Gtk.Template(resource_path='/io/github/riyaniii/Chelsea/components/file_grid.ui')
class FileGrid(Adw.Bin):
    __gtype_name__ = "ChelseaFileGrid"

    grid = Gtk.Template.Child()

    __gsignals__ = {
        "activated": (GObject.SignalFlags.RUN_FIRST, None, (object,)),
    }

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind_cell = None
        self.selection = None
        factory = Gtk.SignalListItemFactory()
        factory.connect("setup", lambda factory, list_item: list_item.set_child(FileCell()))
        factory.connect("bind", self.on_bind)
        self.grid.set_factory(factory)

    def set_files(self, model: Gio.ListModel, bind_cell):
        self.bind_cell = bind_cell
        self.selection = Gtk.MultiSelection(model=model)
        self.grid.set_model(self.selection)

    def on_bind(self, factory, list_item):
        cell = list_item.get_child()
        self.bind_cell(cell, list_item.get_item())

    @Gtk.Template.Callback()
    def on_activate(self, grid, position):
        self.emit("activated", self.selection.get_item(position))
