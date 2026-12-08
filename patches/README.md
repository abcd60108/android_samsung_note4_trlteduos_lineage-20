# Patches

用 `git format-patch` 從各 repo 的本機分支 `los20-port` 產生，基準是該 repo 的上游分支（見下表）。
Generated with `git format-patch <upstream>..los20-port`.

| 路徑 / Path | 上游 repo / Upstream | 上游分支 / Branch | 基準 commit / Base | 補丁數 |
|---|---|---|---|---|
| `device/samsung/trlte-common/` | apq8084/android_device_samsung_trlte-common | lineage-19.1 | 6b9d55515f | 2 |
| `device/samsung/trlteduos/` | apq8084/android_device_samsung_trlteduos | lineage-19.1 | f106643fc4 | 2 |
| `device/qcom/sepolicy-legacy/` | apq8084/android_device_qcom_sepolicy | lineage-19.1-legacy | 470e8d88f1 | 1 |
| `device/lineage/sepolicy/` | LineageOS/android_device_lineage_sepolicy | lineage-20.0 | ca9c8a7317 | 1 |
| `hardware/qcom-caf/apq8084/display/` | apq8084/android_hardware_qcom_display | lineage-19.1-caf-apq8084 | 745d632be9 | 1 |
| `hardware/qcom-caf/apq8084/media/` | apq8084/android_hardware_qcom_media | lineage-19.1-caf-apq8084 | 5dc2f13de6 | 1 |
| `hardware/lineage/interfaces/wifi/1.0-legacy/` | LineageOS/android_hardware_lineage_interfaces | lineage-20.0 | 56bf43755b | 1 |
| `vendor/lineage/` | LineageOS/android_vendor_lineage | lineage-20.0 | e855b46998 | 1 |
| `vendor/samsung/` | apq8084/proprietary_vendor_samsung | lineage-19.1 | f7914cd039 | 1 |
| `vendor/qcom/opensource/power/` | LineageOS/android_vendor_qcom_opensource_power | lineage-20.0 | d916de9f7a | 1 |
| `kernel/samsung/apq8084/` | apq8084/android_kernel_samsung_apq8084 | bpf | d5d3d2aa5a | 2 |

## 套用方法 / How to apply
```bash
# 在對應的 repo 目錄內 / inside the matching source repo:
git am /path/to/patches/device/samsung/trlte-common/*.patch
```
一次套用全部 / apply all at once:
```bash
P=/path/to/this-repo/patches
cd <lineage-20.0 source root>
for d in device/samsung/trlte-common device/samsung/trlteduos device/qcom/sepolicy-legacy \
         device/lineage/sepolicy hardware/qcom-caf/apq8084/display hardware/qcom-caf/apq8084/media \
         hardware/lineage/interfaces/wifi/1.0-legacy vendor/lineage vendor/samsung \
         vendor/qcom/opensource/power kernel/samsung/apq8084; do
  (cd "$d" && git am "$P/$d"/*.patch)
done
```
