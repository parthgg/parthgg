cd /tmp/claude-0/s/405145028845/scratchpad; export SUB=0
for s in $@; do for try in 1 2 3 4; do python3 -u work/film.py $s 24 540 960 16 out/fin >out/fin_$s.log 2>&1; done; echo $s >> out/fin.done; done
