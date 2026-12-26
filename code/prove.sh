#!/bin/sh
# prove.sh n D json idx outdir : regenerate cube CNF, solve with CaDiCaL emitting LRAT, check with lrat-check
n=$1; D=$2; J=$3; i=$4; O=$5
mkdir -p $O $O/locks
mkdir $O/locks/$i 2>/dev/null || exit 0
C=/tmp/pv_${n}_${D}_$i.cnf; P=/tmp/pv_${n}_${D}_$i.lrat
python3 "$(dirname "$0")"/enc.py $n $D $C --pm --allv --sym --full --star cube=$J:$i 2>/dev/null
h=$(sha256sum $C | cut -c1-64)
s=$(date +%s); timeout ${TO:-200000} ${CADICAL:-cadical} -q --lrat --binary=false $C $P > /tmp/pv_${n}_${D}_$i.log 2>&1; rc=$?; m=$(date +%s)
sz=$(stat -c %s $P 2>/dev/null || echo 0)
if [ $rc = 20 ]; then ${LRATCHECK:-lrat-check} $C $P > /tmp/pv_${n}_${D}_$i.chk 2>&1; v=$(grep -c "^c VERIFIED" /tmp/pv_${n}_${D}_$i.chk); else v=NA; fi
e=$(date +%s)
echo "cube=$i cnf_sha256=$h cadical_rc=$rc solve_s=$((m-s)) lrat_bytes=$sz lrat_verified=$v check_s=$((e-m))" >> $O/proofs.txt
rm -f $C $P
