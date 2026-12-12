# MC-Assets

Central home of the Maria Cacau assets: SVGs, images and fonts, shared by every app (Python today,
Swift later).

> Being set up. Assets and the release package (one zip per kind, attached to each GitHub Release)
> arrive with the first release, `1.0.0`.

## Layout

| Folder | Content |
|---|---|
| `svg/` | Vector icons and illustrations |
| `images/` | Raster images |
| `fonts/` | Font files (only fonts whose license allows redistribution: this repository is public) |

## Using the assets

Each project pins a version and downloads only the kinds it needs from that release, before the
build (a bootstrap script), into a git-ignored folder. A new version reaches a project only when it
bumps the pin in a PR.

## Development

Trunk-based: short branches from `main`, squash merge with the PR title. The title carries the release
type and drives the version: `[KTK-1][MINOR] Feature - Assets: text`
(`MAJOR | MINOR | PATCH | NONE`, or the `no-version` label). Every PR links its evidence.
CI and release come from [Maria-Cacau-Actions](https://github.com/Maria-Cacau/Maria-Cacau-Actions).
