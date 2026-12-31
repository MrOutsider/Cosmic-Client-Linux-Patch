#!/usr/bin/env python3
"""Apply the Linux/Wine loader workaround to a copy of HeavenMS-localhost-WINDOW.exe.

The client executable is obtained from the first repository, Cosmic-client
(https://github.com/P0nk/Cosmic-client). This script modifies a copy placed in
your game directory.

The Themida-protected client calls its internal memset() to zero the first
0x48 bytes of Wine's WINE_MODREF for ws2_32.dll. That corrupts Wine's module
lookup tree. This patches the plaintext internal memset at VA 0xa61040 so a
call of memset(dest, 0, 0x48) originating from the protected section
(0xc1a000..0xd73000) returns dest without zeroing.
"""
import os
import sys

OFF = 0x661040          # file offset corresponding to VA 0xa61040 (section 0)
SIZE = 0x58
OLD = bytes.fromhex('8b54240c8b4c2404')
# Assembled from patches/memset_skip_ldr_zero.S (60 bytes, padded with 0xCC)
PATCH = bytes.fromhex(
    '837c240c48751b837c24080075148b04242d00a0c1003d0090150073058b442404c3'
    '578b7c24088b44240c8b4c2410fc85c97402f3aa8b4424085fc3'
)

def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} /path/to/HeavenMS-localhost-WINDOW.exe", file=sys.stderr)
        return 2
    exe = sys.argv[1]
    if not os.path.isfile(exe):
        print(f"Target executable not found: {exe}", file=sys.stderr)
        return 1
    data = bytearray(open(exe, 'rb').read())
    if len(data) < OFF + SIZE:
        print("Target is too small / wrong executable.", file=sys.stderr)
        return 1
    cur = bytes(data[OFF:OFF + SIZE])
    if cur[:len(PATCH)] == PATCH:
        print("Already patched.")
        return 0
    if bytes(data[OFF:OFF + len(OLD)]) != OLD:
        print("Unexpected bytes at memset offset 0x%x: %s" % (OFF, bytes(data[OFF:OFF + 16]).hex()))
        print("Make sure you are using HeavenMS-localhost-WINDOW.exe from the Cosmic-client repo.")
        return 1
    backup = exe + '.orig'
    if not os.path.exists(backup):
        open(backup, 'wb').write(data)
        print("Saved original as", backup)
    data[OFF:OFF + SIZE] = PATCH + b'\xcc' * (SIZE - len(PATCH))
    open(exe, 'wb').write(data)
    print("Patched", exe)
    return 0

if __name__ == '__main__':
    sys.exit(main())
