# 優化與還原 / Optimizations and how to revert

全部位於 `device/samsung/trlte-common`（分支 `los20-port`）。

| # | 變更 | 檔案 | 狀態 | 還原方法 |
|---|---|---|---|---|
| O1 | dalvik.vm.heapgrowthlimit 256m → 192m | system.prop | **已撤回**（維持 256m） | — |
| O2 | lmkd：`ro.lmk.use_psi=false`（3.10 沒有 PSI）、`ro.lmk.use_minfree_levels=true`、`ro.lmk.kill_heaviest_task=true`、`ro.config.low_ram=false` | system.prop | 保留 | 刪除「LOS20 port optimizations」區塊 |
| O3 | `dalvik.vm.dex2oat-threads=4`、`dalvik.vm.image-dex2oat-threads=4`、`dalvik.vm.systemuicompilerfilter=speed` | system.prop | 保留 | 同上 |
| O4 | `persist.logd.size=256K`、`profiler.force_disable_err_rpt=1`、`profiler.force_disable_ulog=1` | system.prop | 保留（`ro.logd.kernel=false` 已撤回） | 同上 |
| O5 | zram 533 MB → 1 GB | rootdir/etc/fstab.qcom | 保留 | 改回 `zramsize=533413200` |
| O6 | eMMC 排程 cfq → row、read_ahead 512KB、swappiness 100 | rootdir/etc/init.qcom.rc | **已撤回** | — |
| O7 | dexpreopt：system_server speed-profile、預先編譯解出的 APK、Settings 加入 speed apps | trlte.mk | 保留 | 刪除該區塊 |

沒有做（風險較高）：超頻、降壓、CPU governor 變更、刪除系統套件。

## 其他可還原的變更
- SELinux 強制模式：`device/samsung/trlte-common/BoardConfigCommon.mk` 中，`androidboot.selinux=permissive` 只在 `TRLTE_SELINUX_PERMISSIVE=true` 時加入。
  要永久改回寬鬆：改回無條件加入該行，或直接刷 PERMISSIVE-fallback zip。
- 關機耗電修正：`kernel/samsung/apq8084/drivers/esoc/esoc-mdm-drv.c` 的 `esoc_msm_restart_handler`。
  要還原：移除 `if (action == SYS_RESTART)` 條件。
