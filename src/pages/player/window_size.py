from math import sqrt

from gi.repository import Adw, Gdk

RESIZE_MS = 500
SMALL_SIZE_CHANGE = 10


def can_resize(window) -> bool:
    surface = window.get_surface()
    if surface is None or window.is_maximized() or window.is_fullscreen():
        return False
    return not surface.get_state() & Gdk.ToplevelState.TILED


def video_shaped_size(window, video_width: int, video_height: int) -> tuple:
    width, height = window.get_default_size()
    ratio = video_width / video_height
    new_width = sqrt(width * height * ratio)
    return round(new_width), round(new_width / ratio)


def animate_window_size(window, width: int, height: int) -> list:
    if not can_resize(window):
        return []
    start_width, start_height = window.get_default_size()
    if abs(start_width - width) < SMALL_SIZE_CHANGE and abs(start_height - height) < SMALL_SIZE_CHANGE:
        return []
    animations = []
    for name, start, end in (("default-width", start_width, width), ("default-height", start_height, height)):
        target = Adw.PropertyAnimationTarget.new(window, name)
        animation = Adw.TimedAnimation.new(window, start, end, RESIZE_MS, target)
        animation.set_easing(Adw.Easing.EASE_OUT_EXPO)
        animation.play()
        animations.append(animation)
    return animations
