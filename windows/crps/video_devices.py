"""Optional Windows DirectShow / virtual-camera video source via local FFmpeg.

This reads an already-exposed Windows video device, not the PS5 Remote Play
protocol. It can accept a virtual camera supplied by another authorized
capture application, or an ordinary local camera. No device is included or
required by default. Inputs are local; no web, accounts or stream forwarding.
"""
from __future__ import annotations

from pathlib import Path
import os
import re
import shutil
import subprocess
import threading
import queue
import time

from .capture import CaptureRegion


class RawRgbStream:
    """Bounded asynchronous FFmpeg pipe reader with a real frame timeout.

    On Windows, an anonymous subprocess pipe cannot be safely polled with
    select(). A dedicated daemon drains it; the capture thread waits on a
    single most-recent-frame slot. Slow OCR never creates an unbounded queue.
    """
    def __init__(self, command: list[str], width: int, height: int,
                 popen=subprocess.Popen, frame_timeout_s: float = 2.5,
                 max_frame_age_s: float = 0.9):
        if width <= 0 or height <= 0 or width * height * 3 > 40_000_000:
            raise ValueError("Invalid stream dimensions")
        if not command or any(not isinstance(arg, str) or '\x00' in arg for arg in command):
            raise ValueError("Invalid ffmpeg command")
        if not 0.1 <= frame_timeout_s <= 30.0:
            raise ValueError("Invalid video frame timeout")
        if not 0.1 <= max_frame_age_s <= 10.0:
            raise ValueError("Invalid maximum frame age")
        self.width, self.height = width, height
        self.frame_bytes = width * height * 3
        self.frame_timeout_s = frame_timeout_s
        self.max_frame_age_s = max_frame_age_s
        self._closed = threading.Event()
        self._frames: queue.Queue = queue.Queue(maxsize=1)
        self._terminal: Exception | None = None
        self._terminated = threading.Event()
        self._process = popen(command, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self._worker = threading.Thread(target=self._pump, name='crps-ffmpeg-pipe', daemon=True)
        self._worker.start()

    def _offer(self, item):
        # Preserve only the freshest frame when OCR is slower than video.
        try:
            self._frames.put_nowait(item)
        except queue.Full:
            try: self._frames.get_nowait()
            except queue.Empty: pass
            try: self._frames.put_nowait(item)
            except queue.Full: pass

    def _pump(self):
        try:
            while not self._closed.is_set():
                raw = bytearray()
                while len(raw) < self.frame_bytes and not self._closed.is_set():
                    part = self._process.stdout.read(self.frame_bytes - len(raw))
                    if not part:
                        raise RuntimeError('FFmpeg video source ended or disconnected')
                    raw.extend(part)
                if not self._closed.is_set() and len(raw) == self.frame_bytes:
                    # The time is measured when the *entire* frame arrived,
                    # not when the OCR thread eventually reads it. Otherwise
                    # a stalled Windows capture source can relabel old pixels
                    # as fresh dialogue and send an expired subtitle to TV.
                    self._offer((bytes(raw), time.monotonic()))
        except (OSError, RuntimeError, ValueError) as exc:
            if not self._closed.is_set():
                self._terminal = exc
        finally:
            self._terminated.set()

    def read(self):
        from PIL import Image
        if self._closed.is_set():
            raise RuntimeError('Video source closed')
        # Preserve the last complete frame even when FFmpeg exits immediately
        # afterwards. Reading on a fixed short timeout also detects EOF quickly
        # instead of waiting the full frame timeout after a process crash.
        deadline = time.monotonic() + self.frame_timeout_s
        while True:
            if self._closed.is_set(): raise RuntimeError('Video source closed')
            try:
                item, arrived = self._frames.get(timeout=min(.05, max(.001, deadline - time.monotonic())))
                if self._closed.is_set(): raise RuntimeError('Video source closed')
                if time.monotonic() - arrived > self.max_frame_age_s:
                    # Wait for a *new* complete frame until the existing
                    # bounded timeout. If FFmpeg has exited, the terminal
                    # exception is handled below. Never OCR stale pixels.
                    continue
                return Image.frombytes('RGB', (self.width, self.height), item)
            except queue.Empty:
                if self._terminated.is_set():
                    raise RuntimeError(str(self._terminal or 'FFmpeg video source ended'))
                if time.monotonic() >= deadline:
                    raise RuntimeError('FFmpeg video frame timeout; restart device')

    def close(self):
        if self._closed.is_set(): return
        self._closed.set()
        # Kill blocked pipe BEFORE waiting for the pump thread. Never wait on
        # the queue or a read lock held by the capture loop.
        try:
            if self._process.poll() is None:
                self._process.terminate()
                try: self._process.wait(timeout=1.5)
                except subprocess.TimeoutExpired:
                    self._process.kill()
                    self._process.wait(timeout=1.5)
        finally:
            try: self._process.stdout.close()
            except OSError: pass
            self._worker.join(timeout=0.7)


class FFmpegDirectShowSource:
    """Windows FFmpeg DShow local frame source; ROI relative to device frame."""
    def __init__(self, device_name: str, fps: float = 6.0,
                 executable: str = 'ffmpeg', popen=subprocess.Popen,
                 platform: str | None = None):
        if not device_name or len(device_name) > 200 or '\x00' in device_name:
            raise ValueError("Video aygıtının adı gerekli (en fazla 200 karakter)")
        if not 1 <= fps <= 20:
            raise ValueError("Video kaynak FPS 1..20 olmalı")
        self.device_name = device_name
        self.fps = fps
        self.executable = executable
        self.popen = popen
        self.platform = platform or os.name
        self._reader = None
        self._region = None
        self._closed = False
        self.reconnects = 0

    def command(self, region: CaptureRegion):
        # FFmpeg itself crops the region, lowering Python memory and OCR work.
        # YUV420p frame coordinates are otherwise rounded to chroma alignment;
        # exact=1 is essential for odd-size/odd-origin caption regions, since
        # RawRgbStream expects precisely width*height*3 bytes per frame.
        crop = f'crop={region.width}:{region.height}:{region.left}:{region.top}:exact=1,fps={self.fps:g}'
        return [self.executable,'-hide_banner','-loglevel','error','-nostdin',
                '-f','dshow','-i','video='+self.device_name,
                '-vf',crop,'-pix_fmt','rgb24','-f','rawvideo','pipe:1']

    def grab(self, region: CaptureRegion):
        if self.platform != 'nt':
            raise RuntimeError('DirectShow video kaynağı yalnız Windows üzerinde desteklenir')
        if self._closed: raise RuntimeError('Video source closed')
        if region.left < 0 or region.top < 0:
            raise ValueError('Video aygıtı OCR koordinatları negatif olamaz')
        if self._reader is None:
            from .runtime import bundled_executable
            selected = bundled_executable('ffmpeg') if self.executable == 'ffmpeg' else shutil.which(self.executable)
            if not selected:
                raise RuntimeError('FFmpeg bulunamadı; Windows PATH üzerinde veya uygulama paketinde olmalı')
            self.executable = selected
            self._reader = RawRgbStream(self.command(region),region.width,region.height,popen=self.popen)
            self._region = region
        elif region != self._region:
            raise ValueError('Video region cannot change without restarting the source')
        return self._reader.read()

    def reopen(self):
        """Discard the failed subprocess; the next grab starts a fresh one.

        Called by OcrMonitor only after a real read/start failure. Keep this
        separate from close(), which means the user explicitly stopped OCR.
        """
        if self._closed: raise RuntimeError('Video source explicitly closed')
        old = self._reader
        self._reader = None
        self._region = None
        if old is not None: old.close()
        self.reconnects += 1

    def close(self):
        self._closed = True
        if self._reader:
            self._reader.close()
            self._reader = None


def list_directshow_video_devices(executable='ffmpeg', platform: str | None = None):
    """Enumerate local DirectShow names without touching any video frames."""
    if (platform or os.name) != 'nt':
        raise RuntimeError('DirectShow only works on Windows')
    if executable == 'ffmpeg':
        from .runtime import bundled_executable
        executable = bundled_executable('ffmpeg') or executable
    command = [executable,'-hide_banner','-list_devices','true','-f','dshow','-i','dummy']
    try:
        run = subprocess.run(command,capture_output=True,text=True,timeout=8,errors='replace')
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError('FFmpeg aygıt listesi alınamadı: '+str(exc)[:150]) from exc
    devices=[]
    in_video=False
    for line in run.stderr.splitlines():
        if 'DirectShow video devices' in line:
            in_video=True
            continue
        if 'DirectShow audio devices' in line:
            in_video=False
        if in_video:
            match=re.search(r'"([^"\r\n]{1,200})"',line)
            if match and not line.strip().endswith('(Alternative name)'):
                value=match.group(1)
                if value not in devices: devices.append(value)
    return devices
