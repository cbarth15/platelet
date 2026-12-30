# Platelet

**A simple, fast and small PlayStation emulator, written in [Blood](https://blood-lang.org).**

The whole emulator is a single program of **about 165 KB**, recompiler included, and it runs PS1 software at
thousands of frames per second on one CPU core.

> **Simple code and speed come first here, and game compatibility pays for it.** Platelet leaves out hardware details
> that cost speed or a lot of code, so expect many games to glitch, hang or not start at all. That's a deliberate
> trade, not a list of bugs. So far it has been tested with one retail game, some homebrew and the BIOS menus. If you
> just want to play your games, use [DuckStation](https://github.com/stenzek/duckstation).

## The idea

1. **Simple.** About 5,200 lines of Blood that are meant to be read, and no plugins, settings or menus: one command
   starts a game.
2. **Fast.** When accuracy costs speed, speed wins.
3. **Small.** Every feature has to earn its bytes.
4. **Compatible**, as far as the first three allow.

| Speed test | Frames per second | A real PlayStation |
| --- | --- | --- |
| 3D homebrew | about 1,850 | 60 |
| Retail game, menu | about 10,600 | 60 |
| Retail game, full-screen film | about 4,700 | 60 |

Measured without a window on one core of a Xeon E5-2697 v4 from 2016; the numbers move by a few percent with its
clock and load. Normal play runs at the usual speed; hold Tab to fast forward. The 3D homebrew gets fewer frames per
second than in an earlier version, but each has more in it: in the same emulated time it now finishes 249 pictures
instead of 170, 20% more of them per real second.

## Build and run

Platelet runs on x86-64 Linux, on processors with AVX2. It needs SDL2 (the library is enough, no headers), and a PS1
BIOS image that you supply yourself (tested with SCPH-5501). Building takes [`blood`](https://blood-lang.org) 0.0.28,
`clang` and `lld`.

    blood build --opt s --lto full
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
- A program that only waits is moved ahead: loops up to the next event (`Machine.skip_idle`), and questions to the GPU
  up to the next scanline (`Machine.look_at_gpu`).
- Nothing has to happen on every scanline: the current one is worked out when a program asks for it.
- `gpu.blood` paints 16 pixels at a time, on the CPU.
- `mdec.blood` (films) and `spu.blood` (sound) work on whole blocks and batches.
- [docs/emulator-notes.md](docs/emulator-notes.md) compares all this with other emulators, and lists what didn't pay.

## How it's small

- The console is one zeroed block of memory (`machine.blood`), so the system only hands out the parts that a game uses.
- `--opt s --lto full` builds for size, and leaves out whatever isn't used. A plain `blood build` makes a program
  that's about 80 KB larger. The few loops that lost speed that way are written out as vectors.
- More than half of the program is Blood's runtime, and its code for text and files.
- SDL2 is a shared library and isn't part of those 165 KB.

## Finding your way

| Files | |
| --- | --- |
| `main`, `options`, `loading`, `window` | The program around the console: command line, files, picture, sound, keys |
| `machine`, `bus` | The console as a whole, its events, and what is at which address |
| `mips`, `cpu`, `jit`, `gte` | The processor: its instructions, interpreter, recompiler, and the coprocessor for 3D |
| `gpu`, `mdec`, `spu`, `adpcm` | Picture, films and sound |
| `cd`, `sio`, `dma`, `timers` | The other devices |
| `native`, `package` | All the C functions that Platelet can call |

Each device is a struct in the file that works on it, and `Machine` holds them all.
[docs/blood-style.md](docs/blood-style.md) says which habits came from which other Blood project.

## What was given up

- **Timing.** Every instruction takes two cycles, DMA is instant, and a program that waits may lose a scanline. Games
  that depend on exact timing will break.
- **Sound and picture extras:** no reverb and no dithering.
- **Hardware:** no analog pads (sticks act as the direction pad), multitaps, or second controller or card.
- **Discs:** no swapping, and only raw images with 2352-byte sectors.

Of the 38 tests in [ps1-tests](https://github.com/JaCzekanski/ps1-tests) that can be scored, 8 pass, which takes an
exact match with a real console. The others fail on timing, on hardware behaviour that was left out, or on small
differences in the picture.

## Tests

    blood test

checks the arithmetic of the picture, film and disc code, and the command line.

    blood build platelet.bench.main --opt s --lto full -o platelet-bench

makes a program that runs a game without a window at full speed, for timing and for comparing pictures and sound; see
`bench/main.blood`.

    cd tests && blood run -- ../platelet-bench BIOS TESTS_DIR [FILTER]

uses it to compare Platelet with the recordings of a real console in ps1-tests.

## License

[MIT](LICENSE)

---

Not affiliated with Sony. "PlayStation" is a trademark of Sony Interactive Entertainment. No BIOS or game files are
included.
