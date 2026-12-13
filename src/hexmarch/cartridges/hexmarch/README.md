# Hex March

Race four masks from the crypt to the gate at space 44. The first mask to reach or pass it wins.
Choose one to four human seats. Share the keyboard or first pad in seat order. The CPU takes any remaining seats.

Run from the console checkout with `build/console run cartridges/hexmarch.bin`. Use a build that supports 16 KB cartridges.

| When | Keys |
| --- | --- |
| Title | Left and right change the player count. X starts. Z opens the rules. |
| Draft | Left and right browse the remaining cards. X claims one. |
| Your turn | Left and right switch between the six-sided Fate die and three-sided Imp die. X rolls. Z checks your card. |
| Scouting | Up or down enters map view. Use all four arrows to pan. X returns to your mask. |
| Results | X returns to the title. |

Pick the smaller die when a nearby star or safe landing is worth more than a long stride. Green arrows add two spaces and red arrows cost two. Only the original landing activates a space.

| Mask | Power |
| --- | --- |
| Hart | A roll of one becomes four. |
| Rook | Rolls of five or six get two extra steps. |
| Omen | Move two extra steps if you start your roll strictly behind every rival. |
| Grin | Red curses move you forward two instead of back two. |

Stars offer four extra steps. Press X to start. In Soul Snare, stop the pointer on green with X.
In Echo Ritual, wait for the four arrows to vanish, then press them in order.
In Grave Bloom, wait for the flower to open, then tap X quickly. An early tap loses.
CPU trials use a simulated result with a 144 in 256 chance of success.

## Build and test

The game uses its own 65C02 startup, VDP renderer, controller polling, sound driver and game code.
`art.py` draws the type, masks, scenery, dice and decorations from pixel designs and geometry using only the Python standard library.
The board is generated into column-major RAM. The camera reads 24 by 23 tiles from that map between the status and action panels.
Each racer has a full-body map sprite with a standing pose and two walking poses. The card portraits use a separate sprite table.
Stationary rivals use full-body tile art so shared spaces respect the VDP's four-sprite limit.

From the repository root, `cartridges/hexmarch/make` builds just this ROM with Python and cc65.
`./build.sh test` rebuilds the simulator and cartridges and runs the test suite.
The cartridge is exactly 16,384 bytes mapped at $C000–$FFFF.

```sh
build/console drive cartridges/hexmarch.bin --script cartridges/hexmarch/tests/hexmarch.drive
build/console drive cartridges/hexmarch.bin --script cartridges/hexmarch/tests/cpu.drive
build/console drive cartridges/hexmarch.bin --script cartridges/hexmarch/tests/cards.drive
build/console drive cartridges/hexmarch.bin --script cartridges/hexmarch/tests/map.drive
build/console budget hexmarch
```
