# Platelet

A PlayStation emulator in [Blood](https://blood-lang.org), built to be fast and tiny. Accuracy comes third.

The program is one file of about 70 KB. It needs SDL2, an x86-64 processor with AVX2, and a BIOS image
(tested with SCPH-5501).

## Build and run

    ./build.sh
    mkdir -p ~/.local/share/platelet && cp YOUR-BIOS.bin ~/.local/share/platelet/bios.bin
    ./platelet GAME.cue

Building needs `blood` 0.0.28, `clang` and `lld`. `./platelet` without arguments lists the options. A game can be a
`.cue`, `.bin` or PS-X `.exe`; its memory card is a `.mcd` file next to it.

| Keyboard | PlayStation |
| --- | --- |
| Arrows | Direction pad |
| Z X A S | Cross, circle, square, triangle |
| Q W 1 2 | L1, R1, L2, R2 |
| Enter, Backspace | Start, select |
| Tab, F11, Esc | Fast forward (hold), full screen, quit |

Controllers work too.

## How it's fast

- `jit.blood` turns MIPS code into x86-64. `cpu.blood` interprets the odd cases, or everything with `--nojit`.
- Loops that only wait are skipped up to the next event.
- `gpu.blood` paints 16 pixels at a time, on the CPU.
- `mdec.blood` (films) and `spu.blood` (sound) work on whole blocks and batches.

## How it's small

- All state is one zeroed block of memory: no heap, no strings.
- `build.sh` links a static library, so the linker drops the unused parts of Blood's runtime. That took the program
  from 338 KB to 108 KB; building for size did the rest. The few loops that lost speed are written out as vectors.

## What's missing

- Reverb, dithering, analog pads (sticks act as the direction pad), multitaps, and a second controller or card.
- Bus timing: every instruction takes two cycles, and DMA is instant. Software that measures this will notice.
- Disc swapping, and disc images other than raw 2352-byte sectors.

## Tests

    tests/run.py ./platelet-bench BIOS TESTS_DIR [filter]

compares with console recordings from [ps1-tests](https://github.com/JaCzekanski/ps1-tests).
`platelet-bench FRAMES PREFIX PRESSES [options] GAME` runs without a window at full speed; see `bench.blood`.
