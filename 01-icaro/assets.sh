#!/bin/sh
set -eu
base="https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data"
for file in 3dobjs/base.obj rigs/default.mhskel rigs/default_weights.mhw poseunits/face-poseunits.bvh poseunits/face-poseunits.json targets/macrodetails/african-male-young.target
do
  curl -fsSL "$base/$file" -o "${file##*/}"
done
sha256sum -c hashes.txt
