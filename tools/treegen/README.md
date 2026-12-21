# In Season • desktop woodland

The root Godot project runs the complete game with new permanent tree scenery. The smaller experiment under tools/in_season remains an independent art study. Its lighting, weather and branch pruning are still separate. Keep a backup of existing gardens when trying development branches.

## Run the game

From the upgrade/in-season checkout with Godot 4.7.2 and Git LFS installed, run the following at the repository root.

```sh
git lfs pull --include="assets/**,desktop/trees/**" --exclude=""
godot --headless --editor --import --path .
godot --path .
```

Pass `-- --classic-trees` to compare with the original trees. The browser uses the original meshes. The desktop source build reads raw GLBs from desktop/trees, outside the web asset import. A standalone desktop distribution will need those data files packaged separately.

## Seasonal woodland

The full desktop game uses the existing twelve-day seasons. Birches, oaks, maples and willows turn colour in autumn and shed their leaves in winter. Spruces, pines, southern magnolias and olives stay green. Rain darkens foliage and ground. Snow follows the current weather so that winter can have clear spells. Reduced motion stops the new canopy and grass wind effects. No extra save fields are required.

The bank grass is distributed deterministically on the fixed slopes. It is separate from the rakeable meadow so that sculpting and raking do not raise the clumps off the slopes. The static Blender and GLB export omits this runtime grass and the Godot weather shaders.

## Generate tree variants

The checked-in GLBs are usable without Node. To reproduce them on Linux with Node 24, run `bash tools/treegen/rebuild.sh`. It checks out [ProcThreeTree](https://github.com/SamG-Coder/ProcThreeTree/tree/3f0e5cf63ac037567bad71b8d886efa21f92c377) in the ignored upstream directory and installs locked npm dependencies. The recipe list in generate.mjs controls species, heights, seed pairs and detail. Each bark and leaf colour image must contain opaque, coloured pixels. TreeGen Studio is MIT licensed by SamG-Coder and contributors. See TreeGen-LICENSE. No language model is bundled.

The game uses both seed variants for each woodland species. It groups shared meshes by model and places trunks on the non-walkable banks away from bridges. Species substitutions at landmarks preserve existing anchor positions and collision handling. Trees grown by the player retain their original growth meshes.

## Full-scale environment

```sh
godot --headless --fixed-fps 60 --path . -- --woodland-test
godot --headless --fixed-fps 60 --path . -- --trail-polish-test
python tools/treegen/world.py
```

Run the Python step in a fresh Python 3.13 environment with bpy 5.2.6. Follow AGENTS.md for Blender permissions. The woodland test writes build/woodland/layout.json with actual world transforms and checks model loading, stream clearance, placement counts and bridge access. Omit --headless on the woodland test to check uploaded grass transforms and capture ravine.png, autumn.png and winter.png in build/woodland from the same bridge. Additional views cover the glasshouse, kitchen arch, dusk crossing, snowy crossing and pollinator meadow. Use --cover-only after --woodland-test to review the meadow, water and alpine planting. The test exports Ironwork.glb, Understory.glb and understory.json for the Blender assembly. Regenerate them together before running world.py. The seasonal surface effects and changing lamp brightness run in Godot. Use an isolated Godot user data directory for test runs.

Open build/woodland/Valley.blend in Blender, or import Valley.glb into a new empty UE5 level using **Import Into Level**. Keep the hierarchy, metre-to-centimetre conversion and shared meshes. Verify 120 metres along the ravine and inspect leaf opacity masks and two-sided shading. The comparison project in tools/in_season/Unreal can host the level. Its bench.py script is only for the old test plot.

This static scene assembles the lake landscape, ten habitat models, ravine and procedural bank surface plus the generated trees. Runtime terrain cuts, dynamic planting, water effects, gameplay, collision and save data are outside this export. Review overlapping source terrain before building a shipping map. UE5 import and performance remain unverified. Review LICENSING.md before distribution.

## Path surfaces

Use `--paths-only` after `--woodland-test` to capture the same meadow walk in dry and wet conditions, the Reedwater bend, the original stepping stones and a bridge. The Godot materials use a signed distance field across the fixed route network and a separate repeating grass, grit and mineral map. Both are linear data textures. After editing paths, run `python3 art_source/path_fields.py` with NumPy, SciPy and Pillow, then `python3 tests/check_path_fields.py` and `python3 tests/check_path_paving.py`. Reimport the maps in Godot.

The original Reedwater export has a gap where adjacent cross-sections double back. The game and Blender assembly use `assets/areas/reedwater_turn.json` to fill it. Its coordinates are local to Reedwater. If replacing the original export with continuous paving, remove the insert from the assembly, game and distance bake together. The static GLB carries the fitted geometry and existing source materials. The weather, worn edges and close-up ground detail run in the Godot shaders.
