import json
from pathlib import Path

from gi.repository import GLib

from .integrations import models

STREAM_FIELDS = ("name", "title", "url", "info_hash", "file_index", "trackers", "filename",
                 "headers", "binge_group", "source_id", "source_name")
MAX_TITLES = 500


class PlaybackMemory:

    def __init__(self):
        self.path = Path(GLib.get_user_data_dir()) / "chelsea" / "playback.json"
        try:
            data = json.loads(self.path.read_text())
        except (FileNotFoundError, ValueError):
            data = {}
        self.streams = data.get("streams", {})
        self.tracks = data.get("tracks", {})

    def save(self):
        for remembered in (self.streams, self.tracks):
            while len(remembered) > MAX_TITLES:
                remembered.pop(next(iter(remembered)))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({"streams": self.streams, "tracks": self.tracks}))

    def remember_stream(self, meta_id: str, video_id: str, stream: models.Stream):
        saved = {name: stream.get_property(name) for name in STREAM_FIELDS}
        saved["video_id"] = video_id
        self.streams.pop(meta_id, None)
        self.streams[meta_id] = saved
        self.save()

    def last_stream(self, meta_id: str, video_id: str) -> models.Stream | None:
        saved = self.streams.get(meta_id)
        if saved is None or saved.get("video_id") != video_id:
            return None
        stream = models.Stream()
        stream.update_data(**{name: saved[name] for name in STREAM_FIELDS if name in saved})
        return stream

    def forget_stream(self, meta_id: str):
        if self.streams.pop(meta_id, None) is not None:
            self.save()

    def remember_track(self, meta_id: str, kind: str, language: str):
        choices = self.tracks.pop(meta_id, {})
        choices[kind] = language
        self.tracks[meta_id] = choices
        self.save()

    def track(self, meta_id: str, kind: str) -> str:
        return self.tracks.get(meta_id, {}).get(kind, "")
