"""Bound CPU-based MarianMT work so real-time OCR has headroom.

CTranslate2 inter_threads * intra_threads can exceed available logical CPUs.
The original 2 x 4 default could oversubscribe 4-core/6-core Windows systems,
causing Tesseract frames to expire even while the translation engine works.
These are conservative starting budgets, NOT a measured latency guarantee.
"""
from __future__ import annotations
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class ModelThreadBudget:
    device: str
    logical_cpus: int
    inter_threads: int
    intra_threads: int
    reserved_for_ocr: int


def budget_for(device: str = 'cpu', logical_cpus: int | None = None) -> ModelThreadBudget:
    if device not in ('cpu', 'cuda', 'auto'):
        raise ValueError('Unsupported CT2 translation device')
    if logical_cpus is None:
        try:
            logical_cpus = len(os.sched_getaffinity(0))
        except (AttributeError, OSError):
            logical_cpus = os.cpu_count() or 2
    logical_cpus = max(1, min(int(logical_cpus), 128))
    if device == 'cuda':
        return ModelThreadBudget(device, logical_cpus, 2, 1,
                                 max(0, logical_cpus - 2))
    reserve = min(logical_cpus - 1, max(1, (logical_cpus + 3)//4))
    available = max(1, logical_cpus - reserve)
    inter = 2 if available >= 4 else 1
    intra = max(1, min(4, available // inter))
    return ModelThreadBudget(device, logical_cpus, inter, intra, reserve)
