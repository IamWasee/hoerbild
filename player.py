"""Kleiner Audio-Player (sounddevice) mit threadsicherer Position.

Der OutputStream läuft dauerhaft und liefert im Pausenzustand Stille;
play/pause schalten nur die Leseposition im Callback frei.
Mit fake=True (Testmodus ohne Audiogerät) wird die Position über die Uhr
fortgeschrieben.
"""
from __future__ import annotations

import threading
import time

import numpy as np


class Player:
    def __init__(self, data: np.ndarray, sr: int, fake: bool = False):
        data = np.asarray(data, dtype=np.float32)
        if data.ndim == 1:
            data = data[:, None]
        self.data = np.ascontiguousarray(data)
        self.sr = int(sr)
        self.frames = self.data.shape[0]
        self.channels = self.data.shape[1]
        self.duration = self.frames / self.sr if self.sr else 0.0
        self.volume = 1.0
        self.fake = fake
        self._lock = threading.Lock()
        self._pos = 0              # Frames (nur echter Modus)
        self._playing = False
        self._t0 = 0.0             # Fake-Modus: Uhrzeit bei Start
        self._base = 0.0           # Fake-Modus: Position bei Start
        self._stream = None
        if not fake:
            import sounddevice as sd  # Import-/Geräte-Fehler gehen an den Aufrufer
            self._stream = sd.OutputStream(samplerate=self.sr,
                                           channels=self.channels,
                                           dtype="float32",
                                           callback=self._callback)
            self._stream.start()

    # ------------------------------------------------------------ Callback
    def _callback(self, outdata, frames, _time, _status) -> None:
        with self._lock:
            if not self._playing:
                outdata.fill(0)
                return
            n = max(0, min(frames, self.frames - self._pos))
            if n:
                outdata[:n] = self.data[self._pos:self._pos + n] * self.volume
            if n < frames:
                outdata[n:] = 0
            self._pos += n
            if self._pos >= self.frames:
                self._playing = False

    # ------------------------------------------------------------ Steuerung
    @property
    def position(self) -> float:
        with self._lock:
            return self._position_locked()

    def _position_locked(self) -> float:
        if self.fake:
            if self._playing:
                p = self._base + (time.monotonic() - self._t0)
                if p >= self.duration:
                    self._base, self._playing, p = self.duration, False, self.duration
                return p
            return self._base
        return self._pos / self.sr

    @property
    def is_playing(self) -> bool:
        with self._lock:
            if self.fake:
                self._position_locked()
            return self._playing

    def set_volume(self, v: float) -> None:
        self.volume = float(min(1.0, max(0.0, v)))

    def play(self) -> None:
        with self._lock:
            if self._position_locked() >= self.duration - 0.01:
                self._pos, self._base = 0, 0.0
            if self.fake:
                self._base = self._position_locked()
            self._t0 = time.monotonic()
            self._playing = True

    def pause(self) -> None:
        with self._lock:
            if self.fake and self._playing:
                self._base = self._position_locked()
            self._playing = False

    def toggle(self) -> None:
        if self.is_playing:
            self.pause()
        else:
            self.play()

    def seek(self, seconds: float) -> None:
        s = min(max(0.0, float(seconds)), self.duration)
        with self._lock:
            self._pos = min(int(s * self.sr), self.frames)
            self._base = s
            self._t0 = time.monotonic()

    def stop(self) -> None:
        with self._lock:
            self._playing = False
            self._pos, self._base = 0, 0.0

    def close(self) -> None:
        with self._lock:
            self._playing = False
        if self._stream is not None:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:  # noqa: BLE001
                pass
            self._stream = None
