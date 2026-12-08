# Scripts

- `env.sh`：設定編譯環境。`SRC_DIR` = lineage-20.0 原始碼目錄（預設目前目錄），`OUT_DIR` = 輸出目錄（預設 `/var/tmp/los20-out`）。
- `build.sh`：低優先權（nice 19、ionice idle）執行 `m bacon`，`JOBS` 預設 4。
  - 主要版本（SELinux 強制）：`JOBS=4 ./scripts/build.sh`
  - 備用版本（SELinux 寬鬆）：`TRLTE_SELINUX_PERMISSIVE=true JOBS=4 ./scripts/build.sh`

## selinux-audit/
靜態檢查 SELinux 用的小工具（需要 setools：`sesearch`、`seinfo`）：
- `check_real.py`：比對每個 init 服務與 system.img 內實際的檔案標籤，找出沒有 SELinux domain 或 entrypoint 的服務。
  需要 `PRODUCT_OUT`（輸出目錄）、`SYSTEM_RAW_IMG`（非 sparse 的 system.img，可用 `simg2img` 轉出）、`DEBUGFS`。
- `check_services.py`：用 file_contexts 推算的簡化版。
- `check_vendor_init.py`：檢查 vendor init rc 裡的 write/chown/chmod/mkdir/setprop 是否會被 SELinux 擋。
