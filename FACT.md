# Fact sheet (excluded from DataHub sync)

Data retrieved 23 December 2026.

- 461 moons: Saturn 293, Jupiter 115, Uranus 29, Neptune 16, Pluto 5, Mars 2, Earth 1. Others than Saturn 168 (ratio 1.74); Saturn 63.6%.
- Cross-checks: JPL's discovery page states 460 without Earth's Moon, and a count per planet that the build enforces. NASA pages: 461 "as of October 2026" (science.nasa.gov/solar-system/moons/facts/), Saturn 293 and Uranus 29 "as of August 2026", Jupiter 115, Neptune 16.
- Known at year end: 61 (1996), 214 (2022), 290 (2023), 293 (2024), 424 (2025), 461 (2026 so far). Announced since the start of 2023: 247 (53.6%).
- March 2025: 128 Saturn moons, MPEC 2025-E153, E154, E155 (E = 1 to 15 March). 2026: 37, Saturn 19, Jupiter 18.
- Of the 247, 55 have a discovery year of 2007 or earlier.
- Named 169, unnamed 292. Radius for 46 moons, density 43, GM 44. Orbit for 460 (not S/2009 S1).
- Backwards (inclination over 90 degrees): Jupiter 92, Saturn 210, of 407 with an orbit = 74%. None lies between 63 and 125 degrees, so the choice of plane does not change the count.
- Saturn by discovery year: 2023 63, 2004 54, 2020 49. Of the 54, 42 were announced in 2019 or later.
- 62 moons cite the IAU name list and not a circular; the yearly counts use their discovery year.
- JPL's page footer says "last updated 2023-May-23", but it lists moons from 2026 circulars.
- Puck: JPL gives two orbits, URA182 (e 0.000, tilt 0.3) and URA184 (e 0.009, tilt 1.1). URA182 kept.
- Licence quote: https://ssd.jpl.nasa.gov/faq.html, "I'd like to publish information from your site on my site. Do I need permission?"

```
python3 - <<'P'
import csv, collections as C
M=list(csv.DictReader(open('data/moon-list.csv'))); i=lambda x:int(x or 0)
c=C.Counter(r['planet'] for r in M); print(len(M), c, c['Saturn']/(len(M)-c['Saturn']), c['Saturn']/len(M))
K={(r['year'],r['planet']):r for r in csv.DictReader(open('data/moons-by-year.csv'))}
for y in ('1996','2022','2023','2024','2025','2026'): print(y, K[y,'All']['known_moons'], K[y,'All']['new_moons'], K[y,'Saturn']['new_moons'], K[y,'Jupiter']['new_moons'])
N=[r for r in M if i(r['year_announced'])>=2023]; print('since 2023', len(N), len(N)/len(M), 'seen by 2007', sum(i(r['year_discovered'])<=2007 for r in N))
print('MPEC 2025-E', sum(r['reference'].startswith('MPEC 2025-E') for r in M), C.Counter(r['planet'] for r in M if r['reference'].startswith('MPEC 2025-E')))
print('named', sum(r['name']!='' for r in M), {k:sum(r[k]!='' for r in M) for k in ('radius_km','density_g_cm3','gm_km3_s2','distance_km')})
o=[(r['planet'],float(r['inclination_deg'])) for r in M if r['planet'] in ('Jupiter','Saturn') and r['distance_km']]
print('backwards', C.Counter(p for p,x in o if x>90), len(o), sum(x>90 for p,x in o)/len(o), 'between 63 and 125:', sum(63<x<125 for p,x in o))
S=[r for r in M if r['planet']=='Saturn']; print(C.Counter(r['year_discovered'] for r in S).most_common(3), sum(r['year_discovered']=='2004' and i(r['year_announced'])>=2019 for r in S))
print('no circular', sum(r['reference']=='IAU WGPSN' for r in M))
P
```
