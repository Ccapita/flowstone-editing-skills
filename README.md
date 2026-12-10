# FlowStone · skill-uri de montaj pentru Claude Code

Skill-urile cu care montăm reels-urile FlowStone (stoneflow.ro): video vertical 9:16, vorbit în română, cu subtitrări cuvânt cu cuvânt, carduri animate și efecte sonore. Montajul se face cu [HyperFrames](https://hyperframes.heygen.com) (pagină HTML + GSAP → mp4).

## Ce e în repo

| Folder | Ce face |
|---|---|
| `skills/flowstone-reel-dark` | Reel „dark”: talking-head + ecrane full / split / față, voce Fish Audio pentru reparat bâlbe |
| `skills/flowstone-reel-glass` | Reel „glass”: varianta rapidă, split cu panouri de sticlă |
| `skills/flowstone-reel-white` | Reel „white / popout”: carduri albe, stil futurist |
| `skills/flowstone-reel-tierlist` | Reel „tier list”: clasament S–F, de la script până la montaj |
| `pipeline-dec-2026/` | Stilul folosit din decembrie 2026: omul întreg în cadru, fundalul real, cardurile deasupra capului, fără decupaj |

### `pipeline-dec-2026`
- `tools/pauze.py`: găsește pauzele (nivel RMS pe 20 ms, prag −34 dB).
- `tools/cut.py`: taie pauzele ≥ 0,3 s cu 0,08 s de aer și reîncadrează din 4K (`--cy` mută cadrul, ca vârful capului să stea la y ≈ 740).
- `tools/words.py`: corectează transcrierea (`fix.json`: fix, ifix, split, insert) și mută începutul cuvintelor pe vocea reală.
- `tools/_parts.json`: părțile comune ale compoziției: ecrane, fereastra Claude, subtitrări, coada HTML.
- `tools/sfx/`: efectele sonore. Cele `k_*` sunt Kenney „Interface Sounds”, CC0 (vezi `LICENSE-kenney.txt`).
- `exemplu-cursuri/`: un reel întreg ca model (`_specific.py` = cuvintele, blocurile de subtitrare, ecranele, hook-ul și efectele în rotație; `mix.py` = vocea + efectele).

## Instalare

```bash
git clone <linkul acestui repo>
cp -R flowstone-editing-skills/skills/* ~/.claude/skills/
```

Ai nevoie de:
- Node + `npx hyperframes` (verifici cu `npx hyperframes doctor`), FFmpeg și Chrome.
- Python 3 cu `numpy` și `Pillow`.
- Pentru vocea clonată: o cheie Fish Audio în `.env` (`FISH_API_KEY=...`). Cheia nu se pune niciodată în skill.

Transcrierea în română: `npx hyperframes transcribe <fișier> -m large-v3-turbo -l ro` (fără `-m` și `-l` iese engleză).

## De știut
- Scripturile au căi absolute de pe Mac-ul nostru (`/Volumes/SSD-Mac/ReelEditor/...`). Le schimbi cu ale tale.
- În `exemplu-cursuri/_specific.py`, rotația de efecte (`VAR`) folosește și `whoosh1`, `whoosh2` și `twinkle`, care nu sunt în repo (vin dintr-un kit cu altă licență). Pune-ți whoosh-urile tale cu aceleași nume sau scoate-le din `VAR`.
- Muzica de fundal (`assets/bg-music.m4a` în glass și white) și emoji-urile Apple din `flowstone-reel-dark/template/assets/emoji/` nu sunt în repo, pentru că au licențe care nu permit redistribuirea. Pune-ți muzica ta și emoji-urile tale cu aceleași nume.
- Efectele sonore (în afară de cele Kenney, CC0) vin din biblioteci gratuite: verifică licența înainte să le folosești comercial.
- Stilurile „behind the person”, „orbit”, „split screen” etc. sunt skill-urile lui Artem Novitckii (MIT, public): https://github.com/artemnovitckii/claude-editing-skills

FlowStone Agency · stoneflow.ro
