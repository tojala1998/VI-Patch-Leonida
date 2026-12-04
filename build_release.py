"""Build the Leonida companion or L3 + Circle standalone VI-Patch variant."""

import argparse
import hashlib
import io
import struct
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import NamedTuple


VERSION = "v1.9.2"
RELEASE = f"https://github.com/ZiZc3/VI-Patch/releases/download/{VERSION}/"
DIGESTS = {
    "vi-patch.elf": "5b03645fd5d0e152eca5b7cb4bb81b2ab3fa55af9f99ce4ed5082aeacc97ad05",
    "PPSA38500-XML.zip": "fcfc29aa37541281c5a622b9123994ea93c908a82483ffada940b1f465f0da07",
}
GAME_BUILD = "01.002.001"
STANDALONE_DEFAULTS = {
    "First person", "Weather fix", "Skip intro logos", "Close game fix",
    "Unlock hidden settings",
}
COMPANION_DEFAULTS = {"First person"}
STANDALONE_CONFIG = b"vipatch.txt"
COMPANION_CONFIG = b"extras.conf"
BINDING = (
    b"8b0d41a30f0581e10024000081f9002400000f85274dc5fb"
    b"8b0d2da30f0581e10024000081f9002400000f840f4dc5fb"
    b"810d11a30f050024000085c0"
)
CIRCLE_BINDING = BINDING.replace(b"00240000", b"20020000")
CONFIG_HELP = (
    b"First person: R3 + D-pad Right. No clothing: R3 + D-pad Down. "
    b"Freecam: R3 + D-pad Left."
)


class Section(NamedTuple):
    name: int
    address: int
    offset: int
    size: int
    link: int


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def fetch_verified(name):
    request = urllib.request.Request(RELEASE + name, headers={"User-Agent": "VI-Patch-Leonida"})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = response.read()
    if sha256(data) != DIGESTS[name]:
        raise ValueError(f"{name} failed upstream SHA-256 verification")
    return data


def replace_once(data, old, new):
    if data.count(old) != 1:
        raise ValueError(f"Expected exactly one match for {old[:64]!r}")
    return data.replace(old, new, 1)


def string_at(data, start, limit):
    end = data.index(0, start, limit)
    return bytes(data[start:end]).decode("ascii")


def apply_defaults(elf, enabled_groups):
    # The published little-endian x86-64 ELF retains the GROUPS symbol.
    if elf[:6] != b"\x7fELF\x02\x01" or struct.unpack_from("<H", elf, 18)[0] != 62:
        raise ValueError("Unexpected ELF format")
    table = struct.unpack_from("<Q", elf, 40)[0]
    width, count, name_index = struct.unpack_from("<HHH", elf, 58)
    if width != 64 or not count or name_index >= count:
        raise ValueError("Unexpected ELF section table")
    sections = [
        Section(*struct.unpack_from("<I12xQQQI20x", elf, table + i * width))
        for i in range(count)
    ]
    names = sections[name_index]
    by_name = {
        string_at(elf, names.offset + section.name, names.offset + names.size): section
        for section in sections
    }

    symbols = by_name[".symtab"]
    strings = sections[symbols.link]
    symbol = struct.Struct("<IBBHQQ")
    groups = [
        (section, address, size)
        for name, _, _, section, address, size in symbol.iter_unpack(
            elf[symbols.offset:symbols.offset + symbols.size]
        )
        if string_at(elf, strings.offset + name, strings.offset + strings.size) == "GROUPS"
    ]
    if len(groups) != 1:
        raise ValueError("Could not identify the patch defaults table")
    section_index, address, size = groups[0]
    section = sections[section_index]
    first = section.offset + address - section.address
    group = struct.Struct("<QiiQ")
    if not size or size % group.size or not section.offset <= first <= section.offset + section.size - size:
        raise ValueError("Unexpected patch defaults table layout")

    reloc = by_name[".rela.dyn"]
    names_by_address = {
        position: name
        for position, kind, name in struct.iter_unpack(
            "<QQq", elf[reloc.offset:reloc.offset + reloc.size]
        )
        if kind == 8  # R_X86_64_RELATIVE
    }
    text = by_name[".rodata"]
    defaults = {}
    for offset in range(first, first + size, group.size):
        _, previous, entries, _ = group.unpack_from(elf, offset)
        name_address = names_by_address[address + offset - first]
        if previous not in (0, 1) or entries <= 0 or not text.address <= name_address < text.address + text.size:
            raise ValueError("Unexpected patch group entry")
        name = string_at(elf, text.offset + name_address - text.address, text.offset + text.size)
        if name in defaults:
            raise ValueError(f"Duplicate patch group {name!r}")
        defaults[name] = int(name in enabled_groups)
        struct.pack_into("<i", elf, offset + 8, defaults[name])
    required = STANDALONE_DEFAULTS | {
        "120 Hz", "FOV", "60 FPS", "No clothing", "Gyro aim",
        "No Camera Shake", "Custom radio",
    }
    if not required <= defaults.keys():
        raise ValueError("Required compatibility settings are missing")
    return defaults


def build_standalone_xml():
    archive = fetch_verified("PPSA38500-XML.zip")
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        original_xml = bundle.read(f"{GAME_BUILD}/PPSA38500.xml")
    xml = replace_once(original_xml, BINDING, CIRCLE_BINDING)
    xml = replace_once(xml, b"Press R3 + D-pad Right to switch", b"Press L3 + Circle to switch")
    first_person = [
        item for item in ET.fromstring(xml).iter("Metadata") if item.get("Name") == "First person"
    ]
    if len(first_person) != 1 or first_person[0].get("AppVer") != GAME_BUILD:
        raise ValueError("Unexpected XML first-person patch target")
    return xml


def use_companion_config(elf):
    if len(STANDALONE_CONFIG) != len(COMPANION_CONFIG) or elf.count(STANDALONE_CONFIG) != 5:
        raise ValueError("Unexpected upstream configuration file references")
    return elf.replace(STANDALONE_CONFIG, COMPANION_CONFIG)


def build(standalone=False):
    if BINDING.count(b"00240000") != 5:
        raise ValueError("Unexpected first-person binding operands")
    original = fetch_verified("vi-patch.elf")
    variant = bytearray(replace_once(original, BINDING, CIRCLE_BINDING))
    help_text = CONFIG_HELP.replace(b"R3 + D-pad Right", b"L3 + Circle")
    variant = replace_once(variant, CONFIG_HELP, help_text.ljust(len(CONFIG_HELP)))
    if not standalone:
        variant = use_companion_config(variant)
    defaults = apply_defaults(variant, STANDALONE_DEFAULTS if standalone else COMPANION_DEFAULTS)
    if len(variant) != len(original):
        raise ValueError("ELF size changed")

    name = STANDALONE_CONFIG if standalone else COMPANION_CONFIG
    config = "# VI-Patch standalone defaults. 1 = on, 0 = off.\n" if standalone else (
        "# VI-Patch companion for Leonida v0.5b. First person uses L3 + Circle.\n"
        "# Keep the first-person patch off in Leonida when using this shortcut.\n"
        "# Available extras include Gyro aim, No Camera Shake, and Custom radio.\n"
        "# Unlock hidden settings exposes VI-Patch camera and picture rows.\n"
        "# The other patches start off. Leave shared options with Leonida.\n"
    )
    config += "".join(f"{key}={enabled}\n" for key, enabled in defaults.items())
    assets = {"vi-patch.elf": variant, name.decode("ascii"): config.encode("ascii")}
    if standalone:
        assets["PPSA38500.xml"] = build_standalone_xml()
    return assets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--standalone", action="store_true",
        help="build with the L3 + Circle defaults, vipatch.txt, and XML",
    )
    args = parser.parse_args()
    assets = build(standalone=args.standalone)
    assets["SHA256SUMS"] = "".join(
        f"{sha256(data)}  {name}\n" for name, data in assets.items()
    ).encode("ascii")
    args.output.mkdir()
    for name, data in assets.items():
        (args.output / name).write_bytes(data)
    print(assets["SHA256SUMS"].decode("ascii"), end="")


if __name__ == "__main__":
    main()
