# Lichtbol-mast (PETG, Bambu Lab P1S)

Mast voor een vlaggenhouder met gat Ø32 mm / 135 mm diep. Gaat 45° omhoog, buigt 45° naar horizontaal; de bol (Ø50 cm, 1,23 kg) hangt loodrecht aan een M6-oogbout.

![overzicht](img/assembly.png)
![onderdelen A, B, D, F (printoriëntatie)](img/parts.png)

## Printen (STL's in `stl/`, al goed georiënteerd)
| Deel | Aantal | Hoogte |
|---|---|---|
| A voetstuk | 1 | 250 mm |
| B tussenstuk | 3 (2 schuin, 1 horizontaal) | 250 mm |
| D 45°-bocht | 1 | 150 mm |
| F eindkap | 1 | 103 mm |

PETG, 0,2 mm laag, 5 wanden, 30 % gyroid, brim 5 mm (hoge smalle delen). Geen support nodig.

## Kopen
- Aluminium ronde buis Ø20 × 1,5 (of 2) mm: **1× 720 mm** (schuin) en **1× 355 mm** (horizontaal)
- 6× M5 × 45 bout + borgmoer
- 1× RVS oogbout M6 (draad ≥ 40 mm) + M6-moer, karabijn of S-haak

De alu-kern is nodig: met alleen PETG zakt de mast onder 1,23 kg op ~75 cm uitval enkele centimeters door en kruipt PETG in de zon verder weg. Met de kern is dat ~1–2 cm.

## Monteren
1. Schuif A, B, B over de lange alu-buis (pen omhoog, mof omlaag: water loopt over de naden). Buis eindigt onderaan gelijk met A.
2. Zet D erop (mof over de pen van de bovenste B), dan de korte buis in de horizontale arm, daarover B en F.
3. Boor de alu-buis door de dwarsgaten heen (5 mm, de print is je boormal) en zet de M5-bouten erin. Alle dwarsgaten liggen horizontaal.
4. Boor de alu door het gat in F (6,5 mm), oogbout van onder, moer boven in de verzinking.
5. A in de houder; de kraag op 135 mm is de aanslag.

## Langer maken
Extra B-stuk erbij (+220 mm per stuk) en de alu-buis 220 mm langer. In `lichtbol_mast.scad`: `n_diag` / `n_hor` aanpassen om het overzicht te controleren. Pasvorm te krap? `bore` (alu-kanaal) of `sock_id` (mof) iets groter.
