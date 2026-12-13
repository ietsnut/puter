# Hex March

[Play and build notes](cartridges/hexmarch/README.md) for the four-seat crypt race.

The ROM, all the assembly, the art generator and the tests live here. Run
`cartridges/hexmarch/make` in this directory to rebuild the cartridge with Python and cc65.

Use the 16 KB simulator from [console](https://github.com/ietsnut/console).
From a built console checkout, play this copy with

```sh
build/console run ~/puter/src/hexmarch/cartridges/hexmarch.bin
```

The simulator changes are also stored in `console.patch` for restoring the game on the original console revision.
To reproduce the integrated tree in a fresh checkout of console at commit `33ef51b`, run

```sh
game="$HOME/puter/src/hexmarch"
git apply --unidiff-zero "$game/console.patch"
cp -r "$game/cartridges/." cartridges/
./build.sh test
```
