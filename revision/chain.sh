cd /mnt/project-files/thesis/article_B/revision; export PYTHONPATH=$PWD:/root/pd2:/root/ph/stub OMP_NUM_THREADS=1 PYTHONWARNINGS=ignore
sha256sum -c --quiet LOCK_STRESS.txt || exit 1; [ -e /root/pb/st ] && exit 1; mkdir -p /root/pb/st/res
python3 gen_stress.py /root/pb/in /root/pb/st/out /root/pb/st/sealed $(python3 -c "import secrets;print(secrets.randbits(60))") > CODES_STRESS.txt || exit 1
echo "$(date -u +'%F %H:%M') UTC: list created once; not opened" >> RUN_LOG_STRESS.txt
seq 1 8 | xargs -P 4 -I{} python3 score_stress.py {} > /root/pb/st/score.log 2>&1
for c in 1 2 3 4 5 6 7 8; do [ -f /root/pb/st/r$c.npz ] || exit 1; done
sha256sum -c --quiet LOCK_STRESS.txt || exit 1; sha256sum /root/pb/st/r?.npz > SCORES_LOCK_STRESS.txt; echo "$(date -u +'%F %H:%M') UTC: scores locked" >> RUN_LOG_STRESS.txt
(cd /root/pb/st/sealed; for f in SEALED*; do grep -q "$(sha256sum $f | cut -d' ' -f1)" /mnt/project-files/thesis/article_B/revision/CODES_STRESS.txt || exit 1; done) || exit 1
echo "$(date -u +'%F %H:%M') UTC: codes match; list opened; evaluation run" >> RUN_LOG_STRESS.txt
seq 1 8 | xargs -P 4 -I{} python3 cells.py st {} /root/pb/st/res > /root/pb/st/cells.log 2>&1; python3 eval_stress.py /root/pb/st/res > RESULT_STRESS.txt 2>&1; echo "$(date -u +'%F %H:%M') UTC: finished" >> RUN_LOG_STRESS.txt; touch /root/pb/st/DONE
