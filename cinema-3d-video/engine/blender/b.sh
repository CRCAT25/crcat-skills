#!/bin/zsh
# One door to Blender, always through the memory guard (CAP=8 GB by default, one render at a time).
#   b.sh build <shot.py> <out.blend> [seconds]
#   b.sh still <x.blend> <percent> <frame> [...]
#   b.sh clip  <x.blend> <percent> <out.mp4> [first last step]     step 2 = half the frame rate, quarter the wait
B=/Applications/Blender.app/Contents/MacOS/Blender; D=${0:A:h}; G=${GUARD:-${MTN_PROJECTS:-$HOME/ai-video-projects}/_kit/guard.sh}
pgrep -f 'Blender.*-b' >/dev/null && echo "NOTE: another Blender render is running"
case $1 in
  build) $B -b --factory-startup --python-exit-code 3 -P $2 -- ${@:3} 2>&1 | grep -E 'Error|error|SKIP|line |SAVED|Warn' | head -40; [[ ${pipestatus[1]} == 0 ]] || { echo BUILD FAILED; exit 3 } ;;
  still) $G ${CAP:-8} $B -b $2 -P $D/frames.py -- still ${@:3} 2>&1 | grep -E 'FRAME|GUARD|rror|ailed' ;;
  clip)  F=${4:r}_f; rm -rf $F; E=$($B -b $2 --python-expr 'import bpy; s=bpy.context.scene; print("RANGE", s.frame_end, s.render.fps)' 2>/dev/null | grep RANGE); E=(${=E}); ST=${7:-1}
         $G ${CAP:-8} $B -b $2 -P $D/frames.py -- seq $3 ${5:-1} ${6:-$E[2]} $ST $F 2>&1 | grep -E 'FRAME|GUARD|rror|ailed'
         ffmpeg -v error -y -framerate $((E[3] * 1.0 / ST)) -i $F/%05d.jpg -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p $4 && echo CLIP $4 ;;
  *) sed -n 2,6p $0 ;;
esac
