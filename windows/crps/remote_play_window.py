"""Detect an already running, visible Windows game-stream viewer by its title.

No Remote Play client code, credentials, protocol emulation or bundling occurs
here. The user must separately run and authorize a compatible source window.
Windows captured frames stay in memory and are never sent off the local PC.
"""
from __future__ import annotations


def candidates(visible_titles: list[str]) -> list[str]:
    """Return strongest matching game windows first, without guessing a title.

    Does not attempt process injection or window-handle capture bypass. An
    ambiguous choice is left for the user to resolve. Non-ASCII titles work.
    """
    found = {}
    for title in visible_titles:
        if not isinstance(title, str):
            continue
        clean = title.strip()
        folded = clean.casefold()
        if not clean or 'crplaystationsubs' in folded:
            continue
        if 'ps remote play' in folded:
            score = 3
        elif 'remote play' in folded or 'uzaktan oynama' in folded:
            score = 2
        elif 'ps5' in folded and any(word in folded for word in ('stream', 'video', 'oyun')):
            score = 1
        else:
            continue
        found[folded] = (score, clean)
    return [title for score, title in sorted(found.values(), key=lambda item: (-item[0], item[1].casefold()))]


def sole_strong_match(visible_titles: list[str]) -> str | None:
    matches = candidates(visible_titles)
    if not matches:
        return None
    # Never silently lock onto an arbitrary game window when two viewers are
    # open. Manual selection is a better outcome than reading the wrong game.
    if len(matches) != 1:
        return None
    return matches[0]
