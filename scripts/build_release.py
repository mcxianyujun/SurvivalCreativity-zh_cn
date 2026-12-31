"""Rebuild the pinned localization from the official release JARs + audited source.
No loader, game, or original mod is bundled in the repository itself.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import zipfile
import re

ROOT = Path(__file__).resolve().parents[1]
LANG = "assets/survivalcreativitymod/lang/"
UPSTREAM_EN = "common/src/main/resources/" + LANG + "en_us.json"
RELEASE = "1.3.0+26.4"
HASHES = {
    "fabric": "2eed7f1e59d92df7579b647346552a16a52b847b10d05c77ac1277b05cb1d8eb9687093e196a5f481836a54cdfcc950dcf3f07373fa6de5edb08730ed1bda6a2",
    "neoforge": "12bc1cc59d11e24f2b9eaa7fb487b74870db9017b7ecbda2ffc7395c6fb33fcdb5c2a159cc81c6e5a12707edc4f149577c7f11d03583dfd9f93b055cc96f043e",
}
TOKEN = re.compile(r"%(?:[0-9]+\$)?[sd%]")
TITLE = "SurvivalCreativityMod（生存创想）"
DESC = "在独立创想世界中设计建筑，回到生存世界按全息投影施工。非官方简体中文汉化。"


def digest(path, kind):
    with path.open("rb") as f:
        return hashlib.file_digest(f, kind).hexdigest()


def unique_json(data):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"Duplicate key: {key}")
            result[key] = value
        return result
    return json.loads(data, object_pairs_hook=pairs)


def check_lang(original, english, chinese):
    assert all(english[k] == v for k, v in original.items())
    assert set(english) == set(chinese)
    assert len(original) == 274 and len(english) == 287
    for key, value in english.items():
        localized = chinese[key]
        assert isinstance(localized, str) and localized
        assert TOKEN.findall(value) == TOKEN.findall(localized), key
        assert value.count("\n") == localized.count("\n"), key


def pack_metadata(loader, raw):
    if loader == "fabric":
        obj = unique_json(raw)
        obj["name"], obj["description"] = TITLE, DESC
        obj["contact"]["issues"] = "https://github.com/mcxianyujun/SurvivalCreativity-zh_cn/issues"
        return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode()
    text = raw.decode("utf8")
    assert text.count('displayName="SurvivalCreativityMod"') == 1
    text = text.replace('displayName="SurvivalCreativityMod"', f'displayName="{TITLE}"')
    original = "Plan builds in creative-like imagination mode, then bring them into survival with ghost overlays."
    assert text.count(original) == 1
    updated = text.replace(original, DESC)
    old, new = tomllib.loads(raw.decode("utf8")), tomllib.loads(updated)
    assert old["mods"][0]["modId"] == new["mods"][0]["modId"]
    assert old["mods"][0]["version"] == new["mods"][0]["version"]
    assert old["dependencies"] == new["dependencies"]
    return updated.encode("utf8")


def build(args):
    source, client, output = args.source.resolve(), args.client.resolve(), args.output.resolve()
    assert digest(client, "sha1") == "4c2bf9e253762186ec9d85a4583ace96caa2a82e", "Use official Minecraft 26.4 client"
    output.mkdir(parents=True, exist_ok=True)
    manifests = json.loads((ROOT / "scripts/upstream-source-sha256.json").read_text())
    chinese = (ROOT / "pack" / LANG / "zh_cn.json").read_bytes()
    original = unique_json((source / UPSTREAM_EN).read_bytes())
    license_bytes = (ROOT / "LICENSE").read_bytes()
    notice = (ROOT / "NOTICE.txt").read_bytes()
    patch = ROOT / "patches/localize-hardcoded-text.patch"
    deps = args.classpath_file.read_text(encoding="utf8").strip()
    with tempfile.TemporaryDirectory(prefix="survival-creativity-l10n-") as tmp:
        work = Path(tmp)
        for path, expected in manifests.items():
            src = source / path
            assert digest(src, "sha256") == expected, f"Unexpected upstream source: {path}"
            dst = work / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        subprocess.run(["git", "apply", "--check", str(patch)], cwd=work, check=True)
        subprocess.run(["git", "apply", str(patch)], cwd=work, check=True)
        sources = sorted(work.rglob("*.java"))
        english = (work / UPSTREAM_EN).read_bytes()
        check_lang(original, unique_json(english), unique_json(chinese))
        roots = {p.relative_to(work / "common/src/client/java").with_suffix("").as_posix() for p in sources}
        for loader, jar in (("fabric", args.fabric.resolve()), ("neoforge", args.neoforge.resolve())):
            assert digest(jar, "sha512") == HASHES[loader], f"Wrong original {loader} JAR"
            dst = work / ("classes-" + loader)
            dst.mkdir()
            cp = os.pathsep.join((str(jar), str(client), deps))
            options = ["-proc:none", "--release", "25", "-encoding", "UTF-8", "-cp", cp, "-d", str(dst), *map(str, sources)]
            argfile = work / (loader + ".args")
            assert all('"' not in option for option in options)
            argfile.write_text("\n".join('"' + option.replace("\\", "/") + '"' for option in options), encoding="utf8")
            subprocess.run([str(args.javac.resolve()), "@" + str(argfile)], check=True)
            new = {p.relative_to(dst).as_posix(): p.read_bytes() for p in dst.rglob("*.class")}
            with zipfile.ZipFile(jar) as src:
                assert len(src.namelist()) == len(set(src.namelist()))
                assert not any(n.upper().endswith((".SF", ".RSA", ".DSA", ".EC")) for n in src.namelist())
                old_classes = {n for n in src.namelist() if n.endswith(".class") and n.removesuffix(".class").split("$")[0] in roots}
                assert old_classes == set(new), "Unexpected class set (source/JAR mismatch)"
                assert unique_json(src.read(LANG + "en_us.json")) == original
                metadata = "fabric.mod.json" if loader == "fabric" else "META-INF/neoforge.mods.toml"
                changes = {**new, LANG + "en_us.json": english, LANG + "zh_cn.json": chinese,
                           metadata: pack_metadata(loader, src.read(metadata)),
                           "LICENSE": license_bytes, "LOCALIZATION-NOTICE.txt": notice}
                path = output / f"SurvivalCreativity-{loader}-{RELEASE}-zh_cn-r1.jar"
                with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as target:
                    for entry in src.infolist():
                        data = changes.pop(entry.filename, None)
                        target.writestr(copy.copy(entry), src.read(entry) if data is None else data)
                    for name, data in sorted(changes.items()):
                        info = zipfile.ZipInfo(name, (2026, 12, 31, 0, 0, 0))
                        info.compress_type = zipfile.ZIP_DEFLATED
                        target.writestr(info, data)
                with zipfile.ZipFile(path) as target:
                    assert target.testzip() is None
                    keep = set(src.namelist()) - set(new) - {metadata, LANG + "en_us.json", "LICENSE", "LOCALIZATION-NOTICE.txt", LANG + "zh_cn.json"}
                    assert all(src.read(name) == target.read(name) for name in keep)
                    assert set(target.namelist()) == set(src.namelist()) | {LANG + "zh_cn.json", "LICENSE", "LOCALIZATION-NOTICE.txt"}
                    assert target.read("LICENSE") == license_bytes
                    assert target.read(LANG + "zh_cn.json") == chinese
                print(f"{loader}: {len(new)} recompiled class entries; {len(keep)} untouched entries verified byte-identical")
    packfile = output / f"SurvivalCreativity-{RELEASE}-zh_cn-r1-resourcepack.zip"
    with zipfile.ZipFile(packfile, "w") as z:
        for p in sorted((ROOT / "pack").rglob("*")):
            if p.is_file():
                info = zipfile.ZipInfo(p.relative_to(ROOT / "pack").as_posix(), (2026, 12, 31, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, p.read_bytes())
    with zipfile.ZipFile(packfile) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == {"LICENSE", "NOTICE.txt", "pack.mcmeta", LANG + "zh_cn.json"}
    paths = sorted([packfile, output / f"SurvivalCreativity-fabric-{RELEASE}-zh_cn-r1.jar", output / f"SurvivalCreativity-neoforge-{RELEASE}-zh_cn-r1.jar"])
    (output / "SHA256SUMS.txt").write_text("".join(f"{digest(path, 'sha256')}  {path.name}\n" for path in paths), encoding="utf8")
    print("Verified three release assets, 274 original and 13 added language keys.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "client", "fabric", "neoforge", "classpath-file", "javac", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    build(parser.parse_args())
