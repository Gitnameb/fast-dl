#!/usr/bin/python3
"""Adds files to this FastDL, and checks those that it has.

    ./fastdl.py add FOLDER --game cstrike --name "My map" --author "Who made it" --link https://...
    ./fastdl.py credit ID --author "Who made it" --link https://...
    ./fastdl.py pack FOLDER        only compresses, in FOLDER/fast-dl
    ./fastdl.py check
    ./fastdl.py list ID
    ./fastdl.py remove ID        or --all, to start empty
    ./fastdl.py move left4dead2/models/old/folder left4dead2/models/new/folder

FOLDER is the mod already unpacked, with materials/, models/, sound/ or maps/ inside. Its files are compressed and go in the folder of the
game, which is named as the one of its server: cstrike, left4dead2, tf, garrysmod... The original ones are not touched. "move" also changes the paths that are inside of the models and materials, so there is no need to compile them again.

ID is the one in content.js. The page only shows the authors.
"""
import argparse
import bz2
import json
import os
import re
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content.js"
FOLDERS = {"materials", "models", "sound", "particles", "maps"}
# What a client may download. Plugins and configuration are of the server, and have no place here.
TYPES = {".vmt", ".vtf", ".mdl", ".vvd", ".vtx", ".phy", ".ani", ".mp3", ".wav", ".ogg", ".pcf", ".bsp", ".ttf", ".png", ".jpg"}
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
    # Several at once, one for each processor.
    with ThreadPoolExecutor() as pool:
        results = list(pool.map(lambda file: bz2.compress(file.read_bytes(), 9), new.values()))
    for target, packed in zip(new, results):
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


def pack(options):
    """In a folder "fast-dl" inside of each one, with its same folders and only what has to be uploaded. The original ones stay as they are."""
    missing = [p for p in options.paths if not p.exists()]
    if missing:
        sys.exit(f"It does not exist: {missing[0]}")
    work, skipped, outputs = {}, [], []
    for path in (p.resolve() for p in options.paths):
        base = path if path.is_dir() else path.parent
        output = base / "fast-dl"
        if output not in outputs:
            outputs.append(output)
        for file in sorted(path.rglob("*")) if path.is_dir() else [path]:
            # Neither what this made before.
            name = file.relative_to(base)
            if not file.is_file() or file.is_symlink() or "fast-dl" in name.parts[:-1]:
                continue
            packed = file.suffix.lower() == ".bz2"
            kind = Path(file.stem).suffix.lower() if packed else file.suffix.lower()
            if kind not in TYPES and not options.all:
                skipped.append(name)
            elif not packed:
                work[output / f"{name}.bz2"] = file
            elif not file.with_suffix("").exists():
                # It was already compressed, and its original is not here.
                work[output / name] = file

    def compress(item):
        target, file = item
        if target.exists() and target.stat().st_mtime >= file.stat().st_mtime:
            return False
        target.parent.mkdir(parents=True, exist_ok=True)
        # With its name once it is complete: one cut short would reach the players.
        part = target.with_name(f"{target.name}.part")
        data = file.read_bytes()
        part.write_bytes(data if file.suffix.lower() == ".bz2" else bz2.compress(data, 9))
        os.replace(part, target)
        return True

    with ThreadPoolExecutor() as pool:
        done = sum(pool.map(compress, work.items()))
    print(f"{done} files compressed, {len(work) - done} already were.")
    for output in outputs:
        files = [f for f in output.rglob("*") if f.is_file()]
        if files:
            print(f"Ready to upload: {output}   {len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.1f} MB")
        old = [f.relative_to(output) for f in files if f not in work] if output.parent in [p.resolve() for p in options.paths] else []
        if old:
            print("These are from before, and their original is not there anymore:\n  " + "\n  ".join(map(str, old)))
    big = [t.name for t in work if t.stat().st_size > 100 << 20]
    if big:
        print("GitHub does not take them, as they are over 100 MB:\n  " + "\n  ".join(big))
    if skipped:
        print("Left out, as they are not for the players. With --all they go too:\n  " + "\n  ".join(map(str, skipped)))


def credit(options):
    items = load()
    find(items, options.id).update(author=options.author, link=safe_link(options.link))
    save(items)


def text_at(data, place):
    return data[place:data.index(b"\0", place)].decode("latin1")


def text_places(data):
    """Where a model keeps its paths: (position of the number that tells where the text is, what that number counts from)."""
    def number(place):
        return struct.unpack_from("<i", data, place)[0]
    places = [(number(208) + 64 * i, number(208) + 64 * i) for i in range(number(204))]  # Materials
    places += [(number(216) + 4 * i, 0) for i in range(number(212))]  # Their folders
    places += [(number(340) + 8 * i + 4, number(340) + 8 * i) for i in range(number(336))]  # Models that it includes
    places += [(348, 0)] if number(352) > 0 else []  # Its .ani
    places += [(number(400) + 20, number(400))] if number(400) > 0 else []  # Its name again, the one that the game reads first
    return [(place, base) for place, base in places if number(place)]


def path_pattern(path):
    """Finds the path in any of the ways in which the game takes it, and not as a part of another one."""
    return re.compile(rb"(?<![\w.-])" + rb"[\\/]+".join(re.escape(p.encode()) for p in path.split("/")) + rb"(?![\w.-])", re.I)


def change_path(text, pattern, new):
    def write(found):
        return new.replace("/", "\\" if b"\\" in found[0] or b"/" not in found[0] and b"\\" in text else "/").encode()
    return pattern.sub(write, text)


def change_model(data, pattern, new):
    """The model with its paths changed. Longer ones do not fit where they were, so they go at the end. And how many it could not change."""
    result, known = bytearray(data), []
    name = data[12:76].split(b"\0")[0]
    known.append((12, 12 + len(name)))
    changed = change_path(name, pattern, new)
    if len(changed) > 63:
        raise ValueError(f"the new path is too long: {changed.decode('latin1')} has {len(changed)} letters, and 63 fit")
    result[12:76] = changed.ljust(64, b"\0")
    if data[:4] == b"IDST":
        if struct.unpack_from("<i", data, 76)[0] != len(data):
            raise ValueError("it does not have the size that it tells")
        for place, base in text_places(data):
            start = base + struct.unpack_from("<i", data, place)[0]
            text = data[start:data.index(b"\0", start)]
            known.append((start, start + len(text)))
            changed = change_path(text, pattern, new)
            if changed != text:
                struct.pack_into("<i", result, place, len(result) - base)
                result += changed + b"\0"
        if len(result) != len(data):
            result += bytes(-len(result) % 16)
            struct.pack_into("<i", result, 76, len(result))
    missed = sum(not any(a <= found.start() < b for a, b in known) for found in pattern.finditer(data))
    return bytes(result), missed


def move(options):
    """In memory first: nothing is written if anything cannot be done."""
    def split(path):
        path = path.replace("\\", "/").strip("/").lower()
        if Path(path).is_absolute() or not re.fullmatch(r"[a-z0-9_]+(/[a-z0-9_ .-]+)+", path) or ".." in path.split("/"):
            sys.exit(f"Write it as GAME/models/folder: {path}")
        game, rest = path.split("/", 1)
        top = next((t for t in ("materials/models/", "models/", "materials/", "sound/") if rest.startswith(t)), None)
        if top is None or rest == top.strip("/"):
            sys.exit(f"It has to be a folder inside of models, materials or sound: {path}")
        return game, top, rest.removeprefix(top)
    (game, top, old), (new_game, new_top, new) = split(options.old), split(options.new)
    if (game, top) != (new_game, new_top):
        sys.exit("It can only move inside of the same game and of the same kind of folder")
    if old == new:
        sys.exit("It is the same folder")
    # A model and its materials go together.
    tops = ("models/", "materials/models/") if top in ("models/", "materials/models/") else (top,)
    files = sorted((ROOT / game).rglob("*.bz2"))
    moves = {f: ROOT / game / t / new / f.relative_to(ROOT / game / t / old) for t in tops for f in files if (ROOT / game / t / old) in f.parents}
    if not moves:
        sys.exit(f"There is nothing in {options.old}")
    # Not among others either: afterwards, nobody would know which was whose.
    taken = [f for f in files if f not in moves and any(ROOT / game / t / new in f.parents for t in tops)]
    if taken:
        sys.exit(f"There is already something there: {taken[0].relative_to(ROOT)}")
    pattern, changes, notes = path_pattern(old), {}, []
    for file in files:
        path, data = file.relative_to(ROOT).as_posix(), bz2.decompress(file.read_bytes())
        changed = data
        try:
            if path.endswith(".vmt.bz2"):
                changed = change_path(data, pattern, new)
            elif path.endswith((".mdl.bz2", ".ani.bz2")) and top != "sound/":
                changed, missed = change_model(data, pattern, new)
                if missed:
                    notes.append(f"{path} names the old folder in {missed} more places, which were not changed")
            elif pattern.search(data):
                notes.append(f"{path} names the old folder, and was not changed")
        except (ValueError, struct.error) as error:
            sys.exit(f"Nothing was moved. {path}: {error}")
        if changed != data:
            changes[file] = bz2.compress(changed, 9)
    for file, target in moves.items():
        print(f"{file.relative_to(ROOT).as_posix()}\n  -> {target.relative_to(ROOT).as_posix()}")
    print(f"{len(moves)} files moved, {len(changes)} changed inside" + (". This was only a trial" if options.dry_run else ""))
    if notes:
        print("Look at these:\n  " + "\n  ".join(notes))
    if options.dry_run:
        return 0
    items = load()
    before = [(item, files_of(item)) for item in items]
    for file, packed in changes.items():
        file.write_bytes(packed)
    # Out of the way first, in case that one folder is inside of the other.
    for file in moves:
        file.rename(file.with_name(file.name + ".moving"))
    for file, target in moves.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        file.with_name(file.name + ".moving").rename(target)
        clean(file)
    for item, had in before:
        for t in tops:
            item["paths"] = [re.sub(f"^{re.escape(f'{game}/{t}{old}')}(?=/|$)", lambda _: f"{game}/{t}{new}", p) for p in item["paths"]]
        item["paths"] += sorted(f.relative_to(ROOT).as_posix() for f in {moves.get(f, f) for f in had} - set(files_of(item)))
    save(items)
    print(f"Plugins and lists of the server that have the old path need the new one: {old} -> {new}")
    return check()


def clean(file):
    """The folders that were left empty."""
    for folder in file.parents:
        if folder == ROOT or any(folder.iterdir()):
            break
        folder.rmdir()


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
        clean(file)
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
    command = commands.add_parser("pack")
    command.add_argument("paths", type=Path, nargs="+")
    command.add_argument("--all", action="store_true", help="also what is not for the players")
    command.set_defaults(run=pack)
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
    command = commands.add_parser("move")
    command.add_argument("old")
    command.add_argument("new")
    command.add_argument("--dry-run", action="store_true", help="only tell what it would do")
    command.set_defaults(run=move)
    options = parser.parse_args()
    return options.run(options)


if __name__ == "__main__":
    sys.exit(main())
