# VI-Patch for Leonida

VI-Patch with **L3 + Circle** as the first-person shortcut, built for compatibility with the **Leonida mod menu**. Targets GTA VI on PS5, title ID `PPSA38500`, game build `01.002.001`.

## v1.9.1

This build is based on [ZiZc3's VI-Patch v1.9.1 release](https://github.com/ZiZc3/VI-Patch/releases/tag/v1.9.1). It includes No Camera Shake, the improved custom radio, color filters and filter strength, gyro aim, freecam, and the newer first-person FOV controls. The resident ELF reads `/data/vi-patch/vipatch.txt` on launch and rereads it when GTA VI starts again.

## Leonida compatibility

- **L3 + Circle** switches first person on foot. **L3 + Square** opens our [Leonida Autoloader](https://github.com/tojala1998/OpenLeonidaLoader/releases) menu.
- The defaults enable First person, Weather fix, Skip intro logos, Close game fix, and Unlock hidden settings. That last option exposes the game's first-person camera and controller settings.
- Keep **No clothing**, **No Vignette**, **No Dark Edges**, **No depth of field**, and **No lens flare** disabled in VI-Patch when Leonida manages them. They share game locations. The supplied configuration also keeps the FPS patches, **120 Hz**, third-person **FOV**, and new optional features disabled by default.
- The ELF honors existing explicit settings. When upgrading from our v1.6 build, set **`FOV=0`** in `vipatch.txt` if it contains the old `FOV=1` entry. The old build ignored this key, and v1.9.1 reads it. The included `vipatch.txt` is a reference profile for first-time setup. Keep your other existing settings and visual presets when merging it.
- Choose one of the ELF or the XML for a game session. The XML carries the matching shortcut for PS Patch System. The ELF includes the upstream resident and menu features.

## Reproduce the release

Run `python build_release.py <new-output-directory>` with Python 3. The script downloads and verifies the pinned upstream v1.9.1 assets, changes the first-person shortcut and defaults, and writes the release assets and SHA-256 checksums. The legacy `src` snapshot is the source of the v1.6 compatibility release.

The v1.9.1 release has passed static checks for hotkeys, defaults, and the documented shared visual and clothing patches. Hardware testing of this release with Leonida is pending.
