#!/usr/bin/python3
"""Adds files to this FastDL, and checks those that it has.

    ./fastdl.py add FOLDER --game cstrike --name "My map" --author "Who made it" --link https://...
    ./fastdl.py credit ID --author "Who made it" --link https://...
    ./fastdl.py check
    ./fastdl.py list ID
    ./fastdl.py remove ID        or --all, to start empty

FOLDER is the mod already unpacked, with materials/, models/, sound/ or maps/ inside. Its files are compressed and go in the folder of the
game, which is named as the one of its server: cstrike, left4dead2, tf, garrysmod... The original ones are not touched. ID is the one in content.js. The page only shows the authors.
"""
import argparse
import bz2
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content.js"
FOLDERS = {"materials", "models", "sound", "particles", "maps"}
# What a client may download. Plugins and configuration are of the server, and have no place here.
TYPES = {".vmt", ".vtf", ".mdl", ".vvd", ".vtx", ".phy", ".ani", ".mp3", ".wav", ".pcf", ".bsp"}
START = "// Written by fastdl.py.\nconst CONTENT = "


def load():
    return json.loads(CONTENT.read_text(encoding="utf8").removeprefix(START).rstrip().removesuffix(";"))


def files_of(item):
    return sorted({f for path in item["paths"] for f in (ROOT / path).rglob("*.bz2")} | {ROOT / p for p in item["paths"] if p.endswith(".bz2") and (ROOT / p).exists()})


def save(items):
    CONTENT.write_text(f"{START}{json.dumps(items, indent=2, ensure_ascii=False)};\n", encoding="utf8")


def find(items, name):
    for item in items:
        if item["id"] == name:
            return item
    sys.exit(f"There is no {name}. There are: {', '.join(i['id'] for i in items)}")


def safe_link(link):
    if link and not link.startswith("https://"):
        sys.exit("The link has to start with https://")
    return link


def add(options):
    items, folder = load(), options.folder.resolve()
    safe_link(options.link)
    game = options.game.lower()
    if not re.fullmatch(r"[a-z0-9_]+", game):
        sys.exit("The game is the name of its folder, such as cstrike")
    name = re.sub(r"[^a-z0-9]+", "-", options.name.lower()).strip("-")
    if not name or any(i["id"] == name for i in items):
        sys.exit(f"The name is empty, or there is already one like it: {name}")
    new, skipped = {}, []
    for file in sorted(p for p in folder.rglob("*") if p.is_file() and not p.is_symlink()):
        parts = [p.lower() for p in file.relative_to(folder).parts]
        start = next((i for i, part in enumerate(parts[:-1]) if part in FOLDERS), None)
        if start is None or file.suffix.lower() not in TYPES:
            skipped.append(file.relative_to(folder))
            continue
        # In lower case: where the page is kept, Body.vtf and body.vtf are not the same.
        target = "/".join(parts[start:])
        if target in new:
            sys.exit(f"Twice, with other capital letters: {target}")
        new[target] = file
    if not new:
        sys.exit(f"There is nothing for the game in {folder}")
    taken = [t for t in new if (ROOT / game / f"{t}.bz2").exists()]
    if taken and not options.replace:
        sys.exit("Already here. With --replace they are changed:\n  " + "\n  ".join(taken))
    for target, file in new.items():
        packed = bz2.compress(file.read_bytes(), 9)
        if len(packed) > 95 << 20:
            sys.exit(f"{target} is too big: GitHub takes up to 100 MB for each file")
        output = ROOT / game / f"{target}.bz2"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(packed)
    items.append({"id": name, "name": options.name, "author": options.author, "link": options.link, "paths": [f"{game}/{t}.bz2" for t in new]})
    save(items)
    print(f"{len(new)} files added to {options.name}.")
    if skipped:
        print("Left out, as they are not for the players:\n  " + "\n  ".join(map(str, skipped)))
    if not options.author:
        print("It has no author yet: ./fastdl.py credit", name, '--author "…" --link https://…')
    return check()


def credit(options):
    items = load()
    find(items, options.id).update(author=options.author, link=safe_link(options.link))
    save(items)


def text_at(data, place):
    return data[place:data.index(b"\0", place)].decode("latin1")


def check(_=None):
    """Broken files, parts of other versions and textures that are missing."""
    items, have, problems, notes = load(), {}, [], []
    # Each folder is a game, except those that start with a dot or an underscore.
    games = sorted(d for d in ROOT.iterdir() if d.is_dir() and d.name[0] not in "._")
    everything = [f for game in games for f in game.rglob("*") if f.is_file()]
    for file in everything:
        path = file.relative_to(ROOT).as_posix()
        if path != path.lower():
            problems.append(f"{path}: capital letters")
        if file.suffix != ".bz2":
            problems.append(f"{path}: it is not compressed")
            continue
        try:
            have[path.lower().removesuffix(".bz2")] = bz2.decompress(file.read_bytes())
        except (OSError, ValueError, EOFError):
            problems.append(f"{path}: damaged")
    for path, data in have.items():
        game = path.split("/")[0]
        try:
            if path.endswith(".vmt"):
                for texture in re.findall(r'"?\$(?:basetexture2?|bumpmap|lightwarptexture|selfillummask|phongexponenttexture)"?\s+"?([^"\s]+)', data.decode("latin1"), re.I):
                    texture = texture.replace("\\", "/").lower().strip("/").removesuffix(".vtf")
                    if f"{game}/materials/{texture}.vtf" not in have:
                        notes.append(f"{path} uses {texture}.vtf")
            elif path.endswith(".mdl"):
                count, start, folders, folders_start = struct.unpack_from("<4i", data, 204)
                places = [text_at(data, struct.unpack_from("<i", data, folders_start + 4 * i)[0]) for i in range(folders)]
                for i in range(count):
                    here = start + 64 * i
                    name = text_at(data, here + struct.unpack_from("<i", data, here)[0])
                    if not any(re.sub("/+", "/", f"{game}/materials/{p}/{name}.vmt".replace("\\", "/")).lower() in have for p in places):
                        notes.append(f"{path} uses the material {name}")
                for end, place in ((".vvd", 8), (".dx90.vtx", 16)):
                    part = have.get(path.removesuffix(".mdl") + end)
                    if part is None:
                        problems.append(f"{path}: its {end} is missing")
                    elif part[place:place + 4] != data[8:12]:
                        problems.append(f"{path}: its {end} is of another version")
        except (struct.error, ValueError, IndexError):
            problems.append(f"{path}: it cannot be read")
    listed = {f for item in items for f in files_of(item)}
    problems += [f"{f.relative_to(ROOT)}: it is not in content.js" for f in everything if f.suffix == ".bz2" and f not in listed]
    problems += [f"{i['name']}: no files" for i in items if not files_of(i)]
    print(f"{len(have)} files, {sum(f.stat().st_size for f in everything) / 1e6:.1f} MB")
    for title, lines in (("To fix", problems), ("Not here. It is fine if the game already has them", notes), ("Without author", [i["name"] for i in items if not i["author"]])):
        if lines:
            print(f"{title}:\n  " + "\n  ".join(lines))
    return 1 if problems else 0


def show(options):
    for file in files_of(find(load(), options.id)):
        print(file.relative_to(ROOT).as_posix().split("/", 1)[1].removesuffix(".bz2"))


def remove(options):
    """Git still has them: until the commit, "git checkout ." brings them back."""
    items = load()
    if bool(options.id) == options.all:
        sys.exit("Tell which one, or --all")
    gone = items if options.all else [find(items, options.id)]
    left = [i for i in items if i not in gone]
    kept = {f for item in left for f in files_of(item)}
    for file in {f for item in gone for f in files_of(item)} - kept:
        file.unlink()
        for folder in file.parents:
            if folder == ROOT or any(folder.iterdir()):
                break
            folder.rmdir()
    save(left)
    print("Removed:", ", ".join(i["name"] for i in gone) or "nothing")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    command = commands.add_parser("add")
    command.add_argument("folder", type=Path)
    command.add_argument("--game", required=True)
    command.add_argument("--name", required=True)
    command.add_argument("--author", default="")
    command.add_argument("--link", default="")
    command.add_argument("--replace", action="store_true")
    command.set_defaults(run=add)
    command = commands.add_parser("credit")
    command.add_argument("id")
    command.add_argument("--author", required=True)
    command.add_argument("--link", default="")
    command.set_defaults(run=credit)
    commands.add_parser("check").set_defaults(run=check)
    command = commands.add_parser("list")
    command.add_argument("id")
    command.set_defaults(run=show)
    command = commands.add_parser("remove")
    command.add_argument("id", nargs="?")
    command.add_argument("--all", action="store_true")
    command.set_defaults(run=remove)
    options = parser.parse_args()
    return options.run(options)


if __name__ == "__main__":
    sys.exit(main())
