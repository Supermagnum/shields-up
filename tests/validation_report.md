# Validation report

- kicad-cli: `10.0.8`
- CadQuery: `2.8.0`
- kicad-library-utils: `not found at /tmp/kicad-library-utils`

## Built
- S1721-46R
- S1711-46R
- S03-10100300
- S02-20150300
- S02-30200250
- S01-30300500
- BMI-S-101
- BMI-S-102
- BMI-S-103
- BMI-S-104
- BMI-S-107
- MS110-10S
- MS209-30S
- MS300-10S
- MS501-10S
- MS209-30F
- MS209-30C
- 36903205S
- 36907406S
- 36103205S
- 36003200S
- 36103166S
- 36003160S

## Skipped
- **36903305S**: Land-pattern callout 17,5 on datasheets/wurth/36903305S.pdf page 1 is ambiguous: reading it as pad-ring half-extent gives outer_extent 35.0 mm (2.3 mm overhang on a 30.4 mm can). Other WE-SHC cans overhang 0.2–0.4 mm. Outer/height from the same PDF are clear (Outer 30,4 ±0,1; 3,2 ±0,05) but copper will not be generated until the 17,5 / 6,85 land-pattern geometry is confirmed visually against pad placement.


## Results
Hard checks passed.

### KLC notes (see klc_*_log.txt)
- kicad-library-utils not available; KLC checks skipped
