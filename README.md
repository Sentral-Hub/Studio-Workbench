# Fishing Wharf Starter Kit · 0.1.0

Choose **Market** for a six-metre pier with a price board or **Landing** for a compact four-metre dock. Both use the same stationary moored dinghy and timed lobster pot. The sea is a decorative surface with no swimming or buoyancy. Coins and catches last for one player session.

## Studio test setup

1. Extract the fishing-wharf-test artifact. Use an empty, unpublished baseplate in an approved Studio session. Move any spawn off the pier to (0, 4, 14) studs. Keep uploads off.
2. Import Library.glb into Workspace as a single model named Library. Choose Meter at scale 1, Front and Top, anchored and scene origin. Disable mesh merging. Keep the eight mesh names intact. Cancel if the preview offers only a cloud upload.
3. Insert Wharf.rbxmx into ServerStorage using Insert from File. Confirm its root is the Wharf ModuleScript. Its child Start script is disabled until the installer clones it.
4. In Edit mode run one command in the command bar.

```lua
require(game.ServerStorage.Wharf)(workspace.Library, "Market")
```

For the smaller version substitute "Landing" in a fresh test place. The installer keeps eight reusable templates and the original library under ServerStorage. The playable model appears under Workspace. Demo Shore can be removed after you supply a replacement shore at 0.90 m above the origin. Keep the 2 m grid, ground pivots and clear shore approach. Do not publish temporary mesh references.

## Play test

- Walk from shore down the centre line. Check post clearance and the dinghy line. Verify the boat stays still and the collision surface meets the shore.
- Try selling with no catch. Set the pot at the seaward end. Check early, then haul after four seconds. Check that a second interaction cannot replace an unsold catch.
- Sell at the counter once. Expect 3 coins for mackerel, 5 for sea bass or 8 for lobster. A second sale must pay nothing. In Market, compare the price easel feedback with the sale.
- Repeat with two players and confirm independent catches and balances. Check prompt reach on touch and keyboard. Stop Play and confirm the temporary balance resets.
- Record the layout, Studio version, file hashes and observed failures for each run. No Studio results are claimed.

## Source and checks

The [Foundry snapshot](https://github.com/Sentralis-Labs/Lumenburrow-Foundry/tree/7bdb2dd75810f22dd7c710936b46ee0b2e8850f9) supplies Fishing Wharf and Boat, Fish Market Displays and the fit studies. Original artwork is CC0-1.0. Adapted tools and scripts use the accompanying MIT license. See manifest.json for permanent IDs, source hashes, dimensions and placements.

Hosted checks compare the GLB streams, check deck and prop clearance, compile packaged Luau and exercise transaction logic. The four geometry previews omit native parts and prompts. Studio import, movement, rendering and replication require manual testing.
