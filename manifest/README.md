# Manifest

- `trlteduos.xml`：實際用來編譯的 local manifest（放在 `.repo/local_manifests/`）。
  移除用不到的 kernel prebuilts / darwin / 非 ARM webview；加入 apq8084 的裝置樹、sepolicy、顯示/媒體 HAL、bpf 核心，以及 msm8974 audio（apq8084 audio 是指向它的連結）。
- `lineage-20-trlteduos-draft.xml`：初期草稿，僅供參考。

基礎：`repo init -u https://github.com/LineageOS/android.git -b lineage-20.0`（之後 `repo sync -c --depth=1`）。
