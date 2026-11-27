# round 3 "before" proof on the old index.html (run alone, after the flows)
R=D:/Projects/elantra-bench/deep-work/round-3
cd D:/Projects/elantra-bench
timeout 240 node deep-work/round-2/tools/pick.cjs "237,378 250,382 480,410 500,350 630,330 660,330 330,400 545,400" > $R/pick/before.txt 2>&1; echo "pick exit $?"
cd D:/Projects/elantra-proof/probe
timeout 300 node ext.cjs $R/page/before rear34,side,front34 > $R/page/before.log 2>&1; echo "ext exit $?"
timeout 300 node eng.cjs $R/engine/before tc,intake,exh,top shell > $R/engine/before.log 2>&1; echo "eng exit $?"
