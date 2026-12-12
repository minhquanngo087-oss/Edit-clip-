"""Fresh copy of the test world with cheats on, so every lag run starts from identical terrain.

  python -I prep_world.py     (the game must be closed)
New World (3) is never touched; LagTest is deleted and copied again, and its level.dat is patched: cheats on, creative, flying, 140 blocks high.
"""
import gzip
import os
import shutil
from pathlib import Path

inst = Path(os.environ["APPDATA"]) / "PrismLauncher/instances/Lucky World Invasion"
saves = next(p for p in (inst / "minecraft/saves", inst / ".minecraft/saves") if p.exists())
src, dst = saves / "New World (3)", saves / "LagTest"
assert src.exists(), src
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(src, dst)
dat = dst / "level.dat"
raw = gzip.decompress(dat.read_bytes())
key = b"\x01\x00\x0dallowCommands"                    # TAG_Byte, name length 13
i = raw.index(key) + len(key)
raw = raw[:i] + b"\x01" + raw[i + 1:]
dat.write_bytes(gzip.compress(raw))
assert gzip.decompress(dat.read_bytes())[i] == 1
def setb(name, size, value):                          # overwrite the payload of a unique NBT tag (TAG_Byte size 1, TAG_Int size 4)
    global raw
    j = raw.index(name) + len(name)
    raw = raw[:j] + value + raw[j + size:]


import struct

setb(b"\x03\x00\x08GameType", 4, struct.pack(">i", 1))              # creative
setb(b"\x03\x00\x0eplayerGameType", 4, struct.pack(">i", 1))
setb(b"\x01\x00\x06mayfly", 1, b"\x01")
setb(b"\x01\x00\x06flying", 1, b"\x01")                            # flying from the first tick: no double-tap needed
pos = raw.index(b"\x09\x00\x03Pos\x06\x00\x00\x00\x03") + 11    # three big-endian doubles x, y, z
raw = raw[:pos + 8] + struct.pack(">d", 140.0) + raw[pos + 16:]       # above the canopy (leaves top out near y=115)
dat.write_bytes(gzip.compress(raw))
assert struct.unpack(">3d", gzip.decompress(dat.read_bytes())[pos:pos + 24])[1] == 140.0
print("LagTest ready (cheats on):", sum(f.stat().st_size for f in dst.rglob("*") if f.is_file()) // 1024, "KB")
