# Studio Workbench • Starter kits

Download **starter-kits-studio** from the latest successful Starter kit batch run. Extract the zip. Only two files go into Studio. This is a local playtest harness. No cloud upload, command bar or plugin is needed.

1. Open an empty unpublished Baseplate. In Home → Import choose **StarterMeshes.glb**. Turn **Upload to Roblox off**. Keep one Model, individual named meshes, Anchored, Meter, Front and Top. Disable Merge Meshes. In Workspace the imported model must be named **StarterMeshes**. It contains 151 meshes. The scattered grid in Edit mode is expected.
2. In Explorer right-click **ServerScriptService → Insert → Insert from File** and choose **StarterTests.rbxmx**. Check that StarterTests is a Script directly under ServerScriptService.
3. Press **Play**, not Run. Pick a destination from the top left. Reopen Starter kits + to switch. The server loads each scene on first use. Stop Play to reset all scenes and player state. To repeat the batch, simply press Play again in the same place.

If the menu is missing check Output, Play mode and the script location. For missing meshes, reimport without merging or renaming. Use a new baseplate for a new batch. Do not publish the harness or local mesh references.

## Test routes

- **Cozy Village** • Collect a letter, deliver at Orchard Post and spend the stamp. Inspect closed door gaps and swing before testing traversal in both directions. Keep the gate swing clear.
- **Wharf Market** and **Wharf Landing** • Set the lobster pot, wait four seconds, haul and sell at the counter. Repeat the sale to confirm no double payment. Check prices in Market. The dinghy is moored and the water is decorative.
- **Harbor Bakery** • Flour cart → oven → cooling rack → roll counter.
- **Pottery Workshop** • Clay blocks → kick wheel → glaze pail → kiln → drying shelves.
- **Market Garden** • Tools → compost → watering barrow → vegetable terraces → seedling cloche.

- **Cacao Orchard** • Nursery → shade canopy → picking stage → cacao tree.
- **Cacao Drying Yard** • Hamper → fermentation cascade → drying table → rake → grading bench.
- **Maple Sugar Camp** • Maple → hanging pail → sled → arch → filter.
- **Trained Fruit Orchard** • Stake → plum fan → pear trellis → laden apple.
- **Parcel Depot** • Clerk → feed → scale → diverter → bin by runner → runner.
- **Night Train Dining** • Hatch → warmer → trolley → table.
- **Night Train Sleeper** • Rack → basin → blind → berth.
- **Clockmaker Toy Shop** • Kits → repair bench → drummer bear → stepped display → counter.

The 13 starter kits have 14 destinations. Scroll the menu to see all of them. Couriers appear in their static bind poses. Workshop actions use prompts and per-player step tracking. Props stay static. Try a wrong station and an early pickup, then complete a second order. Check two players independently. The menu teleports only the requesting avatar. Use the harness only for Studio tests.

## Provenance

The batch reads original CC0-1.0 models from pinned Lumenburrow Foundry snapshots 7bdb2dd7 and f71aaa3d. See sources.json for identifiers and hashes. Scripts and tools use the attached MIT license. Thumbnails use actual model geometry and omit engine-only objects. Hosted checks do not establish Studio compatibility. Record observed results separately by layout and SHA256SUMS.
