# Security

## Reporting a problem

Please report security problems privately, through
[GitHub's private reporting](https://github.com/cbarth15/platelet/security/advisories/new), and not in a public issue.
If that page doesn't work for you, open an issue that only asks for a private way to talk, without any details.

Say which commit you used and how to reproduce the problem. If a game file is needed, describe how to make one; don't
send games or a BIOS. Only the newest commit on `main` gets fixes.

## What to expect

Platelet is a hobby project without a security audit, and it isn't a sandbox: it runs with all of your user's
permissions. Only open games that you trust.

- `jit.blood` turns a game's code into x86-64 code and jumps into it. That jump is the only use of `std.Unsafe`.
- Every C function that it calls itself is listed in `package.blood`, with the reason.
- It doesn't use the network and doesn't start other programs. It reads the BIOS and the game, and writes memory cards
  (a `.new` file beside the card, renamed over it once it's on disk).
- The test tool in `tests/` is a separate program. It starts `platelet-bench` and has no network access either.

A game that gets out of the emulator, by reading or changing memory or files that it shouldn't, is a security problem.
A game that glitches, hangs or doesn't start is not.
