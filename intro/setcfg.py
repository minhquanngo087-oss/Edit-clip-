"""Change the Prism instance and options.txt for a lag run (originals are in ../backup_lagtest_20261125).

  python -I setcfg.py jvm "<java args>" | mem <min_mb> <max_mb> | opt key=value ... | mods off|on | show
`mods off` moves Sound Physics Remastered and Sodium Dynamic Lights to mods_off/ (nothing is deleted).
"""
import os, re, shutil, sys
from pathlib import Path

inst = Path(os.environ["APPDATA"]) / "PrismLauncher/instances/Lucky World Invasion"
mc = next(p for p in (inst / "minecraft", inst / ".minecraft") if p.exists())
cfg, opts = inst / "instance.cfg", mc / "options.txt"
HEAVY = ("sound-physics-remastered", "sodiumdynamiclights")


def setkey(path, key, value, sep="="):
    s = path.read_text(encoding="utf-8")
    s = re.sub(rf"^{re.escape(key)}{sep}.*$", f"{key}{sep}{value}", s, flags=re.M) if re.search(rf"^{re.escape(key)}{sep}", s, flags=re.M) else s.rstrip("\n") + f"\n{key}{sep}{value}\n"
    path.write_text(s, encoding="utf-8")


cmd = sys.argv[1]
if cmd == "jvm":
    setkey(cfg, "OverrideJavaArgs", "true"); setkey(cfg, "JvmArgs", '"' + sys.argv[2] + '"')
elif cmd == "mem":
    setkey(cfg, "OverrideMemory", "true"); setkey(cfg, "MinMemAlloc", sys.argv[2]); setkey(cfg, "MaxMemAlloc", sys.argv[3])
elif cmd == "opt":
    for kv in sys.argv[2:]:
        k, v = kv.split("=", 1); setkey(opts, k, v, sep=":")
elif cmd == "mods":
    off = mc / "mods_off"; off.mkdir(exist_ok=True)
    src, dst = (mc / "mods", off) if sys.argv[2] == "off" else (off, mc / "mods")
    for j in list(src.glob("*.jar")):
        if any(h in j.name.lower() for h in HEAVY): shutil.move(str(j), dst / j.name); print("moved", j.name, "->", dst.name)
print("instance:", {k: v for k, v in (l.split("=", 1) for l in cfg.read_text(encoding="utf-8").splitlines() if "=" in l) if k in ("OverrideJavaArgs", "JvmArgs", "OverrideMemory", "MinMemAlloc", "MaxMemAlloc")})
print("options:", {k: v for k, v in (l.split(":", 1) for l in opts.read_text(encoding="utf-8").splitlines() if ":" in l) if k in ("maxFps", "renderDistance", "simulationDistance", "mipmapLevels", "biomeBlendRadius", "ao", "enableVsync")})
print("heavy mods in mods/:", [j.name for j in (mc / "mods").glob("*.jar") if any(h in j.name.lower() for h in HEAVY)])
