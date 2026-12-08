# Samsung Galaxy Note 4 SM-N9100 (trlteduos) – 非官方 LineageOS 20 (Android 13)

> ⚠️ **這是測試版，還沒有在實機上開機測試過，不保證穩定。**
> 刷機有風險，請先完整備份（一定要包含 **EFS**）。

## 這是什麼
- 目標機型：Samsung Galaxy Note 4 **SM-N9100**（高通 Snapdragon 805 / apq8084，雙卡，代號 `trlteduos`）。
- 系統：LineageOS 20.0 = Android 13（SDK 33），userdebug，安全性更新 2026-02-01。
- 核心：Linux 3.10，apq8084 核心 `bpf` 分支（有 eBPF 回溯移植，並把核心版本偽裝成 4.9.337 給 BPF loader 用）。
- 只支援 trlteduos 系列（刷機檔會檢查 trltechn / trlteduos*）。**不適用** Exynos 版 Note 4。

## 下載
請到 [Releases](../../releases) 下載 `v20.0-20261208`：

| 檔案 | 說明 |
|---|---|
| `lineage-20.0-20261208-UNOFFICIAL-trlteduos-ENFORCING.zip` | **主要版本**，SELinux **強制模式 (enforcing)** |
| `lineage-20.0-20261208-UNOFFICIAL-trlteduos-PERMISSIVE-fallback.zip` | **備用版本**，SELinux **寬鬆模式 (permissive)**。強制版開不了機時用 |
| `boot-enforcing.img` / `boot-permissive.img` | 對應的 boot 映像 |
| `SHA256SUMS-20261208` | 校驗碼 |

兩個 zip 的差別只有 SELinux 模式；兩個都已包含關機耗電的修正。

校驗：
```
a3f0e396fe8f921f793410632e673cc238532e58d1d758e34cc326642d3b2441  ENFORCING.zip
3ee0b8676bf0e088935c08bbdbe7eccb785e76629b1335f279574a6a136ca496  PERMISSIVE-fallback.zip
```

## 功能狀態（依靜態檢查與 19.1 經驗推測，尚未實機驗證）
**預期可用：** 開機、觸控、螢幕、Wi-Fi（舊版 HAL，未測）、音訊、行動數據/通話（第一張 SIM）、USB、充電。

**可能有問題：**
- 第二張 SIM 卡、VoLTE：跟 19.1 一樣不能用（第二張 SIM 的數據機服務 `cbd` 的 SELinux 標籤已修正）。
- 相機：很可能不能用。
- 藍牙耳機/藍牙音訊：很可能不能用（這次編譯沒有包含舊的 `audio.a2dp.default`）。
- 指紋：很可能不能用。
- 硬體影片解碼：有風險，HEVC 解碼器沒有編進去。
- 加密 / keystore：改用 keymaster 3.0，可能有問題。
- 播放受 DRM 保護的影片時，若 mediaserver 當掉，安全模式旗標不會自動重設。

## 這次修正的兩個問題
### 1. SELinux 強制模式
- 拿掉核心命令列的 `androidboot.selinux=permissive`（只有用 `TRLTE_SELINUX_PERMISSIVE=true` 編譯時才會加上）。
- 靜態檢查每個 init 服務：修正第二張 SIM 數據機服務 `cbd` 的檔案標籤（原本只對 `/vendor/bin/cbd`，實際路徑是 `/system/vendor/bin/cbd`），以及 `drm@1.4-service.clearkey` 沒有 domain 的問題。
- 核心修正：讓 bpffs 支援依檔案標籤（否則網路堆疊會被擋）。
- 風險：舊驅動在執行時仍可能被 SELinux 擋下。
  - **開得了機但有功能壞掉**：電腦執行 `adb root && adb shell setenforce 0`，暫時切回寬鬆模式（重開機後恢復），不用重刷。
  - **一直卡在開機畫面**：改刷 PERMISSIVE-fallback 版本。
- 政策裡仍有幾個本來就是寬鬆的 domain（rild、su、backuptool 等），這是上游/舊版政策原本的設定。

### 2. 關機後耗電
- 原因：關機時，外部數據機 (MDM) 驅動 `drivers/esoc/esoc-mdm-drv.c` 會在所有重開機/關機事件中重置 MDM，重置後 MDM 又自己開起來，所以關機後繼續耗電（約每小時 2%）。
  - 沒有這個問題的 Nougat (cm-14.1) 核心有 CAF 修正 `31fbe88ed041`「Reset esoc only if the system is resetting」；Oreo (lineage-15.1) 之後帶回了 Motorola 的還原 `626525dd86`。這跟「從 Oreo 開始才有這個問題」的回報吻合。
- 修正：只有真正重開機 (`SYS_RESTART`) 時才重置 MDM，關機不動它。重開機行為不變。
- 尚未實機驗證：可以關機放幾個小時，看看電量有沒有掉。

## 優化（只保留低風險項目）
| 項目 | 內容 | 還原方法 |
|---|---|---|
| 記憶體回收 | lmkd：`ro.lmk.use_psi=false`、`ro.lmk.use_minfree_levels=true`、`ro.lmk.kill_heaviest_task=true` | 刪除 system.prop 裡的「LOS20 port optimizations」區塊 |
| 編譯 | `dalvik.vm.dex2oat-threads=4`、`dalvik.vm.image-dex2oat-threads=4`、`dalvik.vm.systemuicompilerfilter=speed` | 同上 |
| 紀錄 | `persist.logd.size=256K`、關閉 profiler 錯誤/ulog 回報 | 同上 |
| zram | 533 MB → 1 GB | `fstab.qcom` 改回 `zramsize=533413200` |
| 預先編譯 | system_server 用 speed-profile、預先編譯解出的 APK、Settings 用 speed | 刪除 trlte.mk 裡的區塊 |

沒有做：超頻、降壓、CPU governor 變更、刪除系統 app。
以穩定為優先，已撤回：降低 dalvik heap、I/O 排程 cfq→row、read_ahead、swappiness。

## 刷機步驟
1. 在 **TWRP**（trlteduos 用 3.5 或更新）裡做**完整備份**，**一定要包含 EFS 和 modem**，並把備份複製到電腦。保留現在的 19.1 刷機檔，方便退回。
2. 電量充到 60% 以上。
3. 清除 System、Data、Cache、Dalvik。從 Android 12 升到 13 是全新安裝，建議也做 **Format Data**。
4. 刷 **ENFORCING** zip。
5. 要用 Google 服務的話，接著刷 Android 13 **ARM 32 位元**的 GApps（例如 MindTheGapps 13 arm）。
6. 重開機。第一次開機可能要 5 到 10 分鐘。
7. 如果卡在開機畫面：
   - 先試 PERMISSIVE-fallback zip；
   - 還是不行就用 TWRP 還原備份，或刷回 19.1。

## 自己編譯
1. `repo init -u https://github.com/LineageOS/android.git -b lineage-20.0`，把 `manifest/trlteduos.xml` 放到 `.repo/local_manifests/`，然後 `repo sync -c --depth=1`。
2. 依 `patches/README.md` 套用 `patches/` 裡的補丁。
3. 用 `scripts/build.sh` 編譯（`lunch lineage_trlteduos-userdebug`）。

## 目錄
- `patches/`：我修改過的 11 個 repo 的補丁（裝置樹、核心、HAL、sepolicy）
- `manifest/`：local manifest
- `scripts/`：編譯腳本、SELinux 靜態檢查工具
- `docs/`：完整移植筆記、修正清單、優化與還原方法

## 致謝
- [LineageOS](https://lineageos.org/) 及所有 LineageOS 貢獻者
- apq8084 / trlte 原始維護者，包括 GitHub `apq8084` 組織（19.1 裝置樹、bpf 核心分支）、Nicholas Magill 等
- 高通 (Qualcomm) CAF 的 apq8084 顯示、媒體、音訊程式碼

---

## English

Unofficial **LineageOS 20 (Android 13)** port for the **Samsung Galaxy Note 4 SM-N9100** (`trlteduos`, Snapdragon 805 / apq8084, dual SIM), built on the 3.10 kernel `bpf` branch (eBPF backport, kernel version spoofed to 4.9.337).

> ⚠️ **Test build – NOT boot-tested on a real device. Stability is not guaranteed.** Back up everything first, **including EFS**.

**Downloads** (Release `v20.0-20261208`):
- `...-ENFORCING.zip` – main build, SELinux **enforcing**.
- `...-PERMISSIVE-fallback.zip` – fallback build, SELinux **permissive** (use if the enforcing build bootloops).
- Both include the power-off battery drain fix.

**Likely broken / untested:** 2nd SIM and VoLTE (same as 19.1), camera, Bluetooth audio, fingerprint; HW video decode at risk; keymaster 3.0 (encryption) untested.

**SELinux:** cmdline permissive removed. Fixed missing labels/domains for the 2nd-SIM modem daemon `cbd` and `drm@1.4-service.clearkey`; kernel bpffs per-file labeling added. If it boots but features break: `adb root && adb shell setenforce 0` (temporary). If it bootloops: flash the permissive fallback.

**Power-off drain:** the esoc MDM driver cold-reset the external modem on power-off, which powered it back on. Fix: only cold-reset on `SYS_RESTART` (restores CAF `31fbe88ed041`, which was reverted by Motorola `626525dd86` and carried into the lineage-15.1 re-import). Unverified on hardware.

**Flashing:** TWRP 3.5+ → full backup incl. EFS/modem → wipe System/Data/Cache/Dalvik (Format Data) → flash ENFORCING zip → optional Android 13 ARM 32-bit GApps → reboot.

**Credits:** LineageOS and its contributors; the original apq8084/trlte maintainers (GitHub `apq8084` org, Nicholas Magill et al.); Qualcomm CAF.
