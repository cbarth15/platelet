# Platelet

**A simple, fast and impressively small PlayStation emulator, written in [Blood](https://blood-lang.org).**

The whole emulator is a single program of **under 70 KB**, recompiler included, and it runs PS1 software at
thousands of frames per second on one CPU core.

> **Speed and size come first here, and game compatibility pays for it.** Platelet leaves out hardware details that
> cost speed or bytes, so expect many games to glitch, hang or not start at all. That's a deliberate trade, not a
> list of bugs. So far it has been tested with one retail game, some homebrew and the BIOS menus. If you just want
> to play your games, use [DuckStation](https://github.com/stenzek/duckstation).

## The idea

1. **Fast.** When accuracy costs speed, speed wins.
2. **Small.** Every feature has to earn its bytes.
3. **Simple.** About 3,800 lines, no plugins, no settings, no menus: one command starts a game.
4. **Compatible**, as far as the first three allow.

| Speed test | Frames per second | A real PlayStation |
| --- | --- | --- |
| 3D homebrew | 2162 | 60 |
| Retail game, menu | 5281 | 60 |
| Retail game, full-screen film | 3410 | 60 |

Measured without a window on one core of a Xeon E5-2697 v4 from 2016. Normal play runs at the usual speed; hold Tab
to fast forward.

## Build and run

Platelet runs on x86-64 Linux, on processors with AVX2. It needs SDL2, and a PS1 BIOS image that you supply yourself
(tested with SCPH-5501). Building takes [`blood`](https://blood-lang.org) 0.0.28, `clang` and `lld`.

    ./build.sh
    mkdir -p ~/.local/share/platelet && cp YOUR-BIOS.bin ~/.local/share/platelet/bios.bin
    ./platelet GAME.cue

A game can be a `.cue`, `.bin` or PS-X `.exe`; its memory card is a `.mcd` file next to it. `./platelet` without
arguments lists the few options.

| Keyboard | PlayStation |
| --- | --- |
| Arrows | Direction pad |
| Z X A S | Cross, circle, square, triangle |
| Q W 1 2 | L1, R1, L2, R2 |
| Enter, Backspace | Start, select |
| Tab, F11, Esc | Fast forward (hold), full screen, quit |

There is also support for game controllers, which hasn't been tried with a real one yet.

## How it's fast

- `jit.blood` turns MIPS code into x86-64. `cpu.blood` interprets the odd cases, or everything with `--nojit`.
  Jumping into that new code is the only thing that needs `std.Unsafe`.
- Loops that only wait are skipped up to the next event.
- `gpu.blood` paints 16 pixels at a time, on the CPU.
- `mdec.blood` (films) and `spu.blood` (sound) work on whole blocks and batches.

## How it's small

- All state is one zeroed block of memory: no heap, no strings.
- `build.sh` links a static library, so the linker drops the unused parts of Blood's runtime. That took the program
  from 338 KB to 108 KB, and building for size did the rest. The few loops that lost speed that way are written out
  as vectors.
- SDL2 is a shared library and isn't part of the 70 KB.

## What was given up

- **Timing.** Every instruction takes two cycles and DMA is instant. Games that depend on exact timing will break.
- **Sound and picture extras:** no reverb and no dithering.
- **Hardware:** no analog pads (sticks act as the direction pad), multitaps, or second controller or card.
- **Discs:** no swapping, and only raw images with 2352-byte sectors.

Of the 38 tests in [ps1-tests](https://github.com/JaCzekanski/ps1-tests) that can be scored, 8 pass, which takes an
exact match with a real console. The others fail on timing, on hardware behaviour that was left out, or on small
differences in the picture.

## Tests

    blood test

checks the plain arithmetic.

    ./platelet-bench FRAMES PREFIX PRESSES [options] GAME

runs a game without a window at full speed, and saves the last picture, the video memory and the sound, to compare
with the recordings in ps1-tests; `--tty` prints the text that a test writes. See `bench.blood`.

## License

[MIT](LICENSE)

---

Not affiliated with Sony. "PlayStation" is a trademark of Sony Interactive Entertainment. No BIOS or game files are
included.
