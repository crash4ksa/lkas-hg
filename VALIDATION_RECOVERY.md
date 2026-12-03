# Verification of the full recovery distribution — 2026-11-27

## Provenance and runtime identity

- Materialized the current Library version of `HG_Camera_Free_Beta_v0311.py` and decoded its embedded archive without executing its installer.
- Verified its embedded ZIP SHA256 and all 21 listed payload hashes.
- Constructed the cumulative 29-file runtime from the original read-only payload, manual-test prerequisites, beta prerequisites and the authoritative v0.3.11 payload. Older files are included only where the final build still depends on them; no older controller or firmware replaces the final version.
- All original pre-HG bytes for existing files matched the real Git tree at `1f7233cb983f3c13fdbba47a86f8fbc796ad9211`. All files classified as new were absent from that tree.
- The full upstream release was fetched at that exact commit, bundled locally and successfully cloned back from the bundle. `git fsck --full` completed on the restored checkout.
- Executed the shipped `restore.py --stage` on an empty local directory. It cloned the included base, applied all 29 files, verified original and final hashes, checked all final dependency guards and the cereal schema link, and confirmed the only tracked changes were the intended cumulative files.
- Runtime controller, CarState, fingerprint, PID integration, safety policy and the F4 image retain the exact saved v0.3.11 bytes. The recovery installer and documentation are new.
- F4 length, embedded version, SHA256 and development-key RSA signature passed. The final application remains 72,620 bytes with SHA256 `e3cbea23430d79a976fea2e34a91561b9dcd6ea1ca3080b5d0e76d37fc145cb8`.

## Recovery tests

Nine standard-library unittest cases passed, covering:

- Whole-directory swap and rollback preserve both complete checkouts.
- A power interruption between the two renames restores the original.
- Interruption before any rename preserves the original.
- A failed staging rename immediately restores the original pathname.
- Recovery refuses to replace directories while their runtime is running.
- Path escape/symlink targets are rejected.
- Camera-free beta selection does not require pre-bootstrap 0x250/0x248/0x508.
- Real motion, stale data, conflicting brakes and invalid SAS block selection.
- Running-engine evidence and a released LKAS button are required before beta selection.

These are filesystem/input-gate tests, not a simulated claim of MDPS acceptance.

## Existing controller and native policy

108 tests passed in the unchanged v0.3.11 production-source harness, covering camera-free startup, ESC/HUD forwarding, driver pause and timing credit. These execute Python/controller logic and compiled native safety/forwarding code on the host; no physical ECU was connected. Historical broader test reports and complete build inputs are preserved inside the reference ZIP.

The installed receive DBC parsed as 17 messages / 54 signals. The separate analysis DBC parsed as 20 messages / 62 signals. Every declared signal fits inside its DLC without overlapping another declared signal. The analysis DBC explicitly documents HG 0x164 as eight raw bytes and custom 0x3A0 as DLC8, instead of silently substituting the generic DLC4 VSM or historical DLC6 camera definitions.

## What has not been tested here

- Execution of the new device installer on an actual comma after an AGNOS reflash.
- Actual tmux shutdown/reboot, F4 flashing, relay transitions or recovery after device power loss.
- Physical MDPS torque limits, an independently calibrated counts-to-Nm mapping, or the cause of every previously observed LKAS signal error.
- Driving validation of the reassembled distribution.

The owner previously reported successful zero-speed steering and operation without the stock camera; that is retained as owner-reported evidence, not presented as a new test performed in this workspace.

## Reproduce local checks

```bash
python3 -m unittest discover -s tests -v
python3 restore.py --verify-package
python3 restore.py --stage --stage-dir /tmp/hg-restore-preview/openpilot
```

This stage operation is offline and does not publish CAN. It requires Git and disk space, not a vehicle. Running the packaged ARM64 executables on an x86 workstation is not part of these checks.
