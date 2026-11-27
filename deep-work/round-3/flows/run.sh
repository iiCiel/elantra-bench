#!/bin/sh
# round 3: oil, front brakes and coolant flows, one at a time, each with a 540 s timeout
O=D:/Projects/elantra-bench/deep-work/round-3/flows
cd D:/Projects/elantra-proof/probe
for f in "leak drainplug oil" "brakenoise brakesF brakes" "cold thermostat thermo"; do
  set -- $f
  echo "=== $1 -> $2 -> $3"
  timeout 540 node flow.cjs $O both $1 $2 $3 > $O/flow-$3.log 2>&1; echo "exit $?" >> $O/flow-$3.log
  grep -c "^PASS\|PASS " $O/flow-$3.log; grep "FAIL" $O/flow-$3.log
done
