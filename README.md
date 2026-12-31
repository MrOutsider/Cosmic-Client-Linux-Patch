# Cosmic v83 client — Linux/Wine loader patch

> **AI/LLM disclosure:** This repository's patch, analysis, and documentation
> were created with the assistance of an AI/LLM coding assistant. Review,
> test, and verify the patch before using it.

This repository contains the small binary patch needed to run the GMS v83
MapleStory client `HeavenMS-localhost-WINDOW.exe` on Linux under Wine.

It does **not** contain the client executable. The client executable, custom
WZ files, and the original installer are provided by the first repository
(the `Cosmic-client` repository):

- Upstream: <https://github.com/P0nk/Cosmic-client>
- Executable used as the patch target: `HeavenMS-localhost-WINDOW.exe` in that repo
- WZ files: `cosmic-wz/` in that repo
- Vanilla files: extracted from `MapleGlobal-v83-setup.exe` in that repo

A typical layout is:

```text
<parent-dir>/
├── Cosmic-client/               # first repo: provides HeavenMS-localhost-WINDOW.exe, cosmic-wz/, setup
├── cosmic-client-linux-patch/   # this repo (patch script + docs)
├── run_client_linux.sh          # launcher bash script (see run_client_example.sh in this repo)
├── game/                        # assembled game directory (patched exe, WZ files, game DLLs)
└── prefix/                      # Wine prefix
```

The launcher bash script, `game/`, and `prefix/` all live next to each other
under the same parent directory.

Follow the Cosmic-client README to build the game directory (copy the
installed vanilla files, replace the WZ files with `cosmic-wz`, remove
`HShield`, `ASPLnchr.exe`, `MapleStory.exe`, `Patcher.exe`, and copy
`HeavenMS-localhost-WINDOW.exe` into the game directory).

## Install the game into the Wine prefix

These steps assume the layout above and that `CCLIENT` points to the first
repository (`Cosmic-client`), which provides the installer, WZ files, and
client executable.

1. Set up the Wine prefix and run the original installer inside it:

   ```sh
   export PREFIX="$PWD/prefix"
   export WINEPREFIX="$PREFIX"
   export WINEDEBUG=-all

   wine "$CCLIENT/MapleGlobal-v83-setup.exe"
   ```

   Install to the default location (`C:\Nexon\MapleStory`). On Linux this
   is:

   ```sh
   export GAMEDIR="$PREFIX/drive_c/Nexon/MapleStory"
   ```

   If Wine's 32-bit system DLLs are missing from the prefix, seed them first:

   ```sh
   cp -a /usr/lib/wine/i386-windows/. "$PREFIX/drive_c/windows/syswow64/"
   ```

2. Delete the anti-cheat and unused original launcher/patcher files:

   ```sh
   # AhnLab HackShield anti-cheat
   rm -rf "$GAMEDIR/HShield"

   # Original launcher / patcher / unpatched client
   rm -f "$GAMEDIR/ASPLnchr.exe"          "$GAMEDIR/MapleStory.exe"          "$GAMEDIR/Patcher.exe"
   ```

   The `HShield` directory is the anti-cheat (it contains HackShield files
   such as `EHSvc.dll` and `V3Hunt.dll`). Removing the entire directory
   removes the anti-cheat. If a root-level `v3hunt.dll` is present, it can
   also be deleted.

3. Replace the vanilla WZ files with the custom `cosmic-wz` files from the
   first repository:

   ```sh
   cp -f "$CCLIENT"/cosmic-wz/*.wz "$GAMEDIR/"
   ```

4. Copy the unpatched client from the first repository and apply the patch:

   ```sh
   cp "$CCLIENT/HeavenMS-localhost-WINDOW.exe" "$GAMEDIR/"
   python3 apply_client_patch.py "$GAMEDIR/HeavenMS-localhost-WINDOW.exe"
   ```

5. Run the client from the installed prefix directory:

   ```sh
   GAME_DIR="$GAMEDIR" ./run_client_example.sh
   ```

   Alternatively, copy the assembled `$GAMEDIR` contents into the sibling
   `game/` directory and run `./run_client_example.sh` with no overrides.

## What the patch fixes

The client is Themida-protected. During startup its protected code calls the
client's own internal `memset` at VA `0xa61040` with:

- destination = Wine's `WINE_MODREF` for `ws2_32.dll`
- value = 0
- size = `0x48`

This zeroes the module's DllBase, name, links, and tree key in Wine's module
loader structures. Wine's red-black module lookup tree becomes corrupted,
which causes:

- a null-pointer crash in `ntdll!loader_init` when the Direct3D worker thread
  is created, and
- `GetProcAddress(winmm, "timeGetTime")` to return `NULL` in `Gr2D_DX8.dll`.

The patch replaces the plaintext internal `memset` at file offset `0x661040`
(VA `0xa61040`) with a routine that ignores `memset(dest, 0, 0x48)` calls
whose return address is inside the protected section `0xc1a000..0xd73000`.
All other `memset` calls behave normally.

No Wine DLL patches are needed; stock Wine 11 works.

## Apply the patch

Requirements: Python 3. The patched file is a copy in your game directory,
never modify the file inside the first repo directly.

```sh
# CCLIENT = path to your clone of the first repo (Cosmic-client)
# GAME    = path to your assembled game directory

# Example: copy the executable from the first repo into your game directory
cp "$CCLIENT/HeavenMS-localhost-WINDOW.exe" "$GAME/"

# Apply the patch
python3 apply_client_patch.py "$GAME/HeavenMS-localhost-WINDOW.exe"
```

The script:

1. verifies the exact original bytes at offset `0x661040`,
2. saves the untouched original as `HeavenMS-localhost-WINDOW.exe.orig` if
   not already present,
3. writes the 60-byte replacement (padded to the original function size with
   `0xCC`).

The replacement assembly is in `patches/memset_skip_ldr_zero.S` for review.

## Run the client

A 32-bit Wine prefix must have the 32-bit system DLLs populated in
`drive_c/windows/syswow64` (Wine 11 on Alpine needs this seeded from
`/usr/lib/wine/i386-windows` in some setups).

See `run_client_example.sh` for a minimal launcher.
