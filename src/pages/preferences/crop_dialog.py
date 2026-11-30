import math

import cairo
import gi

gi.require_foreign("cairo")
from gi.repository import Adw, Gdk, GdkPixbuf, GObject, Graphene, Gtk

PICTURE_SIZE = 512
START_SHARE = 0.8
MIN_SELECTION = 48
DIM_ALPHA = 0.4
CORNER_WIDTH = 4
CORNER_LENGTH = 15
CORNER_GRAB = 24
CORNERS = {
    "top-left": (-1, -1),
    "top-right": (1, -1),
    "bottom-left": (-1, 1),
    "bottom-right": (1, 1),
}
CURSORS = {
    "top-left": "nw-resize",
    "top-right": "ne-resize",
    "bottom-left": "sw-resize",
    "bottom-right": "se-resize",
    "inside": "move",
}


def load_pixbuf(path: str) -> GdkPixbuf.Pixbuf:
    texture = Gdk.Texture.new_from_filename(path)
    downloader = Gdk.TextureDownloader.new(texture)
    downloader.set_format(Gdk.MemoryFormat.R8G8B8A8)
    pixels, stride = downloader.download_bytes()
    return GdkPixbuf.Pixbuf.new_from_bytes(pixels, GdkPixbuf.Colorspace.RGB, True, 8,
                                           texture.get_width(), texture.get_height(), stride)


class CropArea(Gtk.Widget):
    __gtype_name__ = "ChelseaCropArea"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.pixbuf = None
        self.texture = None
        self.selection = (0, 0, 0)
        self.drag_start = None
        self.region = ""
        drag = Gtk.GestureDrag()
        drag.connect("drag-begin", self.on_drag_begin)
        drag.connect("drag-update", self.on_drag_update)
        drag.connect("drag-end", self.on_drag_end)
        self.add_controller(drag)
        motion = Gtk.EventControllerMotion()
        motion.connect("motion", self.on_motion)
        self.add_controller(motion)

    def set_image(self, pixbuf: GdkPixbuf.Pixbuf):
        self.pixbuf = pixbuf
        self.texture = Gdk.Texture.new_for_pixbuf(pixbuf)
        size = min(pixbuf.get_width(), pixbuf.get_height()) * START_SHARE
        self.selection = ((pixbuf.get_width() - size) / 2, (pixbuf.get_height() - size) / 2, size)
        self.queue_draw()

    def image_rect(self) -> tuple:
        scale = min(self.get_width() / self.pixbuf.get_width(), self.get_height() / self.pixbuf.get_height())
        width = self.pixbuf.get_width() * scale
        height = self.pixbuf.get_height() * scale
        return (self.get_width() - width) / 2, (self.get_height() - height) / 2, scale

    def selection_on_screen(self) -> tuple:
        left, top, scale = self.image_rect()
        x, y, size = self.selection
        return left + x * scale, top + y * scale, size * scale

    def do_snapshot(self, snapshot):
        if self.pixbuf is None:
            return
        left, top, scale = self.image_rect()
        width = self.pixbuf.get_width() * scale
        height = self.pixbuf.get_height() * scale
        snapshot.append_texture(self.texture, Graphene.Rect().init(left, top, width, height))

        context = snapshot.append_cairo(Graphene.Rect().init(left, top, width, height))
        x, y, size = self.selection_on_screen()
        context.rectangle(left, top, width, height)
        context.arc(x + size / 2, y + size / 2, size / 2, 0, 2 * math.pi)
        context.set_fill_rule(cairo.FillRule.EVEN_ODD)
        context.set_source_rgba(0, 0, 0, DIM_ALPHA)
        context.fill()

        context.set_source_rgb(1, 1, 1)
        context.set_line_width(CORNER_WIDTH)
        inset = CORNER_WIDTH / 2
        for corner_x, corner_y in CORNERS.values():
            point_x = x + inset if corner_x < 0 else x + size - inset
            point_y = y + inset if corner_y < 0 else y + size - inset
            context.move_to(point_x, point_y - corner_y * CORNER_LENGTH)
            context.line_to(point_x, point_y)
            context.line_to(point_x - corner_x * CORNER_LENGTH, point_y)
        context.stroke()

    def region_at(self, pointer_x: float, pointer_y: float) -> str:
        x, y, size = self.selection_on_screen()
        for name, (corner_x, corner_y) in CORNERS.items():
            point_x = x if corner_x < 0 else x + size
            point_y = y if corner_y < 0 else y + size
            if abs(pointer_x - point_x) < CORNER_GRAB and abs(pointer_y - point_y) < CORNER_GRAB:
                return name
        if x <= pointer_x <= x + size and y <= pointer_y <= y + size:
            return "inside"
        return ""

    def on_motion(self, controller, pointer_x: float, pointer_y: float):
        if self.pixbuf is not None and self.drag_start is None:
            self.set_cursor_from_name(CURSORS.get(self.region_at(pointer_x, pointer_y)))

    def on_drag_begin(self, gesture, start_x: float, start_y: float):
        if self.pixbuf is None:
            return
        self.region = self.region_at(start_x, start_y)
        self.drag_start = self.selection

    def on_drag_update(self, gesture, offset_x: float, offset_y: float):
        if self.pixbuf is None or self.drag_start is None or not self.region:
            return
        left, top, scale = self.image_rect()
        x, y, size = self.drag_start
        image_width, image_height = self.pixbuf.get_width(), self.pixbuf.get_height()
        if self.region == "inside":
            x = max(0, min(x + offset_x / scale, image_width - size))
            y = max(0, min(y + offset_y / scale, image_height - size))
            self.selection = (x, y, size)
        else:
            corner_x, corner_y = CORNERS[self.region]
            anchor_x = x + size if corner_x < 0 else x
            anchor_y = y + size if corner_y < 0 else y
            room_x = anchor_x if corner_x < 0 else image_width - anchor_x
            room_y = anchor_y if corner_y < 0 else image_height - anchor_y
            grow = max(offset_x * corner_x, offset_y * corner_y) / scale
            size = max(MIN_SELECTION, min(size + grow, room_x, room_y))
            x = anchor_x - size if corner_x < 0 else anchor_x
            y = anchor_y - size if corner_y < 0 else anchor_y
            self.selection = (x, y, size)
        self.queue_draw()

    def on_drag_end(self, gesture, offset_x: float, offset_y: float):
        self.drag_start = None

    def save_crop(self, path: str):
        x, y, size = (round(value) for value in self.selection)
        cropped = self.pixbuf.new_subpixbuf(x, y, size, size)
        scaled = cropped.scale_simple(PICTURE_SIZE, PICTURE_SIZE, GdkPixbuf.InterpType.BILINEAR)
        Gdk.Texture.new_for_pixbuf(scaled).save_to_png(path)


@Gtk.Template(resource_path='/io/github/riyaniii/Chelsea/pages/preferences/crop_dialog.ui')
class CropDialog(Adw.Dialog):
    __gtype_name__ = "ChelseaCropDialog"

    crop_area = Gtk.Template.Child()

    __gsignals__ = {
        "cropped": (GObject.SignalFlags.RUN_FIRST, None, ()),
    }

    def __init__(self, image_path: str, save_path: str, **kwargs):
        super().__init__(**kwargs)
        self.save_path = save_path
        self.crop_area.set_image(load_pixbuf(image_path))

    @Gtk.Template.Callback()
    def on_cancel_clicked(self, button):
        self.close()

    @Gtk.Template.Callback()
    def on_select_clicked(self, button):
        self.crop_area.save_crop(self.save_path)
        self.close()
        self.emit("cropped")
