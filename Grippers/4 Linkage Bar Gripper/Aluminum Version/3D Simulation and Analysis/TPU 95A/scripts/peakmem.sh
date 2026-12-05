#!/bin/bash
# Run a command and report the peak resident memory of its freecadcmd and ccx processes (sampled every 0.5 s).
# usage: peakmem.sh LOGFILE CMD ARGS...
LOG=$1; shift
"$@" > "$LOG" 2>&1 &
PID=$!
PEAK_FC=0; PEAK_CCX=0
while kill -0 $PID 2>/dev/null; do
  fc=$(ps -C freecadcmd -o rss= 2>/dev/null | awk '{s+=$1} END {print s+0}')
  cx=$(ps -C ccx -o rss= 2>/dev/null | awk '{s+=$1} END {print s+0}')
  [ "$fc" -gt "$PEAK_FC" ] && PEAK_FC=$fc
  [ "$cx" -gt "$PEAK_CCX" ] && PEAK_CCX=$cx
  sleep 0.5
done
wait $PID; RC=$?
echo "exit $RC; peak RSS: freecadcmd $((PEAK_FC / 1024)) MB, ccx $((PEAK_CCX / 1024)) MB"
exit $RC
