#!/usr/bin/env bash
# Real space assets for film.html, fetched at the commits this skill was tested with.
# usage: bash get_space_assets.sh <episode folder>      -> <folder>/assets/ + <folder>/assets/CREDITS.md
# Sources (read references/space-assets.md for what each is for and its license):
#   nasa/NASA-3D-Resources           NASA media: planet/moon maps, Tycho star map, spacecraft GLB models (Draco-compressed)
#   alurubalakarthikeya/NASA-Space-Apps  CC-BY-4.0 Sketchfab models: Saturn 8K map + ring texture, exoplanet impressions
set -euo pipefail
EP="$(cd "${1:?episode folder}" && pwd)"; A="$EP/assets"; C="$HOME/animtools/space-src"; mkdir -p "$A" "$C"
HERE="$(cd "$(dirname "$0")" && pwd)"
fetch() {   # <name> <repo> <commit> <paths...>
  local N="$1" R="$2" P="$3"; shift 3; local D="$C/$N"
  if [ ! -d "$D/.git" ]; then git init -q "$D"; git -C "$D" remote add origin "https://github.com/$R"; fi
  git -C "$D" config core.sparseCheckout true
  git -C "$D" sparse-checkout set --no-cone "$@" >/dev/null
  git -C "$D" fetch -q --depth 1 --filter=blob:none origin "$P" && GIT_LFS_SKIP_SMUDGE=1 git -C "$D" checkout -q FETCH_HEAD 2>/dev/null
}
NASA=11ebb4ee043715aefbba6aeec8a61746fad67fa7; APPS=67d474f05fcefd07bc091beb9ac4a2d7ca95c7c2
fetch nasa nasa/NASA-3D-Resources $NASA \
  "/Images and Textures/Tycho Star Map/Tycho Star Map.jpg" "/Images and Textures/Jupiter/Jupiter.jpg" "/Images and Textures/Saturn/Saturn.jpg" \
  "/Images and Textures/Earth (A)/Earth (A).jpg" "/Images and Textures/Mars/Mars.jpg" "/Images and Textures/Moon/Moon.jpg" \
  "/Images and Textures/Neptune/Neptune.jpg" "/Images and Textures/Saturn - Titan/Saturn - Titan.jpg" "/Images and Textures/Jupiter - Europa/Jupiter - Europa.jpg" \
  "/3D Models/Cassini-Huygens (A)/Cassini-Huygens (A).glb" "/3D Models/Voyager Probe (A)/Voyager Probe (A).glb" "/3D Models/Juno (A)/Juno (A).glb" \
  "/3D Models/Hubble Space Telescope (A)/Hubble Space Telescope (A).glb" "/3D Models/James Webb Space Telescope (A)/James Webb Space Telescope (A).glb" \
  "/3D Models/International Space Station (ISS) (A)/International Space Station (ISS) (A).glb"
fetch apps alurubalakarthikeya/NASA-Space-Apps $APPS "/3D Models/Saturn/" "/3D Models/Jupiter/" "/3D Models/51_pegasi_b/" "/3D Models/kepler_22_b/" "/3D Models/lp_791-18d/"
cp "$C/nasa/Images and Textures/Tycho Star Map/Tycho Star Map.jpg" "$A/stars.jpg"
for p in Jupiter Saturn Mars Moon Neptune; do cp "$C/nasa/Images and Textures/$p/$p.jpg" "$A/$(echo $p | tr A-Z a-z).jpg"; done
cp "$C/nasa/Images and Textures/Earth (A)/Earth (A).jpg" "$A/earth.jpg"; cp "$C/nasa/Images and Textures/Saturn - Titan/Saturn - Titan.jpg" "$A/titan.jpg"
cp "$C/nasa/Images and Textures/Jupiter - Europa/Jupiter - Europa.jpg" "$A/europa.jpg"
cp "$C/nasa/3D Models/Cassini-Huygens (A)/Cassini-Huygens (A).glb" "$A/cassini.glb"; cp "$C/nasa/3D Models/Voyager Probe (A)/Voyager Probe (A).glb" "$A/voyager.glb"
cp "$C/nasa/3D Models/Juno (A)/Juno (A).glb" "$A/juno.glb"; cp "$C/nasa/3D Models/Hubble Space Telescope (A)/Hubble Space Telescope (A).glb" "$A/hubble.glb"
cp "$C/nasa/3D Models/James Webb Space Telescope (A)/James Webb Space Telescope (A).glb" "$A/jwst.glb"; cp "$C/nasa/3D Models/International Space Station (ISS) (A)/International Space Station (ISS) (A).glb" "$A/iss.glb"
cp "$C/apps/3D Models/Saturn/textures/Planet_baseColor.jpeg" "$A/saturn8k.jpg"; cp "$C/apps/3D Models/Jupiter/textures/Material_baseColor.jpeg" "$A/jupiter8k.jpg"
python3 -I "$HERE/extract_rings.py" "$C/apps/3D Models/Saturn/textures/rings_baseColor.png" "$A/rings_strip.png"
for m in 51_pegasi_b kepler_22_b lp_791-18d; do mkdir -p "$A/exo_$m"; cp -r "$C/apps/3D Models/$m/." "$A/exo_$m/"; done
{ echo "# Credits for this episode's assets (paste the CC-BY lines in the video description)"; echo
  echo "- Planet and moon maps, Tycho star map, spacecraft models: NASA 3D Resources (nasa.gov). NASA media, no endorsement implied."
  for m in Saturn Jupiter 51_pegasi_b kepler_22_b lp_791-18d; do L="$C/apps/3D Models/$m/license.txt"; [ -f "$L" ] && echo "- $(grep -A1 'copy paste this credit' "$L" | tail -1)"; done
  echo "- Black hole lensing shader adapted from Shinoo17/black-hole-simulation (MIT)."; } > "$A/CREDITS.md"
ls "$A" | tr '\n' ' '; echo; echo "assets ready: $A"
