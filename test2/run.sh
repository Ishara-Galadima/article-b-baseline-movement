#!/bin/bash
# Runs the test once from start to end. Finished parts are skipped if restarted; the list is created once.
set -e
D=/mnt/project-files/thesis/ro2_published; G=/mnt/project-files/thesis/ro12_test; K=/tmp/keeper_ro2; W=/tmp/v_ro2; export D G K W PYTHONPATH=/root/pd2:$D/stub OMP_NUM_THREADS=2
cd $D; sha256sum -c --quiet LOCK.txt; say() { echo "$(date -u +'%F %H:%M') UTC: $*" >> $D/RUN_LOG.txt; }
mkdir -p $K $W $D/run1
if [ ! -f $K/created ]; then
  [ -e $K/out ] && { say "stopped: an unfinished list exists"; exit 1; }
  I=/mnt/user-data/uploads/PhD-Thesis/RO3_STAGE2_2026-12-24/inputs; mkdir -p $K/in; cp $I/r62_edges.csv.gz $I/r62_incident_actors.txt $D/used_in_earlier_tests.txt $K/in
  (cd $G; python3 -c "import secrets,subprocess,sys; sys.exit(subprocess.run([sys.executable,'generate_cohorts.py','--inputs','$K/in','--out','$K/out','--sealed','$K/sealed','--seed',str(secrets.randbits(60))],stdout=open('$D/run1/CODES.txt','w')).returncode)")
  touch $K/created; say "list created once; not opened"
fi
job() { case $1 in
  s*) c=${1#s}; [ -f $W/c$c.npz ] || (cd $G; python3 score_test.py $K/out/cohort${c}_edges.csv.gz $K/out/cohort${c}_confirmed_incidents.csv $W/t$c.npz && mv $W/t$c.npz $W/c$c.npz);;
  p*) c=${1#p}; [ -f $W/p$c.npz ] || (python3 $D/published.py $K/out/cohort${c}_edges.csv.gz $W/q$c.npz && mv $W/q$c.npz $W/p$c.npz);;
  r*) [ -f $W/$1.npz ] || (cd $G; python3 $D/cert.py $1 $W/x$1.npz && mv $W/x$1.npz $W/$1.npz);; esac > $W/log_$1.txt 2>&1; }
export -f job
printf '%s\n' s1 p1 s2 p2 s3 p3 s4 p4 s5 p5 s6 p6 s7 p7 s8 p8 r42 r52 | xargs -P 3 -I{} bash -c 'job {}'
for c in 1 2 3 4 5 6 7 8; do [ -f $W/c$c.npz ]; [ -f $W/p$c.npz ]; done
[ -f run1/SCORES_LOCK.txt ] || { sha256sum $W/[cp]?.npz > run1/SCORES_LOCK.txt; say "scores locked"; }
sha256sum -c --quiet run1/SCORES_LOCK.txt
[ -e run1/results ] && { say "stopped: already evaluated"; exit 1; }
python3 evaluate.py $W $K/sealed run1/results > run1/RESULT.txt 2>&1; cp $K/sealed/SEALED* run1/; say "list opened, evaluation run once"; touch $W/DONE
