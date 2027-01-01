There are 461 known moons around the planets and Pluto (December 2026). Saturn has 293, Jupiter 115, Uranus 29, Neptune 16, Pluto 5, Mars 2 and Earth 1; Mercury and Venus have none. This dataset lists every one, with its planet, name or provisional label, the year it was found, who found it and its orbit, plus a size for the 46 that JPL gives one for, and a density for some of those. More than half, 247, were announced after the end of 2022.

Updated monthly from NASA's Jet Propulsion Laboratory (JPL) (see Upkeep).

## What stands out

- **Saturn is far ahead.** It has 293 moons, far more than all the other planets and Pluto put together. Jupiter has 115, Uranus 29 and Neptune 16.
- **One announcement added 128.** All of them are Saturn's, and they came out in March 2025. Another 37 have followed in 2026, 19 at Saturn and 18 at Jupiter.
- **Many were photographed long before anyone could be sure of them.** Of the moons announced since 2023, 55 date from images taken in 2007 or earlier.
- **Most have no name.** Only 169 of the 461 do. The rest go by labels such as S/2023 S1.
- **Three in four of Jupiter's and Saturn's moons go round backwards,** against the direction their planet spins.

## Data

### data/moon-list.csv

One row per moon, in order from the Sun and then as JPL lists them.

- `moon`: the name, or the provisional label if there is none yet. `iau_number` is the permanent number, such as VI for Titan.
- `year_discovered`: the year JPL gives, often that of the first images. `year_announced`: the year of the circular JPL cites. `year_confirmed` is filled for three moons that JPL lists with two years.
- `discoverers`, `reference`: as JPL writes them.
- `radius_km`, `density_g_cm3`, `gm_km3_s2`: size, density and mass (as GM), for 46 moons at most.
- `distance_km`, `orbital_period_days`, `eccentricity`, `inclination_deg`: the average orbit, for all but one tiny moon in Saturn's rings. `inclination_plane` says what the tilt is measured from.

### data/moons-by-planet.csv

Moons per planet, how many are named and measured, and the largest.

### data/moons-by-year.csv

Moons known at the end of each year since 1610, for each planet and in total.

## Caveats

- **Discovered is not announced.** Most of the Saturn moons dated 2004 were not announced until 2019 or later. The yearly counts use the announcement year where JPL cites a circular, and the discovery year for 62 older moons where it doesn't.
- **The yearly counts follow today's list.** Moons that were announced and later dropped don't appear.
- **Radius, not diameter.** Double it to get the width. Blank means this JPL table gives no size, not that nobody has estimated one: NASA puts Puck, a moon of Uranus, at about 150 km across.
- **Tilts are not all measured from the same plane.** Check `inclination_plane` before comparing them. Uranus lies on its side, so a tilt over 90 degrees there doesn't mean a moon goes against the planet's spin.
- **Labels become names.** `provisional_designation` stays the same when that happens.
- **Planets and Pluto only.** Moons of asteroids and other dwarf planets are not here.

## Source and licence

Source: NASA/JPL Solar System Dynamics, retrieved 23 December 2026: [discovery circumstances](https://ssd.jpl.nasa.gov/sats/discovery.html), [physical parameters](https://ssd.jpl.nasa.gov/sats/phys_par/) and [mean orbital elements](https://ssd.jpl.nasa.gov/sats/elem/). The pages as downloaded are in [`archive/`](https://github.com/datasets/moons/tree/main/archive). The total matches the 461 on [NASA's own moon page](https://science.nasa.gov/solar-system/moons/facts/), dated October 2026. Announcement dates come partly from the [Central Bureau for Astronomical Telegrams](https://www.cbat.eps.harvard.edu/iauc/RecentIAUCs.html).

Licence: public domain. JPL's [FAQ](https://ssd.jpl.nasa.gov/faq.html) says "No permissions are needed. The data provided on this site are considered public domain." It recommends a citation. Use does not imply endorsement by NASA, Caltech or JPL.

Changes made by DataHub: the three tables are joined, Earth's Moon is added to JPL's discovery list, two names misspelled in the orbit table are matched up, and one of two orbits given for Uranus's moon Puck is kept.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/moons/blob/main/.github/workflows/update.yml) downloads the three tables on the 14th of each month. The build stops if a planet's moons don't match JPL's own count, a moon repeats or the tables don't fit together. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
