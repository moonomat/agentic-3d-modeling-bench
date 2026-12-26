cd /work; export MOONOMAT_TELEMETRY=0
moon run sprocket.moon -o result.glb || exit 1; ls -la result.glb; python3 -I tmp/insp.py result.glb | tail -c 1200
( time timeout 300 moon compare result.glb --target input/scan.glb -o tmp/cmp.webp --resolution 256 --texels 1024 --json tmp/cmp.json ) >tmp/cmp.log 2>&1 &
moon check sprocket.moon --assembly -o tmp/check.glb >tmp/check.log 2>&1 &
moon render result.glb --multi-view -o tmp/r.webp >/dev/null &
moon render result.glb --camera 0.045,0.06,0.075 --lookat 0,0.002,0 --fov 40 --resolution 1400 -o tmp/top.webp >/dev/null &
moon render result.glb --camera -0.03,-0.075,0.05 --lookat 0,0.002,0 --fov 40 --resolution 1400 -o tmp/bot.webp >/dev/null &
moon render result.glb --camera 0.012,0.035,0.045 --lookat 0.008,0.004,0.012 --fov 35 --resolution 1200 -o tmp/close.webp >/dev/null &
wait; cat tmp/check.log; tail -4 tmp/cmp.log; grep -E "summary|deviation\"|fscore\"" tmp/cmp.json
