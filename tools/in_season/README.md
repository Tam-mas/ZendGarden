# Zend Garden — In Season

An experimental 20 × 20 m desktop garden. The released game's menus and saves are unchanged.

Seven silver birches, three flowering cherries and two willows frame the path. Use **C** to compare spring blossoms with autumn foliage and bare winter branches. The meadow has daisies in spring and summer and seed heads through autumn. These trees are part of the landscape. The maple is the tree you can prune.

## Play

Extract the entire ZIP. With Godot 4.7.2 available as `godot`, double-click Play.cmd on Windows or run this from the extracted folder or prepared repository root.

```sh
godot --rendering-method gl_compatibility --script tools/in_season/play.gd
```

Follow the stone path onto the jetty or press **L** to visit it directly. Look down at open water and click to send out ripples. **M** toggles the rain and shoreline audio. Press **B** to return to the bench.

Start on the bench. Press **F1** for the control guide. Press **P** to see the lake without the low maple branch. Press **P** again to cancel, **Enter** to cut, or **U** to undo a cut. **Tab** cycles through six branches. **B** stands up or returns you to the bench. Walk with **WASD**, look with the mouse and release it with **Esc**. Click to recapture.

**Q** cycles six plant choices. Look down and click the ground outside the path to plant. **J** extends jasmine up the pergola in five stages. **F** empties or refills the birdbath. Step back from the water to let the bird approach. **C** cycles seasons, **R** cycles sunlight, mist and rain, and **H** hides the text. Light stays at the same time of day. Plantings, cuts and jasmine training are saved in a separate Godot user file named in_season_v1.cfg.

## Blender and Unreal

Open build/season/Garden.blend with Blender 5.2.6. Its textures are packed. Save edits under a new name because regeneration replaces the build outputs. The full authored scene includes all jasmine stages and spring leaves.

Open tools/in_season/Unreal/InSeason.uproject with UE5 on a graphics workstation. Make an empty level. Use File → Import Into Level with build/season/Garden.glb. Preserve actor hierarchy, names and default axis conversion. Avoid combining meshes. Verify Paving measures 20 m on each side. Execute Unreal/bench.py through the editor's Python script menu. It checks the size and named limbs, then creates sky, fog, sunlight and a comparison camera. Verify the camera faces the maple from the bench and adjust if the importer uses a different axis mapping. Save as a new map. This editor setup is untested. No cooked map or Unreal gameplay is included.

Compare the same camera, vegetation and lighting at 2560 × 1440, first with the current scene and then with a separately populated 1,700-specimen scene. Record frame times on the target RTX 5070 Ti. The 60 FPS target corresponds to 16.67 ms. Review the project licence and engine terms before any public distribution.

## Rebuild and check

From the complete ZendGarden checkout with Git LFS assets present, run the following with Python 3.13 and bpy 5.2.6 in a fresh process. The standalone ZIP contains the generated scene. Regeneration uses textures and plant sources in the original repository.

```sh
python tools/in_season/garden.py
godot --headless --script tools/in_season/play.gd -- --check
godot --rendering-method gl_compatibility --script tools/in_season/play.gd -- --capture
godot --rendering-method gl_compatibility --script tools/in_season/play.gd -- --capture --autumn --mist
godot --rendering-method gl_compatibility --script tools/in_season/play.gd -- --capture --lake
python tools/in_season/bundle.py
```

The check and capture ignore player saves. The capture writes build/season/bench.png. The lake uses a half-resolution mirrored camera for sky, mountains, forest, jetty and shoreline geometry. Nearby garden plants and birds are excluded from the reflection. This is a layout and gameplay study with placeholder art, unrestricted walking through scenery and discrete pruning and training choices. The seasonal treatment changes maple leaves, ground frost, fallen leaves, daffodils and light. The Godot renderer adds wind, drifting clouds and rain-sensitive materials. Plant growth, habitat simulation, runoff, photo history and performance benchmarking remain future work.
