export PATH=~/bin:$PATH
export OUT_DIR="${OUT_DIR:-/var/tmp/los20-out}"
export LC_ALL=C
export SOONG_UI_NO_COLOR=1  
cd "${SRC_DIR:-$(pwd)}"   # your lineage-20.0 checkout (default: current dir)
source build/envsetup.sh >/dev/null
