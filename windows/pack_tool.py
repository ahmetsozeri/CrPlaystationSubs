"""Prepare personal game-specific subtitle packs from authorized text files.

Does not scrape games, include copyright-protected scripts, or upload data.
CSV/TSV/JSON English-Turkish pairs are imported as pack entries. SRT/VTT/TXT
English-only lines require an explicitly selected local offline model to be
pretranslated; machine results remain in a separate model-specific cache.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

from crps.memory import TranslationMemory
from crps.packs import read_entries
from crps.settings import data_dir
from crps.translation import CTranslate2Translator, LocalOllamaTranslator, PrioritizedTranslator, TranslationUnavailable


def compile_pack(source: Path, game: str, memory: TranslationMemory,
                 translator=None, max_lines: int = 250_000, progress=None) -> dict:
    if not game.strip() or len(game) > 120:
        raise ValueError('Enter a game profile name (1-120 characters)')
    if not 1 <= max_lines <= 250_000:
        raise ValueError('max_lines must be between 1 and 250000')
    if translator is not None and not getattr(translator, 'cache_id', None):
        raise ValueError('Offline engine must have a stable cache_id before generating a pack')
    stats = dict(input=0, imported=0, previously_known=0,
                 translated_by_model=0, untranslated=0, failed=0)
    confirmed = []
    for row in read_entries(source):
        if stats['input'] >= max_lines:
            break
        stats['input'] += 1
        if row.turkish:
            confirmed.append((row.english, row.turkish))
            stats['imported'] += 1
        elif memory.find(row.english, game) is not None or (
                translator is not None and memory.find_machine(row.english, game, translator.cache_id) is not None):
            stats['previously_known'] += 1
        elif translator is None:
            stats['untranslated'] += 1
        else:
            try:
                output = translator.translate(row.english, game)
                if not output:
                    raise TranslationUnavailable('Model returned an empty result')
                memory.add_machine(row.english, output, game, translator.cache_id)
                stats['translated_by_model'] += 1
            except (TranslationUnavailable, OSError, RuntimeError) as exc:
                stats['failed'] += 1
                if progress is not None: progress(f'Line {stats["input"]}: {str(exc)[:150]}')
        if progress is not None and stats['input'] % 100 == 0:
            progress(f'Processed {stats["input"]} lines')
    # Insert source-provided translations only after reading succeeds.
    # A corrupt file cannot leave a partially imported bilingual pack.
    memory.import_pack(confirmed, game, source.name)
    return stats


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='CrPlaystationSubs local game translation pack compiler')
    p.add_argument('source', type=Path, help='Rights-cleared .csv/.tsv/.json/.srt/.vtt/.txt')
    p.add_argument('--game', required=True, help='Game profile key')
    p.add_argument('--rights-confirmed', action='store_true',
                   help='I have rights to process this source and will respect redistribution restrictions')
    p.add_argument('--translate-missing', action='store_true',
                   help='Translate English-only lines with an already installed offline engine')
    group = p.add_mutually_exclusive_group()
    group.add_argument('--model-dir', type=Path, help='Installed CTranslate2 MarianMT directory')
    group.add_argument('--ollama-model', help='Locally installed Ollama model name')
    p.add_argument('--max-lines', type=int, default=250_000)
    p.add_argument('--db', type=Path, default=data_dir() / 'translations.sqlite3')
    opts = p.parse_args(argv)
    if not opts.rights_confirmed:
        p.error('Confirm source rights with --rights-confirmed')
    if opts.translate_missing and not (opts.model_dir or opts.ollama_model):
        p.error('Select --model-dir or --ollama-model for English-only lines')
    if (opts.model_dir or opts.ollama_model) and not opts.translate_missing:
        p.error('--model-dir/--ollama-model requires --translate-missing')
    try:
        engine = None
        if opts.translate_missing:
            engine = (CTranslate2Translator(opts.model_dir) if opts.model_dir
                      else LocalOllamaTranslator(opts.ollama_model, timeout_s=30))
        mem = TranslationMemory(opts.db)
        stats = compile_pack(opts.source, opts.game, mem, engine, opts.max_lines, print)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f'PACK FAILED: {exc}', file=sys.stderr)
        return 1
    for key, value in stats.items():
        print(f'{key}: {value}')
    if stats['failed']:
        return 2
    if stats['untranslated']:
        print('English-only lines were not translated; configure a local offline engine.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
