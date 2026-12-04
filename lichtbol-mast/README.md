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
- Koperen buis Ø22 mm: **720 mm** (schuin)
- Stalen buis Ø22 mm: **355 mm** (horizontaal)
- 7× M5 × 50 bout + borgmoer
- 1× RVS oogbout M6 (draad ≥ 40 mm), karabijn of S-haak
- 1× ruthex M6 inzetmoer (RX-M6x6.8) in de bovenkant van F

De metalen kern is nodig: met alleen PETG zakt de mast onder 1,23 kg op ~75 cm uitval enkele centimeters door en kruipt PETG in de zon verder weg. Met koper/staal is dat ~1 cm.
Kanaal = 22,6 mm. Meet je buizen: is een buis dunner (bv. 21,3 mm gasbuis), pas `bore` aan.

## Monteren
1. Schuif A, B, B over de koperen buis (pen omhoog, mof omlaag: water loopt over de naden). Buis eindigt onderaan gelijk met A.
2. Zet D erop (mof over de pen van de bovenste B), dan de stalen buis in de horizontale arm, daarover B en F.
3. Boor de buis door de dwarsgaten heen (5 mm, de print is je boormal) en zet de M5-bouten erin. Alle dwarsgaten liggen horizontaal.
4. Smelt de inzetmoer met de soldeerbout in het Ø8-gat bovenop F (vóór montage). Schuif F op de laatste B (inzetmoer boven, snoergoot onder), zet hem vast met een M5-bout dwars door F, de pen en de buis, boor de stalen buis door het verticale gat (6,5 mm) en draai de oogbout van onder door de buis in de inzetmoer.
5. A in de houder; de kraag op 135 mm is de aanslag.

## Snoer wegwerken
Plat snoer (2 aders, 1,3 × 3 mm). Aan de onderkant loopt over de hele mast een T-sleuf (A → B → B → D → B → F): een kamer van 3,4 mm breed achter een opening van 2 mm. Vouw het snoer tussen de aders iets dubbel, druk het erin; het veert plat en valt er niet meer uit. Rijgen is nergens nodig, de stekker blijft buiten.
Het snoer gaat vlak voor de oogbout de kap in en komt 20 mm boven de kraag (net boven de metalen houder) naar buiten.
Bij montage: alle dwarsgaten horizontaal, dan liggen de sleuven vanzelf in één lijn aan de onderkant.
Instelbaar: `cable_w`, `cable_t`, `gsw` (breedte opening).

## Langer maken
Extra B-stuk erbij (+220 mm per stuk) en de buis 220 mm langer. In `lichtbol_mast.scad`: `n_diag` / `n_hor` aanpassen om het overzicht te controleren. Pasvorm te krap? `bore` (kanaal voor de buis) of `sock_id` (mof) iets groter.
