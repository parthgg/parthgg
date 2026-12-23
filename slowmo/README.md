# Slow-motion studies

Four 4-second shots (24 fps, 1920x1080) simulated in code and rendered in Blender Cycles.

| Shot | Solver | Real time shown in 4 s |
|---|---|---|
| Water balloon | `sim/rubber.cpp`: neo-Hookean membrane FEM with fracture; `sim/flip.cpp balloon`: APIC liquid | about 0.17 s, ramped: 0.2 ms per frame for the tear, 3.2 ms for the fall |
| Milk | `sim/flip.cpp milk`: APIC liquid, ghost-fluid surface tension | 67 ms |
| Match | `sim/fire.cpp`: buoyant gas, mixture-fraction flame, soot, embers | 0.35 s |
| Popcorn | `sim/popcorn.cpp`: expanding bonded lobes, steam jet, contacts | 0.29 s |

Pipeline: solver -> `sim/mesh.py` / `sim/popmesh.py` / `sim/vdb.py` -> `render/run.py` -> `assemble.sh`.

    pip install bpy scipy scikit-image
    g++ -O3 -march=native -ffast-math -fopenmp sim/X.cpp -o X      # also sim/surf.cpp, used by mesh.py via $SURF
    ./rubber rub 6 2.9 && ./flip balloon bal 1.3 96 rub
    ./flip milk milk 0.7 96
    ./fire fire 128 96
    ./popcorn pop

Known simplifications: thin liquid films are kept from tearing below the grid size by moving bulk
particles into them (volume is conserved); sub-millimetre surface noise on the liquids is filtered at render time; rubber acts on the water but not the reverse; the flame uses fast-chemistry
colour and soot models rather than detailed kinetics.
