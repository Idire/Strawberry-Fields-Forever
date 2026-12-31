#!/bin/sh
# Rebuild the board from controller/src. Needs docker, and python with: numba scipy shapely easyeda2kicad pypdf
# usage: controller/build.sh /absolute/scratch/dir      (about 4 minutes; routing can differ slightly between runs)
set -eu
W=$1; HERE=$(cd "$(dirname "$0")" && pwd); S=$HERE/src; export PYTHONPATH=$S
mkdir -p "$W/kl" "$W/ee2" "$W/gerb" "$HERE/jlcpcb"; rm -f "$W/route_state.pkl"
K() { docker run --rm -u root -v "$HERE:/c" -v "$W:/w" kicad/kicad:9.0 sh -c "$1"; }
for c in $(python3 -c "from parts import parts; print(*sorted({p['lcsc'] for p in parts if p['lcsc']}))"); do
  mkdir -p "$W/ee2/$c"; easyeda2kicad --footprint --lcsc_id "$c" --output "$W/ee2/$c/l" --overwrite >/dev/null
done
mkdir -p "$W/old.pretty"; for c in C474954 C441173 C225714 C465408 C41371862 C113236 C2839611 C207842; do cp "$W/ee2/$c/l.pretty/"*.kicad_mod "$W/old.pretty/"; done
K 'cp /usr/share/kicad/symbols/*.kicad_sym /w/kl/; rm -rf /w/ven.pretty; kicad-cli fp upgrade /w/old.pretty -o /w/ven.pretty'
python3 "$S/make_schematic.py" "$W/kl" "$HERE/kicad"; python3 "$S/project.py" "$HERE/kicad/controller.kicad_pro"
K 'cd /c/kicad; kicad-cli sch erc --severity-all --exit-code-violations -o /w/erc.rpt controller.kicad_sch; kicad-cli sch export netlist -o /w/net.net controller.kicad_sch; kicad-cli sch export pdf -o /w/sheet.pdf controller.kicad_sch
   cd /c/src && python3 board_place.py ../kicad /w/ven.pretty /w'
python3 "$S/schematic_pdf.py" "$W/sheet.pdf" "$HERE/schematic.pdf"
for i in 1 2 3 4; do python3 "$S/route.py" "$W" | tail -1; done
K 'cd /c/src && python3 board_finish.py ../kicad /w && python3 project.py ../kicad/controller.kicad_pro && cd ../kicad &&
   kicad-cli pcb drc --severity-error --schematic-parity --exit-code-violations -o /w/drc.rpt controller.kicad_pcb
   kicad-cli pcb export gerbers --no-protel-ext -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask -o /w/gerb/ controller.kicad_pcb
   kicad-cli pcb export drill --format excellon --excellon-separate-th -o /w/gerb/ controller.kicad_pcb'
python3 "$S/export_jlc.py" "$W" "$HERE/jlcpcb"
rm -f "$HERE/jlcpcb/gerbers.zip"; (cd "$W/gerb" && zip -q "$HERE/jlcpcb/gerbers.zip" ./*.gbr ./*.drl)
