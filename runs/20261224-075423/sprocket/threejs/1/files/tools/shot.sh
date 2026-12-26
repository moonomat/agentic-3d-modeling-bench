# shot.sh out file cam [target] [fov] [clay]
google-chrome --headless=new --no-sandbox --user-data-dir=$(mktemp -d) --use-angle=swiftshader --enable-unsafe-swiftshader --window-size=1000,800 --virtual-time-budget=20000 --screenshot=$1 "http://localhost:8765/tools/view.html?f=/$2&cam=$3&t=${4:-0,.003,0}&fov=${5:-28}&clay=$6" >/dev/null 2>&1
