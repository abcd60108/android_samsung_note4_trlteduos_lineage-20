# Note 4 SM-N9100 (trlteduos, apq8084) – LineageOS 20+ port notes
Updated 2026-12-05 15:30 (UTC+8)

## Verdict
- Kernel side: VIABLE. apq8084/android_kernel_samsung_apq8084 branch `bpf` (499 commits ahead of lineage-19.1,
  last commit d5d3d2a, 2025-03-03 05:21 UTC+8, Nicholas Magill / Yaroslav Zviezda) has a full eBPF/cgroup-bpf backport,
  ARM eBPF JIT, and a utsname kernel-version spoof for netbpfload (the LOS 21/22 approach).
  Built here for trlteduos: OK (see below).
- Full ROM build on this box: NOT FEASIBLE right now (resources, see below). Not attempted, nothing synced.
- No one has published lineage-20/21/22 device trees for trlte/trlteduos/tblte (GitHub search, XDA, apq8084 org,
  salih4187, FlominatorGD all checked). Nobody has a booting Android 13+ for Snapdragon Note 4.

## Machine resources (this box)
- Build box disks: 125G work disk, 128G system disk
- RAM 15G total, ~6G available (other workloads running), NO swap
- 8 vCPU Xeon, x86_64, sudo available
- Need for LOS20: ~250-350G on one fast volume, 16G RAM min (32G recommended), 10+ h build on 8 cores.

## Kernel build done
- Source: (build box) kernel-bpf (bpf branch, depth 1)
- Toolchain: LineageOS prebuilts gcc 4.9 (android_prebuilts_gcc_linux-x86_arm_arm-linux-androideabi-4.9, lineage-19.1)
  -> (build box) gcc-arm ; shim dir (build box) tc (arm-linux-androidkernel-* -> real binaries, bypasses /usr/bin/python wrapper)
- Cmd: make O=kout ARCH=arm CROSS_COMPILE=arm-linux-androidkernel- apq8084_sec_defconfig VARIANT_DEFCONFIG=apq8084_sec_trlte_chnduos_defconfig SELINUX_DEFCONFIG=selinux_defconfig; make -j6 zImage dtbs
- Result: zImage 6,972,472 B, sha256 384d1105...0f6e -> zImage-trlteduos-bpf
  dtbs apq8084-sec-trlte-chnduos-r00..r13 in (build box) kout/arch/arm/boot/dts
  .config: CONFIG_BPF=y BPF_SYSCALL=y CGROUP_BPF=y BPF_JIT=y SEC_TRLTE_CHNDUOS=y
- NOT a flashable boot.img (needs ramdisk + dtbTool dt.img from a ROM build). Not flash-tested.

## Repos
- apq8084 org: local_manifests (lineage-19.1, trlteduos.xml), android_device_samsung_trlte-common (lineage-19.1),
  android_device_samsung_trlteduos (lineage-19.1), android_kernel_samsung_apq8084 (lineage-19.1, bpf),
  android_hardware_qcom_display/media (lineage-19.1-caf-apq8084), proprietary_vendor_samsung (lineage-19.1),
  android_device_qcom_sepolicy (lineage-19.1-legacy)
- salih4187: android_kernel_samsung_apq8084 (bpf, lineage-19.1), android_vendor_samsung_trlte-common (lineage-19.1, 2026-02),
  manifests_apq8084 (lineage-19.1), hardware_samsung up to lineage-22.1
- FlominatorGD: android_device_samsung_trlte-common-1 (lineage-19.1), trlte releases repo is gone (404);
  gitea mirror gittea.devfl-int.com unreachable (TLS error) from here.
- LineageOS upstream has lineage-20+ for qcom-common, hardware_samsung, timekeep, sepolicy-legacy-um,
  but caf-apq8084 / caf-msm8974 audio/display/media stop at lineage-18.1.
- Draft LOS20 local manifest: manifest/lineage-20-trlteduos-draft.xml

## Remaining work for a real LOS 20 port (on a bigger machine)
1. repo init -u https://github.com/LineageOS/android.git -b lineage-20.0 --git-lfs; repo sync -c --depth=1 -j8 (~80-100G)
2. Port device/samsung/trlte-common + trlteduos 19.1 -> 20 (remove BPF bypass, switch kernel to bpf branch,
   sepolicy-legacy -> legacy-um 20, hwc/gralloc0 shims, audio HAL 7.0, power/lights AIDL changes, VNDK deprecations).
3. Port caf-apq8084 display/media/audio HALs to Android 13 (biggest risk: HWC1 display stack, OMX media).
4. brunch lineage_trlteduos-userdebug; iterate with logcat/last_kmsg on a real device (needs a tester with the phone).

## Expected broken (by analogy with 19.1 and other 3.x-kernel LOS20 ports)
2nd SIM, VoLTE, likely Bluetooth/camera/HW video decode initially, fingerprint (TEE), possible bootloop until
sepolicy/HAL fixed; battery drain on power-off (known apq8084 bug since Oreo).

---
# Phase 2 – full LOS20 build attempt (user said 試試看, 2026-12-05)
## Layout
- Source: <src> (lineage-20.0, repo sync -c --depth=1 COMPLETE ~15:35 UTC+8, ~91G incl .repo)
- Local manifest: <src>/.repo/local_manifests/trlteduos.xml (this repo: manifest/trlteduos.xml) (removes darwin/kernel prebuilts/webview non-arm;
  mingw, android-emulator, qemu-kernel, cuttlefish_prebuilts had to be RE-ADDED – soong needs them)
- Extra: LineageOS/android_hardware_qcom_audio lineage-18.1-caf-msm8974 at hardware/qcom-caf/msm8974/audio (apq8084 audio is symlinks into it)
- OUT_DIR=/var/tmp/los20-out (on / disk). Swap: /var/tmp/los20.swap 16G (sudo swapon). python-is-python3 + AOSP deps apt-installed.
- Env: scripts/env.sh ; build: scripts/build.sh (renice 19, ionice idle, JOBS=4 default) ; logs build*.log
- All edited repos on local branch `los20-port`.
## Fixes so far
1. trlteduos lineage_trlteduos.mk line 17 missing ')' (19.1 tree bug)
2. trlte-common lineage.dependencies trailing comma
3. system.prop: ro.kernel.ebpf.supported=false commented out (using bpf kernel, CONFIG_ANDROID_TREBLE_SPOOF_KERNEL_VERSION=4.9.337)
4. soong analysis passes; kati: hwcomposer.apq8084 needs libskqp_app (fixing)
5. hwcomposer.apq8084: PNG layer-dump (Skia) disabled behind HWC_DUMP_PNG; dropped libskia/libskqp/libpng/libmedia/libhwui deps
6. vendor/lineage: added apq8084 to QCOM_BOARD_PLATFORMS (LOS20 dropped legacy B family)
7. trlte.mk: removed non-existent modules (configstore svc, wifilogd, wlutil, libnetcmdiface, bt conf files, charger res,
   audio_policy.apq8084, libaacwrapper, libautohal, libvolumelistener, libOmxVdecHevc, audio.a2dp.default[apex-only in 13]);
   keymaster 4.0-impl -> 3.0-impl/service (+manifest.xml 3.0); PRODUCT_SOONG_NAMESPACES += hardware/samsung (AdvancedDisplay)
8. vendor mk: libtime_genoff removed from PRODUCT_PACKAGES (copied as blob)
9. host: libncurses.so.5/libtinfo.so.5 -> .so.6 symlinks (old RS clang); kati passes; ninja stage = 106,550 actions
10. (17:25) ninja: generated_kernel_includes failed (3.10 scripts/Makefile.host single-file host progs ignore HOSTLDFLAGS
    -> clang can't find "ld"). Fix: kernel/samsung/apq8084 scripts/Makefile.host add $(HOSTLDFLAGS) to cmd_host-csingle
    (verified headers_install OK). Build running with NINJA_ARGS="-k 0", log build9.log; rerun ./build.sh after it ends.
11. (20:55) legacy wifi HAL hardware/lineage/interfaces/wifi/1.0-legacy: -Wno-error=switch/-return-type in Android.mk (new
    320MHz/EHT enums), service.cpp `#include <math.h>` + `#undef NAN` before wifi.h (math NAN macro vs IfaceType::NAN).
12. sepolicy: device/lineage/sepolicy/qcom/sepolicy.mk applied UM vendor_ M4 renames (hal_perf_default=vendor_hal_perf_default
    etc.) to non-UM platforms -> broke sepolicy-legacy. Added apq8084 to the exclusion filter.
13. (12-07 21:45) vendor/qcom/opensource/power power-8084.c: duplicate kMaxInteractiveDuration/kMaxLaunchDuration with
    power-common.c -> made power-8084.c constants static. build9 (-k 0) failures: kernel headers, wifi legacy x2,
    recovery/vendor sepolicy (M4DEFS), power HAL link – all patched in source; rerun pending build9 end.

## Optimizations (user asked 弄好，加優化, 12-07 22:00) – all in device/samsung/trlte-common (branch los20-port)
| # | Change | File | Revert |
|---|--------|------|--------|
| O1 | dalvik.vm.heapgrowthlimit 256m -> 192m (less per-app RAM on 3GB) | system.prop | set back to 256m |
| O2 | lmkd: ro.lmk.use_psi=false (no PSI on 3.10), use_minfree_levels=true, kill_heaviest_task=true, low_ram=false | system.prop | delete "LOS20 port optimizations" block |
| O3 | dex2oat threads=4, systemui compiler filter=speed | system.prop | same block |
| O4 | less logging: ro.logd.kernel=false, persist.logd.size=256K, profiler err/ulog off | system.prop | same block |
| O5 | zram 533MB -> 1GB (LZ4) | rootdir/etc/fstab.qcom | zramsize=533413200 |
| O6 | after boot: eMMC scheduler cfq -> row, read_ahead 512KB, vm.swappiness=100 | rootdir/etc/init.qcom.rc (boot_completed) | scheduler cfq, drop 2 lines |
| O7 | dexpreopt: system_server speed-profile, preopt extracted APKs, Settings in speed apps (LOS already dexpreopts boot/system) | trlte.mk | delete block |
Not done (risk): no OC/UV, CPU governor untouched (device interactive tuning kept), no package stripping beyond EXCLUDE_SERIF_FONTS.
### 22:10 user: STABILITY FIRST -> reverted O1 (heap back to 256m), O6 (cfq/read_ahead/swappiness untouched), ro.logd.kernel line.
Kept (low risk): O2 lmkd props, O3 dex2oat threads/systemui speed, O4 logd 256K + profiler off, O5 zram 1GB, O7 dexpreopt.
14. (22:35) build10 failures fixed:
   - wifi legacy: add -Wno-return-type (global -Werror=return-type)
   - hwcomposer.apq8084: QClient MPDeathNotifier (needs libmedia IMediaDeathNotifier, not vendor-available) guarded by
     HWC_MEDIA_DEATH_NOTIFIER (off). Effect: secure-mode flag not auto-reset if mediaserver dies during DRM playback.
   - libOmxVdec/Venc/Vdpp: -Wno-int-in-bool-context (CAF code `eState == (A||B||..)`; kept original behaviour)
   - sepolicy: sysfs_disk_stat type removed from A13 platform policy -> defined in sepolicy-legacy/legacy-common/file.te
15. (22:55) A13 global -Werror=int-in-bool-context/-Werror=return-type are appended AFTER local cflags -> fix in source:
   OMX vdec/venc/vdpp `eState == (Loaded||...)` -> `(OMX_STATETYPE)1` (identical value, behaviour kept);
   wifi legacy hidl_struct_util.cpp: __builtin_unreachable() after terminal CHECK(false) (29 funcs);
   hwc_qclient.cpp: #include <binder/Parcel.h> (was pulled in via IMediaDeathNotifier).

## RESULT (2026-12-07 22:48 UTC+8) – build12 BUILD_EXIT=0
- Zip: lineage-20.0-20261207-UNOFFICIAL-trlteduos.zip (646,974,572 B)
  sha256 91f6a4d57d197e5d635d1dc7b6bebe0e451792b33a6ddea9c9d99142f2bde2a3 (also in out dir /var/tmp/los20-out/target/product/trlteduos/)
- boot.img sha256 394a5178...8896 ; recovery.img (Lineage recovery, NOT flashed by zip) sha256 76284351...afe ; SHA256SUMS file alongside
- Android 13 (SDK 33), userdebug, SELinux permissive via cmdline, security patch 2026-02-01, kernel bpf branch + 4.9.337 spoof.
- Zip asserts device trltechn/trlteduos*; flashes system (block) + boot only.
- UNTESTED ON HARDWARE.
- Commits: all edited repos on branch los20-port (see git log in each).
- Swap /var/tmp/los20.swap still active (sudo swapoff /var/tmp/los20.swap && sudo rm it to reclaim 16G).

---
# Phase 3 – SELinux enforcing + power-off drain (user: 先處理 SELinux/關機耗電, 2026-12-08)
## SELinux (now ENFORCING by default)
- trlte-common BoardConfigCommon.mk: `androidboot.selinux=permissive` now only if env TRLTE_SELINUX_PERMISSIVE=true.
  Revert: put back unconditional `BOARD_KERNEL_CMDLINE += androidboot.selinux=permissive`.
- Static audit (scripts in scripts/selinux-audit/ in this repo):
  - check_real.py: every init service vs REAL xattr labels in system.img (debugfs_static) -> domain/entrypoint.
    Found: cpboot-daemon (CP2 / 2nd SIM modem, cbd) – fc only matched /vendor/bin/cbd, image path is /system/vendor/bin/cbd
    -> labelled vendor_file -> no entrypoint -> init would refuse to start it on enforcing. FIX trlteduos/sepolicy/file_contexts
    `/(vendor|system/vendor)/bin/cbd` + cbd_exec gets vendor_file_type.
    drm@1.4-service.clearkey had no domain -> FIX labelled hal_drm_default_exec (trlte-common sepolicy/vendor/file_contexts).
    olsrd (disabled service) has no domain – ignored. sec-sh (deferred initcalls: Wi-Fi + S-Pen driver init!) runs as
    qti_init_shell and that domain may exec vendor toybox + read proc -> OK.
  - HIDL/AIDL HALs in VINTF manifests all have hwservice/service contexts (bogus android.hardware.sensors::ISensorManager entry only).
  - check_vendor_init.py: 1119 vendor_init commands (write/chown/chmod/mkdir/setprop) checked; 21 would be denied, all
    harmless (read-only /system chmods, rootfs /persdata, HMP sched_* proc nodes absent on this kernel, persist.rmnet.mux, /data/.psm.info).
    mount/mount_all run in init (not vendor_init) so /efs /persist mounts are fine; vendor_init can relabel efs types.
  - Device nodes: GPU (kgsl-3d0), video, ion, fb, audio, smd, qseecom, esoc labelled; unlabelled leftovers are legacy/unused.
  - Kernel: policy v30 supported; no kernel-only classes; kernel polcaps only netpeer+open_perms (policy has 4; ignored).
- Kernel fix: security/selinux/hooks.c add "bpf" to SE_SBGENFS (upstream 4ca54d3d "allow per-file labeling for bpffs").
  Without it every pinned BPF object is fs_bpf and network_stack (only allowed fs_bpf_net_*/tethering) is denied.
- Policy still has permissive domains (by design upstream/legacy): rild, su, backuptool, pdt_app, qti-testscripts, vendor-qti-testscripts.
## Power-off battery drain (apq8084, since lineage-15.1)
- Root cause found: drivers/esoc/esoc-mdm-drv.c esoc_msm_restart_handler cold-resets the external MDM on EVERY reboot
  notifier action incl. SYS_POWER_OFF. cm-14.1 (no drain) had CAF fix 31fbe88ed041 "Reset esoc only if the system is
  resetting" (commit msg: reset in shutdown flow powers the mdm on again); lineage-15.1 re-import carried Motorola's revert
  626525dd86 -> MDM PMIC comes back up after AP is off (≈2%/h drain; TWRP/battery-pull don't drain = matches).
- FIX: only notify ESOC_PRIMARY_REBOOT when action == SYS_RESTART. Reboot path unchanged.
  Revert: drop the `if (action == SYS_RESTART)` guard in esoc_msm_restart_handler.
- Unverified on hardware.
## Phase 3 RESULT (2026-12-08 01:10 UTC+8) – build13 (enforcing) + build14 (permissive) both BUILD_EXIT=0
- lineage-20.0-20261208-UNOFFICIAL-trlteduos-ENFORCING.zip  647,072,260 B
  sha256 a3f0e396fe8f921f793410632e673cc238532e58d1d758e34cc326642d3b2441  (MAIN)
- lineage-20.0-20261208-UNOFFICIAL-trlteduos-PERMISSIVE-fallback.zip  646,997,873 B
  sha256 3ee0b8676bf0e088935c08bbdbe7eccb785e76629b1335f279574a6a136ca496 (only difference: androidboot.selinux=permissive)
- Both contain esoc power-off fix + bpffs genfs patch + cbd/clearkey labels. SHA256SUMS-20261208 in artifacts.
- Old lineage-20.0-20261207 zip (permissive, no drain fix) is superseded.
- Post-build recheck (check_real.py on new system.img): only olsrd (disabled) lacks a domain.
- Userdebug: if enforcing boots but something is broken, `adb root && adb shell setenforce 0` works without reflashing (temporary).

---
## Published (2026-12-08)
Source patches, manifest, scripts and notes are in this repository; the flash zips are GitHub Release assets (v20.0-20261208).
