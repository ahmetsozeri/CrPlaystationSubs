"""Freshness-aware real-time caption engine; never display a superseded translation."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import threading
import time
from typing import Callable

from .contracts import SourceLine, TvEvent, normalized, key_for, new_session, now_epoch_ms, MAX_SOURCE_CHARACTERS
from .translation import Translator, TranslationUnavailable
from .memory import TranslationMemory

# Normal live OCR-to-TV acceptance budget; diagnostic paths must not relax it.
DEFAULT_MAX_AGE_MS = 1600

@dataclass(frozen=True)
class EngineStats:
    source_count: int = 0
    shown: int = 0
    superseded: int = 0
    unavailable: int = 0
    expired: int = 0
    duplicates: int = 0
    average_latency_ms: int = 0
    p95_latency_ms: int = 0
    instant_shown: int = 0
    oversized: int = 0

class CaptionEngine:
    def __init__(self, translator: Translator, memory: TranslationMemory,
                 publish: Callable[[TvEvent], None],
                 max_age_ms: int = DEFAULT_MAX_AGE_MS, hold_ms: int = 2300, game: str = "default",
                 clock: Callable[[], float] = time.monotonic,
                 on_status: Callable[[str], None] = lambda _: None,
                 worker_count: int = 2, history=None):
        if max_age_ms < 50: raise ValueError("max_age_ms too small")
        if worker_count not in (1, 2):
            raise ValueError("Only 1 or 2 concurrent inferences are supported")
        self.translator, self.memory, self.publish = translator, memory, publish
        self.history = history if history is not None else memory
        self.max_age_s, self.hold_ms, self.game = max_age_ms / 1000, hold_ms, game
        self.clock = clock
        self.on_status = on_status
        self._latencies = deque(maxlen=300)
        self._last_error_text = ""
        self._last_error_mono = 0.0
        self._error_lock = threading.Lock()
        self.session = new_session()
        self._cv = threading.Condition()
        self._source_seq = 0
        self._event_seq = 0
        self._pending: SourceLine | None = None
        self._latest: SourceLine | None = None
        self._last_key = ""
        self._stopped = False
        self._stats = dict(source_count=0, shown=0, superseded=0,
                           unavailable=0, expired=0, duplicates=0, instant_shown=0, oversized=0)
        # Bounded latest-only queue: an old blocked translation cannot prevent
        # the second worker from starting a newer utterance. No unbounded queue.
        self._workers = [
            threading.Thread(target=self._run, name=f"crps-translation-{i+1}", daemon=True)
            for i in range(worker_count)
        ]
        for worker in self._workers:
            worker.start()

    def stats(self) -> EngineStats:
        with self._cv:
            sorted_samples = sorted(self._latencies)
            mean = round(sum(sorted_samples) / len(sorted_samples)) if sorted_samples else 0
            p95 = sorted_samples[max(0, (len(sorted_samples)*95+99)//100-1)] if sorted_samples else 0
            return EngineStats(**self._stats, average_latency_ms=mean, p95_latency_ms=p95)

    def _event_locked(self, kind: str, text: str = "", source_seq: int = 0,
                      hold_ms: int | None = None) -> TvEvent:
        self._event_seq += 1
        return TvEvent(seq=self._event_seq, session=self.session, kind=kind,
                       text=text, source_seq=source_seq,
                       hold_ms=self.hold_ms if hold_ms is None else hold_ms,
                       created_epoch_ms=now_epoch_ms())

    def send_local_test(self, turkish: str, *, hold_ms: int = 4500) -> int | None:
        """Show a *marked* transport probe, without OCR, model or SQLite writes.

        This is a diagnostic event only; it does not assert that the HDMI
        compositor displayed the text. Real subtitles continue on the next
        OCR observation. Never inject a source_seq from another engine session.
        """
        value = normalized(turkish)
        if not value or len(value) > 240 or not 300 <= hold_ms <= 10000:
            raise ValueError("Invalid TV probe text or lifetime")
        with self._cv:
            if self._stopped:
                return None
            self._source_seq += 1
            sequence = self._source_seq
            if self._pending is not None:
                self._stats["superseded"] += 1
            # Retire pending/running translation without falsifying OCR stats.
            self._pending = self._latest = None
            self._last_key = ""
            clear = self._event_locked("clear", source_seq=sequence)
            show = self._event_locked("show", value, sequence, hold_ms=hold_ms)
            self._cv.notify_all()
        self.publish(clear)
        self.publish(show)
        return sequence

    def on_text(self, english: str, captured_mono: float | None = None) -> int | None:
        english = normalized(english)
        if not english: return None
        # Reject a malformed OCR frame before it reaches a tokenizer/LLM.
        # Do NOT truncate: a partial sentence could be translated as dialogue.
        if len(english) > MAX_SOURCE_CHARACTERS:
            with self._cv:
                self._stats["oversized"] += 1
            return None
        now = self.clock()
        taken = now if captured_mono is None else captured_mono
        if taken > now + 0.05 or now - taken > self.max_age_s:
            with self._cv: self._stats["expired"] += 1
            return None

        # Most OCR frames repeat the same displayed line. Avoid opening a
        # SQLite connection on every identical frame; this is a hot path.
        input_key = key_for(english)
        with self._cv:
            if self._stopped: return None
            if input_key == self._last_key:
                self._stats["duplicates"] += 1
                return None

        # Tell optional background quality work that dialogue is active; this
        # delays non-essential local AI inference during fast conversations.
        notify = getattr(self.translator, "notify_activity", None)
        if callable(notify): notify()
        observe = getattr(self.translator, "observe_dialogue", None)
        if callable(observe): observe(english, self.game)

        # A manually confirmed/previously cached translation must not wait
        # behind an unrelated slow AI inference. Fetch it before queuing.
        try:
            # On the OCR thread ONLY query an in-memory hot map. In earlier
            # releases a direct CTranslate2Translator (without find_hot) fell
            # back to self.memory.find, synchronously opening SQLite. A disk
            # lock could then stall the capture loop for seconds and lose
            # several short spoken lines. Cold authority/cache lookups belong
            # exclusively on the bounded translation worker.
            hot = getattr(self.translator, "find_hot", None)
            if not callable(hot):
                hot = getattr(self.memory, "find_hot", None)
            quick = hot(english, self.game) if callable(hot) else None
        except Exception as exc:
            self.on_status(f"Çeviri belleği okunamadı: {str(exc)[:120]}")
            quick = None
        superseded_pending = None
        with self._cv:
            if self._stopped: return None
            # Recheck after the unlocked cache read in case another OCR source
            # advanced the state concurrently.
            if input_key == self._last_key:
                self._stats["duplicates"] += 1
                return None
            if self._pending is not None:
                self._stats["superseded"] += 1
                superseded_pending = self._pending
            self._source_seq += 1
            src = SourceLine(self._source_seq, self.session, english, taken,
                             taken + self.max_age_s, now_epoch_ms())
            self._latest = src
            self._pending = None if quick else src
            self._last_key = key_for(english)
            self._stats["source_count"] += 1
            clear = self._event_locked("clear", source_seq=src.seq)
            immediate = None
            if quick and self.clock() < src.deadline_mono:
                self._stats["shown"] += 1
                self._stats["instant_shown"] += 1
                self._latencies.append(max(0, int((self.clock() - taken) * 1000)))
                immediate = self._event_locked("show", normalized(quick), src.seq)
            elif quick:
                self._stats["expired"] += 1
            self._cv.notify_all()
        # Publish before any potentially blocking SQLite history write.
        # The EventBus guards the original engine event.seq, so if a very fast
        # worker has already sent SHOW, this late CLEAR cannot erase it.
        self.publish(clear)
        if immediate:
            self.publish(immediate)
        if superseded_pending is not None:
            self._safe_history_log(self.session, superseded_pending.seq,
                                   superseded_pending.english, None,
                                   "superseded_before_translation")
        if immediate:
            self._safe_history_log(self.session, src.seq, english, quick, "shown")
        elif quick:
            self._safe_history_log(self.session, src.seq, english, quick, "expired")
        return src.seq

    def on_blank(self) -> None:
        with self._cv:
            if self._stopped or not self._last_key: return
            self._source_seq += 1
            self._last_key = ""
            if self._pending is not None: self._stats["superseded"] += 1
            self._pending = self._latest = None
            evt = self._event_locked("clear", source_seq=self._source_seq)
            self._cv.notify_all()
        self.publish(evt)

    def _obsolete_before_inference(self, src: SourceLine) -> bool:
        """Do not spend CPU on a caption already retired while querying SQLite.

        A cold authoritative correction may block the translation worker for
        hundreds of milliseconds. Checking only AFTER neural inference used
        to start an expensive model call even if a newer line, a blank screen
        or the caption deadline had already made the answer unpublishable.
        This cannot interrupt a model call already in flight, but it prevents
        avoidable *new* inference on stale work.
        """
        with self._cv:
            if (self._stopped or self._latest is None or
                    self._latest.seq != src.seq):
                reason = "superseded"
            elif self.clock() >= src.deadline_mono:
                reason = "expired"
            else:
                return False
        self._record(src, None, reason)
        return True

    def _run(self):
        while True:
            with self._cv:
                while self._pending is None and not self._stopped:
                    self._cv.wait()
                if self._stopped: return
                src = self._pending
                self._pending = None
            assert src is not None
            if self.clock() >= src.deadline_mono:
                self._record(src, None, "expired")
                continue
            try:
                # Translators with find_cached (notably PrioritizedTranslator)
                # already apply manual edits, imported packs and the model
                # cache. With a raw neural adapter, preserve manually saved
                # translations by consulting cold SQLite *here*, never on the
                # OCR/capture caller. Only the newest, still-valid source can
                # be displayed after this potentially slow lookup.
                cached = None
                cache_lookup = getattr(self.translator, "find_cached", None)
                if callable(cache_lookup):
                    # The default PrioritizedTranslator performs real SQLite
                    # reads. Keep those off the OCR thread, and perform a
                    # freshness check *after* they return but *before* neural
                    # inference, even on the normal application path.
                    try:
                        cached = cache_lookup(src.english, self.game)
                    except Exception as cache_error:
                        # Model inference must remain available if the
                        # optional correction/cache database is broken.
                        self._log_translation_error(
                            src.seq, 'Local cache lookup unavailable: ' + str(cache_error))
                else:
                    try:
                        cached = self.memory.find(src.english, self.game)
                    except Exception as cache_error:
                        # A locked/corrupt optional user dictionary must NOT
                        # disable a healthy local neural model. Keep the
                        # warning, then let the direct translator run.
                        self._log_translation_error(
                            src.seq, 'Local cache lookup unavailable: ' + str(cache_error))
                # The cold SQLite lookup above is allowed to wait off the
                # capture thread, but a cancelled or expired sentence must
                # NEVER enter expensive CT2/Ollama inference afterward.
                # Keep this check even when cached is present: no late manual
                # correction should masquerade as a fresh TV caption.
                if self._obsolete_before_inference(src):
                    continue
                if cached is None:
                    uncached = getattr(self.translator, "translate_uncached", None)
                    # PrioritizedTranslator exposes this to avoid re-opening
                    # the slow SQLite store after our pre-inference check.
                    # Plain/third-party adapters still use translate().
                    translated = (uncached(src.english, self.game) if callable(uncached)
                                  else self.translator.translate(src.english, self.game))
                else:
                    translated = cached
                turkish = normalized(translated)
                if not turkish: raise TranslationUnavailable("Empty translation")
            except Exception as exc:  # a broken local model must not kill the queue
                self._log_translation_error(src.seq, str(exc))
                self._record(src, None, "unavailable")
                continue
            with self._cv:
                if self._latest is None or self._latest.seq != src.seq or self._stopped:
                    reason = "superseded"
                    self._stats["superseded"] += 1
                    evt = None
                elif self.clock() >= src.deadline_mono:
                    reason = "expired"
                    self._stats["expired"] += 1
                    evt = None
                else:
                    reason = "shown"
                    self._stats["shown"] += 1
                    self._latencies.append(max(0, int((self.clock()-src.captured_mono)*1000)))
                    evt = self._event_locked("show", turkish, src.seq)
            if evt:
                # The live caption must be published BEFORE any optional disk
                # history I/O. A slow or broken SQLite disk must never block the
                # real-time TV result (even when a caller supplies raw history).
                # EventBus also rejects a stale publication if new input arrived.
                self.publish(evt)
            self._safe_history_log(self.session, src.seq, src.english, turkish, reason)

    def _log_translation_error(self, sequence: int, detail: str):
        """Avoid filling Tk queue with a repeating broken-backend warning."""
        now = self.clock()
        reason = str(detail)[:160]
        with self._error_lock:
            if reason == self._last_error_text and now - self._last_error_mono < 5.0:
                return
            self._last_error_text = reason
            self._last_error_mono = now
        try:
            self.on_status(f"Çeviri yapılamadı ({sequence}): {reason}")
        except Exception:
            pass

    def _record(self, src: SourceLine, turkish: str | None, status: str):
        with self._cv:
            if status in self._stats: self._stats[status] += 1
        self._safe_history_log(self.session, src.seq, src.english, turkish, status)

    def _safe_history_log(self, session, source_seq, english, turkish, reason):
        """History is best-effort; a broken log is never a subtitle failure."""
        try:
            self.history.log(session, source_seq, english, turkish, reason)
        except Exception as exc:
            try:
                self.on_status("Konuşma geçmişi kaydedilemedi: " + str(exc)[:120])
            except Exception:
                pass

    def close(self):
        with self._cv:
            self._stopped = True
            self._cv.notify_all()
        for worker in self._workers:
            worker.join(timeout=1)
        closer = getattr(self.translator, "close", None)
        if callable(closer): closer()
        if self.history is not self.memory:
            history_close = getattr(self.history, "close", None)
            if callable(history_close): history_close()
