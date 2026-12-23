#!/bin/bash
# film.sh outDir chapter...   films two chapters at a time
O=$1; shift; p=8841; run(){ node record.mjs $1 $2 $O > $O/$1.log 2>&1; }
while [ $# -gt 0 ]; do run $1 $p & [ -n "$2" ] && run $2 $((p+1)) & wait; p=$((p+2)); shift; [ $# -gt 0 ] && shift; done; echo all done > $O/all.log
