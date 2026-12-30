# What fast emulators do, and what Platelet does

Read in December 2026: [DuckStation](https://github.com/stenzek/duckstation),
[PCSX-ReARMed](https://github.com/notaz/pcsx_rearmed), [PCSX-Redux](https://github.com/grumpycoders/pcsx-redux) and
[Beetle PSX](https://github.com/libretro/beetle-psx-libretro) for the PlayStation, and two that made other consoles
run on weak devices: [gpSP](https://github.com/libretro/gpsp) (Game Boy Advance) and
[PPSSPP](https://github.com/hrydgard/ppsspp) (PSP). Only ideas were taken from them, no code.

"Weak devices" says how much a technique would matter on a cheap handheld or an old phone. Nothing was measured on one.

## Processor

| Technique | Who | Platelet | Weak devices |
| --- | --- | --- | --- |
| Recompile the program into native code | all six | yes, for x86-64 | the largest gain of all, but each kind of processor needs its own templates |
| An interpreter that checks the time only at branches | PPSSPP | yes | yes: it's all that runs where there is no recompiler |
| Decode instructions once, and interpret the decoded form | DuckStation, PPSSPP | no: every write to RAM would have to keep it up to date | some, and it costs memory |
| Blocks of code jump straight to each other | all but Beetle PSX | no, through a table | a few percent |
| Keep the console's registers in real ones for a whole block | the four for the PlayStation, PPSSPP | only the last result | yes, above all on ARM, where arithmetic can't use memory. It's also the most complicated part of a recompiler |
| Work out known values while recompiling | the four for the PlayStation, PPSSPP | yes | yes |
| Don't compute what nobody reads, such as flags | PCSX-ReARMed (3D coprocessor), gpSP | the costly flags of the 3D coprocessor are never computed | yes |
| Let the processor's memory protection catch unusual addresses | DuckStation, PPSSPP | no, one comparison each time | little |
| Count more cycles for each instruction, so that the console does less | PCSX-ReARMed: 1.75 instead of 1 | 2 | yes. Even more makes the games themselves slower |
| Replace the BIOS or common functions with native code | PCSX-ReARMed, PPSSPP | only skips the start-up screen | some, for hundreds of lines |

## Waiting

Games spend much of their time waiting for the next picture, and nothing is cheaper than not doing that.

| Technique | Who | Platelet | Weak devices |
| --- | --- | --- | --- |
| A list of waiting loops for each game | gpSP, Beetle PSX | no | needs a list |
| Recognise the exact code of Sony's library | DuckStation, PCSX-ReARMed | not needed | yes |
| Analyse any short loop: does it only look at something, and perhaps count down? | | yes, `Machine.skip_idle` | yes |
| The same question to the GPU with the same registers means waiting | | yes, `Machine.look_at_gpu` | yes: halves the work on loading screens |

## Time

| Technique | Who | Platelet | Weak devices |
| --- | --- | --- | --- |
| Run the processor until the next event instead of moving all devices in step | all six | yes | yes |
| Work out the scanline when a program asks, not 263 times a frame | DuckStation, PCSX-ReARMed | yes | yes |
| Let a device catch up only when a program looks at it | DuckStation, Beetle PSX | sound and timers | yes |

## Picture

| Technique | Who | Platelet | Weak devices |
| --- | --- | --- | --- |
| Draw many pixels at once with vector instructions | DuckStation, PCSX-ReARMed | 16 at a time | yes, but 4 or 8 at a time is what their processors can do |
| Don't draw pictures when the device falls behind | PCSX-ReARMed, gpSP, PPSSPP | no | the best next step: half of a 3D scene's work is drawing |
| Draw on a second processor core | DuckStation, PCSX-ReARMed, Beetle PSX | no | about as much, on devices with a core to spare |
| Skip every other line, or shading and transparency | PCSX-ReARMed | no | a last resort, since it shows |
| No dithering | PCSX-ReARMed (option) | yes | yes |
| Keep textures unpacked | PCSX-ReARMed | no | unclear: it costs memory, and games keep changing their textures |

## Sound, films and discs

| Technique | Who | Platelet | Weak devices |
| --- | --- | --- | --- |
| Mix sound in long batches | PCSX-ReARMed, DuckStation | yes, twice a frame | yes |
| Don't mix voices without volume | PCSX-ReARMed | yes; it still unpacks their samples, which costs about 1% | yes |
| Leave out reverb and smooth sampling | PCSX-ReARMed (options) | no reverb, simple smoothing | yes |
| Skip the empty parts of a film's blocks | PCSX-ReARMed, Beetle PSX | no: with vectors, checking costs as much as it saves | without vectors, yes |
| Read the disc ahead on another thread | DuckStation, PCSX-ReARMed | no | against stutter with slow memory cards, not for speed |

## Tried in Platelet, and not kept

Measured on a PC, with a 3D scene, a menu and a film. The first three may look different on another processor.

- **Longer blocks**, which go on after a branch that isn't taken: 4% less work in the film, 8% more in the 3D scene.
- **Counting the interpreter's instructions by address**, or a loop of its own for code without branches: no gain.
- **Skipping empty rows in films**, or blocks of one colour: under 1%, or more work than before.
- **Three cycles for each instruction:** less work for the emulator, but the games draw fewer pictures.
- **Decoding instructions once:** not built, because every write to RAM would have to clear the decoded form.
