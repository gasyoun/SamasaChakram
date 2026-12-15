"""Shared sanskrit_util loader with indic_transliteration fallback for standalone CI."""

from __future__ import annotations

import sys
from pathlib import Path

_SU_PY = Path(__file__).resolve().parents[2] / "sanskrit-util" / "py"
if _SU_PY.is_dir() and str(_SU_PY) not in sys.path:
    sys.path.insert(0, str(_SU_PY))

try:
    from sanskrit_util import iast_to_devanagari, to_slp1
except ImportError:
    from indic_transliteration import sanscript

    def to_slp1(iast: str) -> str:
        return sanscript.transliterate(iast, sanscript.IAST, sanscript.SLP1)

    def iast_to_devanagari(text: str) -> str:
        return sanscript.transliterate(text, sanscript.IAST, sanscript.DEVANAGARI)
