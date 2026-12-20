# North Star Express: the Christmas visual theme

The Santa scene and its menus now use the same flat vector style as Santa and the reindeer: midnight evergreen, cranberry, warm amber and off-white snow. Original artwork is editable as SVG under `theme/`; `export-theme.py` regenerates the core Unity PNG exports with Inkscape. The level-picker card is a composite using the new art.

- Main Menu and Level Selection have new backgrounds. The menu now features a village street, lanterns, string lights, and a cameo of Santa flying. The Christmas card and play button use the new art. The pause and run-ended screens use the same frame, colors, and buttons. The existing rewarded-ad button is still labeled as an ad.
- The village includes six random house designs: Cranberry Cottage, Evergreen Chalet, Pine Bakery, North Pole Post, Clockmaker and Peppermint House. The extra four use the Cranberry Cottage collider geometry and keep the same chimney opening position. The first tutorial spawn still uses the original first house.
- The two original houses retain their sprite sizes, pivots and Unity asset IDs. Their new chimneys were drawn at their original trigger locations. The gift has its existing pivot, size range and prefab.
- Christmas-only copies of the pine and cloud prefabs reuse the existing colliders, tags, animation triggers and script references. Other levels keep their original prefabs. No scene scripts or scoring rules were changed for this styling pass.
- Visual references in the chat are compositions made from the exported game assets, not shots taken in Play Mode.

## Unity checks before release

Play SampleScene at two landscape aspect ratios and check that the chimney opening looks aligned with its existing trigger on both houses. Drop gifts at both size extremes. Check the dark cloud pulse and continued hit behavior, pause/resume, all menu buttons, and selection of the other three levels. Test on an Android device before making an app build public. Play Mode was not available during asset preparation.
