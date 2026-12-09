# VI-Patch for Leonida

A VI-Patch companion for the **Leonida mod menu** (by AlexZero) on GTA VI PS5, title ID `PPSA38500`, game build `01.002.001`. **L3 + Circle** switches between first and third person on foot.

## Companion for Leonida v0.5b

The companion uses [ZiZc3's VI-Patch v1.9.5](https://github.com/ZiZc3/VI-Patch/releases/tag/v1.9.5). Its configuration is `/data/vi-patch/extras.conf`, with **First person** as the only enabled default. Your older `vipatch.txt` belongs to the standalone build. The separate file keeps its enabled patches from carrying over when you switch to the companion.

| Extra | How it differs from Leonida v0.5b |
| --- | --- |
| Gyro aim | VI-Patch v1.9.2 adds separate horizontal and vertical sensitivity and inversion. |
| Color filters | The VI-PATCH Picture tab has a dedicated filter selector and strength control. `Unlock hidden settings=1` exposes that tab. |
| No Camera Shake | Covers explosions and fast driving as well as shooting. Leonida documents a recoil-shake control. |
| Custom radio | Plays local FLAC, OGG and WAV as well as MP3. v1.9.3 adds remembered playlist folders with cover art, live track titles, and improved stereo playback. Leonida Player covers local MP3s. |

Keep the first-person patch off in Leonida so VI-Patch owns the camera toggle. Leonida v0.5b opens with **R3 + D-pad Right** by default. Its action hotkeys use **R3 + button**, and its two configurable opening buttons control the menu itself. If you already generated an older `extras.conf`, set `First person=1` there to use **L3 + Circle**.

Leave FPS, 120 Hz, FOV, freecam, resolution, ultrawide, PS5 Pro presets, weather fixes, intro skip, close-game fix, clothing and model swaps, the regional patch, and the shared lens and screen effects off in this profile. Use Leonida's VI-Patches menu for those options. [Leonida v0.5b changelog](https://github.com/tojala1998/OpenLeonidaLoader/releases/download/v0.5b/CHANGELOG.txt)

Existing `extras.conf` settings carry forward. Custom radio stays off by default. Keep VI-Patch Custom radio and Leonida Player/AirPlay in separate sessions until radio coexistence is tested. The companion configuration was checked offline. Running both payloads together on the console has yet to be verified.

## New in v1.9.5

Upstream adds **Explosion dismemberment** and **No criminal profile**, which holds the in-game profile at Professional. Both options default to off in `extras.conf`. The companion reads your existing settings and uses these defaults for options missing from the file.

Leonida v0.5b lists a Criminal profile option. If you use it, leave VI-Patch's No criminal profile off.

## Gore settings

The **Gore dead bodies** toggle and **Dismemberment** slider introduced in v1.9.4 are also available. Both start off. Existing profiles carry forward without a migration. The toggle uses `extras.conf`, and the slider saves its value in `/data/vi-patch/dismrow.txt`. The slider starts at 0 when that file is absent.

Leonida v0.5b also includes Blood & Gore controls. Leave the VI-Patch gore settings off when using those controls. Test the VI-Patch gore settings in a separate session if you want to try them.

## Build

Run `python build_release.py <new-output-directory>` to generate `vi-patch.elf`, `extras.conf`, and the SHA-256 checksums for the companion. Set only the additional options you want in `extras.conf`. The resident ELF reads the file when GTA VI starts.

Run `python build_release.py --standalone <new-output-directory>` for the existing **L3 + Circle** profile, `vipatch.txt`, and optional PS Patch System XML. The standalone profile enables First person, Weather fix, Skip intro logos, Close game fix, and Unlock hidden settings by default. Choose one delivery method per game session.

Both builds verify the official release assets before applying the profile. The `src` snapshot documents the older v1.6 compatibility release.

## Credits

- **[VI-Patch](https://github.com/ZiZc3/VI-Patch)** by [ZiZc3](https://github.com/ZiZc3) and its contributors: the patches this companion packages. The build downloads the official upstream releases.
- **Leonida mod menu** by **AlexZero**: the menu this companion is made to work with.
- **[bizkut](https://github.com/bizkut/OpenLeonidaLoader)**: the open-source reconstruction of the Leonida menu.
- This repository is maintained by tojala1998 and is not affiliated with the authors above.
