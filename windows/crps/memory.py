"""Local translation memory with one connection per operation."""
from __future__ import annotations
import sqlite3
from collections import OrderedDict
from threading import Lock
from functools import lru_cache
from contextlib import contextmanager
from pathlib import Path
from .contracts import key_for, normalized

class TranslationMemory:
    def __init__(self, path: str | Path):
        self.path = str(path)
        # Most dialogue lines recur across nearby OCR samples and game scenes.
        # Bound positive *and negative* lookup caching so sqlite open/PRAGMA
        # work cannot dominate the live subtitle budget. In-process changes
        # invalidate their cache; external database edits require restart.
        self._find_lru = lru_cache(maxsize=4096)(self._find_uncached)
        self._machine_lru = lru_cache(maxsize=4096)(self._machine_uncached)
        # Only confirmed in-process values go into this bounded hot map.
        # The OCR capture thread must never open SQLite (which can block for
        # seconds during a disk lock). Cold lookups are performed by translation
        # workers. Explicit user edits and imported packs seed this map.
        self._hot_lock = Lock()
        self._hot: OrderedDict[tuple[str, str], str] = OrderedDict()
        # An AI result buffered before a user's edit or a game-pack import
        # must not outrank the new authoritative text on the OCR hot path.
        # Record only changed keys and imported game names (never the pack
        # contents), so massive imports do not inflate live memory usage.
        self._edited_keys: set[tuple[str, str]] = set()
        self._changed_pack_games: set[str] = set()
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("""CREATE TABLE IF NOT EXISTS translations (
                source_key TEXT NOT NULL, game TEXT NOT NULL, english TEXT NOT NULL,
                turkish TEXT NOT NULL, corrected INTEGER NOT NULL DEFAULT 1,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (source_key, game))""")
            conn.execute("""CREATE TABLE IF NOT EXISTS game_packs (
                source_key TEXT NOT NULL, game TEXT NOT NULL, english TEXT NOT NULL,
                turkish TEXT NOT NULL, source_file TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (source_key, game))""")
            conn.execute("""CREATE TABLE IF NOT EXISTS model_cache (
                source_key TEXT NOT NULL, game TEXT NOT NULL,
                engine_id TEXT NOT NULL, english TEXT NOT NULL, turkish TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (source_key, game, engine_id))""")
            conn.execute("""CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT, session TEXT NOT NULL,
                source_seq INTEGER NOT NULL, english TEXT NOT NULL,
                turkish TEXT, status TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")

    @contextmanager
    def _connect(self):
        """Commit/rollback and *close* every SQLite connection explicitly."""
        conn = sqlite3.connect(self.path, timeout=4)
        try:
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _store_hot(self, key: str, game: str, turkish: str):
        with self._hot_lock:
            lookup = (key, game)
            self._hot[lookup] = turkish
            self._hot.move_to_end(lookup)
            while len(self._hot) > 4096:
                self._hot.popitem(last=False)

    def find_hot(self, english: str, game: str = "default") -> str | None:
        """Nonblocking, disk-free positive lookup for the OCR capture thread."""
        key = key_for(english)
        with self._hot_lock:
            # Only exact-game *resolved* entries are safe. Guessing a global
            # fallback here could incorrectly beat a game-specific correction
            # that is present on disk but not yet loaded into RAM.
            lookup = (key, game)
            if lookup in self._hot:
                self._hot.move_to_end(lookup)
                return self._hot[lookup]
        return None

    def suppress_machine_hot(self, english: str, game: str = "default") -> bool:
        """Disk-free barrier after a local user edit/import.

        No disk read is allowed on the OCR thread. Unknown game overrides
        must therefore be resolved on a translation worker, not by returning
        a potentially stale machine output from its private RAM cache.
        """
        source_key = key_for(english)
        with self._hot_lock:
            return (game in self._changed_pack_games or
                    (source_key, game) in self._edited_keys or
                    (source_key, "default") in self._edited_keys)

    def find(self, english: str, game: str = "default") -> str | None:
        result = self._find_lru(key_for(english), game)
        if result is not None:
            self._store_hot(key_for(english), game, result)
        return result

    def _find_uncached(self, source_key: str, game: str) -> str | None:
        with self._connect() as conn:
            row = conn.execute("SELECT turkish FROM translations WHERE source_key = ? AND game = ?",
                               (source_key, game)).fetchone()
            # User corrections, including global defaults, always take
            # precedence over a batch-imported game pack.
            if row is None and game != "default":
                row = conn.execute("SELECT turkish FROM translations WHERE source_key = ? AND game = 'default'",
                                   (source_key,)).fetchone()
            if row is None:
                row = conn.execute("SELECT turkish FROM game_packs WHERE source_key = ? AND game = ?",
                                   (source_key, game)).fetchone()
        return row[0] if row else None

    def add(self, english: str, turkish: str, game: str = "default"):
        if not normalized(english) or not normalized(turkish):
            raise ValueError("Both English and Turkish text are required")
        with self._connect() as conn:
            conn.execute("""INSERT INTO translations (source_key, game, english, turkish)
                VALUES (?, ?, ?, ?) ON CONFLICT (source_key, game) DO UPDATE
                SET english = excluded.english, turkish = excluded.turkish,
                    corrected = 1, updated_at = CURRENT_TIMESTAMP""",
                (key_for(english), game, normalized(english), normalized(turkish)))
        self._find_lru.cache_clear()
        # A new global correction can override any warmed game-pack result.
        with self._hot_lock:
            self._edited_keys.add((key_for(english), game))
            matches = [lookup for lookup in self._hot if lookup[0] == key_for(english) and
                       (lookup[1] == game or game == "default")]
            for lookup in matches: self._hot.pop(lookup, None)
        self._store_hot(key_for(english), game, normalized(turkish))

    def import_pack(self, records, game: str, source_file: str) -> int:
        """Atomically import already-translated user-supplied rows.

        Manual corrections are never touched. An interrupted/invalid import
        leaves the earlier package intact. Rows without translations are not
        fabricated or inserted.
        """
        game = normalized(game)
        if not game or len(game) > 120:
            raise ValueError("A game profile (up to 120 characters) is required")
        source_file = str(source_file)[:256]
        prepared = []
        for en, tr in records:
            en, tr = normalized(en), normalized(tr)
            if not en or not tr: continue
            if len(en) > 1200 or len(tr) > 1200:
                raise ValueError("Translation entry exceeds 1200 characters")
            prepared.append((key_for(en), game, en, tr, source_file))
            if len(prepared) > 250_000:
                raise ValueError("Pack cannot exceed 250000 entries")
        with self._connect() as conn:
            conn.executemany("""INSERT INTO game_packs
                (source_key, game, english, turkish, source_file) VALUES (?,?,?,?,?)
                ON CONFLICT(source_key, game) DO UPDATE SET
                english=excluded.english, turkish=excluded.turkish,
                source_file=excluded.source_file, updated_at=CURRENT_TIMESTAMP""", prepared)
        self._find_lru.cache_clear()
        # Do not fill RAM with entire game packs. Invalidate only any stale
        # hot keys for this game; cold imported lines become warm after lookup.
        with self._hot_lock:
            self._changed_pack_games.add(game)
            stale = [lookup for lookup in self._hot if lookup[1] == game]
            for lookup in stale: self._hot.pop(lookup, None)
        # Small hand-made packs are expected to become instantly available in
        # the live subtitle path. Warm only up to 128 resolved entries, using
        # normal DB precedence (manual corrections over pack rows). Very large
        # game packs are intentionally NOT loaded into application RAM.
        if len(prepared) <= 128:
            for _, _, english, _, _ in prepared:
                self.find(english, game)
        return len(prepared)

    def pack_count(self, game: str) -> int:
        with self._connect() as conn:
            return conn.execute("SELECT COUNT(*) FROM game_packs WHERE game=?", (game,)).fetchone()[0]

    def find_machine(self, english: str, game: str, engine_id: str) -> str | None:
        return self._machine_lru(key_for(english), game, engine_id)

    def _machine_uncached(self, source_key: str, game: str, engine_id: str) -> str | None:
        """Model results never overwrite manually reviewed translations."""
        with self._connect() as conn:
            row = conn.execute("""SELECT turkish FROM model_cache
                WHERE source_key=? AND game=? AND engine_id=?""",
                (source_key, game, engine_id)).fetchone()
        return row[0] if row else None

    def add_machine(self, english: str, turkish: str, game: str, engine_id: str) -> None:
        if not all((normalized(english), normalized(turkish), game, engine_id)):
            raise ValueError("Model cache requires text, game and engine identity")
        with self._connect() as conn:
            conn.execute("""INSERT INTO model_cache
                (source_key, game, engine_id, english, turkish)
                VALUES (?,?,?,?,?) ON CONFLICT(source_key, game, engine_id)
                DO UPDATE SET turkish=excluded.turkish, english=excluded.english,
                              updated_at=CURRENT_TIMESTAMP""",
                (key_for(english), game, engine_id, normalized(english), normalized(turkish)))
        self._machine_lru.cache_clear()

    def log(self, session: str, source_seq: int, english: str, turkish: str | None, status: str):
        with self._connect() as conn:
            conn.execute("INSERT INTO history (session, source_seq, english, turkish, status) VALUES (?, ?, ?, ?, ?)",
                         (session, source_seq, english, turkish, status))

    def recent(self, limit: int = 100) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT source_seq, english, turkish, status, created_at FROM history ORDER BY id DESC LIMIT ?",
                                (min(max(1, limit), 1000),)).fetchall()
        return [dict(zip(("seq", "english", "turkish", "status", "at"), r)) for r in rows]
