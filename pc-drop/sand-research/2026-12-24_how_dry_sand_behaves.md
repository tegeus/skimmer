# How dry sand behaves, compared with the game (24 Dec)

## Why the troughs are raised and doubled (John's picture)
- The wing was cutting the groove, but the sand map could never store a cut.
- Unreal clamps a material's emissive output at zero unless "Allow Negative Emissive Color" is on, and the scrape sim writes its map through emissive. So every negative value (a dig) became 0.
- Only the sand pushed up at each side survived. That left two raised banks with flat ground between them, and nothing dug.
- slide8 turns the flag on. It's with the worker.

## What real sand does, by situation

### 1. Angles: the numbers that set the shapes
- A dry sand slope **fails at about 34-35°** and **stops flowing at about 31-32°**. Edwards et al. (JFM 2017) measured critical angles of 31.1° and 32.7°, with flows at 34-35°. Booming-dune avalanches run at tan θ ≈ 0.6, which is 31° (Andreotti). Sand ploughed ahead of a blade holds a front slope of about 35-36° (Sauermann/Percier: 35° heap; bulldozing master slopes of 36.1° for aquarium sand and 35.5° for grit).
- Natural dune slip faces sit at that 31-34° range. Nothing dry stays steeper.
- **Game now:** disturbed sand settles to **26°** (±4°), which is too flat, so trough walls melt into soft swales. Undisturbed slopes are held at 35° ±5°.
- **Change:** disturbed sand stops at **31.5° ±1.5°**, and undisturbed sand holds up to **34° ±1°**.

### 2. A hard edge dragged through sand (a wing tip or plough)
- A wedge of sand piles up **in front of** the blade at the avalanche angle (about 35°). It spills sideways around the ends and leaves **a groove of constant width with a raised bank on each side** (the Mars dry-ice sled gullies: constant width, raised levees on both sides).
- Forces and shapes are **almost independent of speed** at low speed (Percier et al. 2011, 0.1-1.5 m/s: "not directly velocity dependent"). Depth and angle set the shape, not speed.
- When an object strikes **at speed and at an angle**, the thrown sand goes mostly **downrange**: 6-8 times more mass forward than back (Quillen & Doran 2024, 104 m/s impacts at 20-70°). For a fast banked wing, the spray and bank go forward and to the outside of the turn, not evenly.
- One pass of a heavy slider can leave **gentle periodic ripples** behind it, much longer than the slider, with an amplitude of about 1% of its length (Vidal et al. 2023). Faint, so it's optional.
- **Game now (after slide8):** a real cut (to about -1.4 m) with berms. The outer berm is already larger.
- **Still missing:** walls should finish at about 32°, not 26°, so the groove reads as a crisp trench with a sharp lip.

### 3. A heavy object resting, or turning on the spot
- Sand is pushed **outward and up** around the contact into a low rim. The hollow's walls stand at the repose angle and no steeper. Once the load stops moving, nothing more happens: dry sand doesn't creep.
- **Game:** a shallow dish holds its depth with no growth (scrape3 to scrape6). This matches, and it now gets the steeper 32° walls too.

### 4. Engine jets on sand
- A jet scours a **broad, shallow, saucer-shaped crater** with an outer cone at the angle of repose and **low deposits of sand (dunes) around the lip** (Metzger et al. 2009, Jet-induced cratering).
- The depth grows **roughly with the logarithm of time**: quickly at first, then hardly at all, and its scale is set by the nozzle height (d = a·log(1+bt)). A steady shape forms **within a few seconds** (air-jet craters, 2024).
- A very fast, close jet burrows a narrow hole that collapses into a shallow crater when it stops.
- Dust is lifted by grains bouncing (saltation), then carried by the wake vortices, and much of it falls back into the jet and knocks more loose (helicopter brownout physics).
- **Game:** the scour is a fixed 12 cm shallow swale behind the engines with a low bank, and only at low speed. That's about right. The dust comes from the particle systems.
- **Possible later change:** let the hover saucer deepen over 2-3 s instead of at once. Small and low value, so it's left for a later build.

### 5. Disturbed steep faces and trough sides
- Avalanches are **thin**, only a few centimetres thick (booming avalanches: 35 ± 10 mm).
- A released mass makes a **crescent-shaped lobe** with a steep eroding front and a gently tapering tail (Edwards et al.).
  - Above about 34-35°, it **grows**: it erodes the bed and leaves a trough that widens downhill into a triangle (11 to 14 cm wide over 20 cm in the lab).
  - Just under that angle, it **dies out**: it leaves a raised channel between two levees and stops.
- So on a dry face over about 32°, a disturbance runs **all the way down the face**, as a widening fan of thin tongues, and stops at the foot where the slope eases. On gentler ground it doesn't move.
- **Game now:** tongues run 3-5 m below the groove on a 36° face. With a 26° stop angle, they also creep on slopes that real sand would hold.
- **Change:** with the 31.5° stop angle, flow happens only where the face is steeper than about 31.5°, and runs until the slope eases. Because the moving layer is centimetres thick, it can only be seen as tone and texture (smoother, ripples wiped, fresh colour), which slide5 already does. It can't be seen as height.

### 6. Something passing low and fast
- There's no contact, so the only thing moving the sand is air blast. Grains start moving once the wind at the surface passes roughly the saltation threshold (Bagnold).
- The result is dust and a light trail of disturbed surface, with no groove.
- **Game:** the engine scour stops above about 40 m/s, and the dust comes from Test21. This matches.

### 7. Damp sand by the lakes
- Very little water changes everything. Liquid bridges of about 10⁻⁷ of the grain volume raise the stable angle from about 30° to 35-40° (Sanchez Pinedo et al., 2019), and about **1 part water to 8 parts sand** gives the strongest sand, which stands in **vertical walls** (sandcastle physics, Pakpour et al. 2012).
- Damp sand doesn't avalanche, throws clumps rather than dust, and is darker.
- **Game now:** no cutting at all below -8 m (the water level), with no damp band.
- **Change:** within 2.5 m above the water level, cut walls stay steep (slumping cut by 92%).

## What real sand should look like: the checklist for each review round
1. **Wing groove, dry flat sand:** a trench cut below the surface, not raised. Even width along its length. A crisp lip and walls at about 30-34°, with a raised bank on both sides, bigger on the outside of the turn. 15° gives a thin slice, 30° a broad trough, 48° a narrower, deeper groove.
2. **Behind the groove:** the shape stays put once cut. No widening or softening over time on flat ground.
3. **Standstill or spin:** a shallow dish or curved sweep with a low rim. It doesn't deepen with time.
4. **Engines at low speed:** a shallow swale and saucer behind, with a low, soft bank. No lines or ridges.
5. **Steep dune face (over 32°) when cut or blasted:** thin fan-shaped tongues run down to the foot, widening downhill, with a fresh tone and the ripples wiped. A scar at the top. It settles within a couple of seconds.
6. **Gentle slopes (under 30°):** nothing slides.
7. **Damp shore band:** sharp-walled cuts, no slumping, no dust.
8. **Over water:** nothing.

## Sources
- Edwards, Viroulet, Kokelaar, Gray (2017), Formation of levees, troughs and elevated channels by avalanches on erodible slopes, JFM: https://www.cambridge.org/core/services/aop-cambridge-core/content/view/A9A60F514D2A2153271DCA02E7BEB47C/S0022112017003093a.pdf/formation-of-levees-troughs-and-elevated-channels-by-avalanches-on-erodible-slopes.pdf
- Percier et al. (2011), Lift and drag forces on an inclined plow moving over a granular surface: https://arxiv.org/pdf/1107.5494
- Sauermann et al., Bulldozing of granular material: https://ar5iv.arxiv.org/html/1405.0183
- Andreotti et al., booming avalanches (thickness, slope): https://www.phys.ens.fr/~foldingslidingstretchinglab/papers/A43_PRLBooming.pdf
- Metzger et al. (2009), Jet-induced cratering of a granular surface: https://arxiv.org/pdf/0906.0196
- Air-jet impact craters on granular surfaces: a universal scaling (2024): https://arxiv.org/html/2409.04988v2
- Quillen & Doran (2024), Azimuthal distribution of ejecta mass from oblique impacts into sand: https://arxiv.org/html/2404.16677v2
- Surface instabilities generated by a slider pulled across a granular bed (2023): https://perso.ens-lyon.fr/valerie.vidal/PUBLICATIONS/2023_PRE_surface_instabilities_granular_bed.pdf
- NASA, Mars dune gullies from sliding dry ice (constant-width grooves with levees): https://www.nasa.gov/news-release/marks-on-martian-dunes-may-reveal-tracks-of-dry-ice-sleds/
- Liquid bridges and the angle of repose (DEM): https://ar5iv.labs.arxiv.org/html/1909.06144
- Sandcastle physics (1:8 water to sand): https://www.livescience.com/9375-sandcastle-physics-revealed.html
- Helicopter brownout: https://en.wikipedia.org/wiki/Brownout_(aeronautics) and https://www.researchgate.net/publication/316861631_The_Physics_of_Helicopter_Brownout
- Angle of repose overview: https://en.wikipedia.org/wiki/Angle_of_repose

Reference images to judge against: the NASA dune-gully page (grooves with levees), and the Edwards et al. figures (avalanche lobes, levees and troughs).
