"""Construiește gen.py din părțile comune (CLIENTI) + _specific.py.   Rulare: python3 _build.py && python3 gen.py"""
import json, sys
from pathlib import Path
C = Path(__file__).resolve().parent
parts = json.loads((C.parents[1] / "2026-12-02-saptamana/tools/_parts.json").read_text())
sys.path.insert(0, str(C)); import _specific as S
css = 'CSS = (C / "_css_base.txt").read_text() + """' + parts["css_win"] + S.CSS_DUO + '"""\n'
src = (S.HEAD + parts["helpers"] + "GEM = None\n# ================================================================== ECRANELE\n" + parts["screen"] + parts["win"]
       + S.SCREENS + S.VIDEO + parts["subs"] + css + S.WALL + parts["tail"])
import re
# fără straturile cu decupaj (person/hands): dublau fața, „clona”, 5 dec
src = re.sub(r"\n\s*f'<div class=\"vw\" id=\"vw[PB]\">.*?</video></div>',", "", src, flags=re.S)
(C / "gen.py").write_text(src.replace('"DRAFT 1 · CLIENTI', '"DRAFT 1 · CURSURI'))
print("gen.py scris")
