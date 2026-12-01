# TV Guide Fullscreen 0.1.4 Beta

The GitHub prerelease is tagged `v0.1.4-beta`. Kodi reads version `0.1.4`
from the installer. The published Nexus and Omega feeds use that installer.
[GitHub prerelease](https://github.com/kcook98765/script.tvguide.fullscreen/releases/tag/v0.1.4-beta) · [Kodi repository installation](https://github.com/kcook98765/kcook-lab-repo#repository-installation)

## Qualification

Kodi Lab exercised native Linux Nexus 20.5 and Omega 21.3 with clean
installation, upgrade from 0.1.3 Beta, guide startup, XMLTV import, navigation
and searches. Local playback fixtures covered punctuation, an unavailable
stream and a working alternative. The candidate runtime code was qualified as
`0.1.4~beta6`. The release package changes the manifest version and changelog.
Piers 22 RC2 passed an upgrade and database smoke test and remains a preview.
Matrix 19.5 installed the candidate ZIP successfully and exited during
foreground startup. [Matrix issue #82](https://github.com/kcook98765/script.tvguide.fullscreen/issues/82)

## Changes

- Import duplicate, same-start and overlapping XMLTV records deterministically.
  Keep the previous guide when replacement fails, suppress repeated attempts
  on the same failed cache, and retry temporary database locks after a cooldown.
- Pass database failures back to the guide and search channel punctuation
  literally.
- Match programme titles and subtitles across common Unicode, apostrophe and
  spacing differences while preserving original text and listing restrictions.
- Restore invisible-button help in Default, CatBar and Dark. Verify that
  channel index colours follow the selected skin. [Skin customisation](custom-guide-skins.md)

The original Windows and macOS reload reports, provider playback failures and
title-search conditions need community confirmation.
[XMLTV #97](https://github.com/kcook98765/script.tvguide.fullscreen/issues/97) ·
[Playback #98](https://github.com/kcook98765/script.tvguide.fullscreen/issues/98) ·
[Programme search #86](https://github.com/kcook98765/script.tvguide.fullscreen/issues/86)
