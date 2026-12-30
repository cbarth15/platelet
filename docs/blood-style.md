# What Platelet took from other Blood projects

Read in December 2026. Those projects were read for how they are written, not for code: nothing was copied into
Platelet.

| Project | What it shows, and where | In Platelet now |
| --- | --- | --- |
| Blood itself | `docs/style.md:17` full words by default; `:22` leading-dot matches and exhaustive matches; `:25` `Copy` enums instead of `bool` modes; `:26` `Option` over sentinels, functions split by arm family; `:163` no enum variant called `None`. `pkg/pty/pty.blood:381` a private linear guard with `open` and `close`; `apps/bwc/main.blood:527` `std.os.args_bytes`; `std/sys/fs.blood:1471` durable replacement of a file | Followed for names, matches, enums and `Option` (`mips.blood`, `gte.blood`, `spu.blood`, `machine.blood`). File names go through `std.path.OsPath` and `args_bytes`. Saving a card is written out (`loading.blood`) because `write_durable` adds about 14 KB to this small program |
| nes.blood | One file per chip (`core/src/ppu.blood:62` methods on `Ppu`), SDL in a file of its own (`src/sdl.blood:3`), plain `libs` in `package.blood:17,23` | Followed: companion methods (`Machine.`, `Gpu.`, `Spu.`, `Gte.`), free `priv fn` helpers, and all C bindings in `native.blood`. `libs: ["SDL2"]` is plain too; the two-line `vendor/lib/libSDL2.so` exists because a distro installs the library only as `libSDL2-2.0.so.0`, which Blood can't name in `libs` |
| bloodnes | Plain `libs` (`package.blood:8`); small bare helper functions (`src/cpu.blood:18`) | Followed the small helpers and one binary program. Not followed the bare functions: Platelet writes `pub` or `priv` on every item, as newer code does |
| transfusion | Linear resources with `open` and `close(move)` (`src/transit.blood:92,99,113`); `@derive(cli.Command)` (`src/options.blood:8`) | Followed the resource pattern: `Window` is `linear` with `Window.open` and `Window.close(move w)`. Not the CLI derive: built in a scratch program, it took 472,232 bytes against Platelet's 165,344, so `options.blood` parses its few words by hand |
| blood-phone | `SessionLock` is `linear`, acquired and released by moving it (`src/session.blood:245,251,313`) | Same discipline for the window: `Window` is `linear` and `Window.close(move w)` runs when play ends. A saved card's file is closed before its rename; disc images stay open for the run, as before |
| Hemoglobin | A very large program where 25% of functions are still bare, and `provide` appears in many modules (`window/pipewire.blood:496`) | Not followed for visibility: every Platelet item outside an `extern service` has `pub` or `priv`. `provide` sits at the entry points (`main.blood`, `bench/main.blood`) |
| batatui | Widgets carry their drawing as methods (`src/widgets/selection.blood:96` `List.render`, `Tabs.render`) | Followed for devices and pieces of them: verbs on the struct that owns the data, with `Machine.` when the whole console is needed |
| blood-browser | `pkg/webgl/pool.blood:6,11` linear `Pool` with `Pool.close(move)`; `pkg/netio/files.blood:60` `write_atomic` for files | Followed both ideas. A memory card is written to `<name>.new`, flushed, closed and renamed; a link is followed with `realpath` first so the link stays a link |
| bbox3d | A workspace of packages (`workspace.blood`, `pkg/bbox3d`, `pkg/bbox3d-scene`, `pkg/bbox3d-bench`), tests beside the code (`pkg/bbox3d/threads/step_tests.blood`), a private linear guard (`pkg/bbox3d/threads/solve_stages.blood:38`) | Tests beside the code followed (`*_tests.blood`). Not the many packages: Platelet is one program plus `tests/`, so `blood build` needs no workspace |
| microgpt | One small program with its tests next to it (`src/microgpt.blood`, `src/microgpt_tests.blood`) | Followed: the whole emulator is one package, and every test is in `X_tests.blood` beside `X.blood` |
| clot | System libraries by plain `libs` (`src/package.blood:16`) next to in-tree C sources | Followed the plain `libs`; not the C sources. Platelet's only native code outside Blood is the prebuilt SDL2 library |
| kaiju | Many system libraries by plain `libs` (`package.blood:19`) with C sources of its own | Same: plain `libs`, and no C of Platelet's own. The SDL2 linker script is the one exception |
| bloody-boy | Console core and window as separate packages joined by path (`gui/package.blood:5`, `core/package.blood`) | Not followed: one package keeps the build a single `blood build --opt s --lto full` |

## What Platelet keeps for itself

- `Machine` holds one `#[repr(C)]` struct for each device, defined in the file that works on it.
- `Machine.verb` spans devices; `Device.verb(mut device)` stays local; a free `priv fn` helps both.
- `pub` means used from another file or by a caller; `priv` is the default for helpers.
- Names are full words, hardware names stay, and spellings are British (`colour`).
- Each attribute has its own line; lines stay under 120 columns.
- Numbers that appear twice, or in two halves of a protocol, get a name or an enum; a number used once in a table
  gets a short comment on its arm instead.
- Every array index is masked to its size, which lets the compiler skip bounds checks. The largest arrays come last
  in their structs.
- Tests whose logic is worth keeping live in `X_tests.blood`; the console comparison program lives in `tests/`.
