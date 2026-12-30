# RECLAMATION | Starter packs 01–04

Server development source • SCUM 1.3.6 target • UE4SS 4 Lua • Python 3.9+

| Pack | BDU fabric | Intended uniform |
| --- | --- | --- |
| 01 | Green woodland | Green backpack, tactical jacket, tactical pants and combat boots |
| 02 | Blue naval | Blue backpack, tactical jacket, tactical pants and combat boots |
| 03 | Black urban | Black backpack, tactical jacket, tactical pants and combat boots |
| 04 | White snow | White backpack, tactical jacket, tactical pants and combat boots |

All four packs use ten physical $10,000 stacks, one full 1.5 L water canteen, two cheeseburger MREs, one vitamin jar, one metal Wushu spear, one emergency bandage, one military survival knife and the three matching clothing items. The backpack holds 20 entries. There is no bank credit or starting balance change.

## What runs offline

Run `python kits.py` to regenerate the JSON definitions, native command pairs and Lua module. Run `python -m unittest test test_assembly` and `lua test.lua` from this directory. The tests use simulated inventories and an admin channel. The four seamless 1024 × 1024 color maps are included. To rebuild them, run `python fabric.py` with NumPy, Pillow and SciPy.

`python assemble.py staging.json > packed.json` creates a new normalized inventory from supplied records. Each transaction needs id, bag (uid, item, width and height), items (uid, item, w, h, optional parent and stack), and clean_water_ml. A canteen also needs capacity_ml, liquid and milliliters. Use only a dedicated kit staging set. This tool checks every item, debits the supplied water, rotates the spear, assigns the four material references, and packs the money without modifying its source. See test_assembly.py for a working input. `python receipt.py packed.json` checks a normalized capture. These are intermediate JSON files. SCUM does not load this JSON directly.

## SCUM integration and acceptance

The Lua command handler is for admin staging on a QA server. Keep live saves and the regular Steam client separate. Copy StarterPacks under the QA server's Binaries/Win64/ue4ss/Mods and add `StarterPacks : 1` to that test instance's mods.txt once. Start with Binaries/Win64 as the working directory. The handler reads AdminUsers.ini from the server's saved configuration. It accepts only listed administrators and sends commands on the caller's own channel. The dispatch cooldown is 15 seconds. No automatic first-login, repeat player payout or account permission changes are enabled.

Use one of `!starter 01`, `!starter 02`, `!starter 03`, `!starter 04` in the test world. The command pairs under packs are also available for manual QA. Do not run both paths for one kit. If a request partially succeeds, inspect the result before repeating it. The game decides whether it accepts each command.

**Integration boundary.** SpawnInventoryFullOf requests the equipment and supplies. SpawnItem requests the ten stacks separately. The game-side commands alone do not place cash inside or force the canteen fill. The offline assembler handles those operations on normalized data. A SCUM inventory adapter is still required to apply that output to real actors. The 10 × 20 layout and item reservations are test assumptions. Confirm effective capacity, auto-rotation, and actual item sizes against the installed build. Confirm all stock IDs, particularly the blue and black pants. The stock gear IDs are candidates for fitting, not evidence of exact colors. BDU_01–04 are local material keys. Bind the matching PNG to the four garments per pack in the private asset build, check UVs, cook and verify in the private client. Do not overwrite stock gear globally.

Before enabling any player distribution, verify a capture from each real pack after a restart. Confirm the wearer can equip the clothing, draw the knife and spear, drink the water, and remove ten stacks totaling $100,000 with no loose duplicates. No live deployment or in-game verification is included in this source archive.
