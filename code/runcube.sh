#!/bin/sh
# runcube.sh n D json idx outdir
n=$1; D=$2; J=$3; i=$4; O=$5
mkdir -p $O
python3 "$(dirname "$0")"/enc.py $n $D /tmp/cube_${n}_${D}_$i.cnf --pm --allv --sym --full --star cube=$J:$i 2>/dev/null
s=$(date +%s); timeout ${TO:-200000} ${KISSAT:-kissat} -q /tmp/cube_${n}_${D}_$i.cnf > $O/$i.out 2>&1; rc=$?; e=$(date +%s)
echo "$i rc=$rc time=$((e-s))" >> $O/summary.txt
[ $rc = 20 ] && rm -f /tmp/cube_${n}_${D}_$i.cnf
