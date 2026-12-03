# Azera HG — Full Recovery for LKAS 0x248

**Preserved runtime: v0.3.11. Recovery distribution: Full Recovery R1 — November 27, 2026.**

This package preserves the project before the move to SPAS. It includes the complete matching sunnypilot release, its executables and models, 29 cumulative HG integration files, the built Panda F4 application, DBC files, build sources, and verification records. There is no need to install earlier HG versions in sequence or retrieve them from old conversation links. The software can be staged offline from this package; initial device setup and the AGNOS operating system are separate prerequisites.

**The original `HG_Camera_Free_Beta_v0311.py` is an upgrade package, not a clean-install package.** Although its contents are embedded, its `--apply` path requires v0.3.10 to be installed already. This recovery distribution provides a direct installation path using the matching original base, while preserving the existing driving code and firmware. It contains no SPAS changes from the `0x390` experiments.

## 1. Exact version being restored

| Item | Identity |
|---|---|
| Vehicle | Hyundai Azera / Grandeur HG, based on the vehicle messages analyzed in this project |
| sunnypilot | v0.10.1, staging-tici release export |
| Release commit | `1f7233cb983f3c13fdbba47a86f8fbc796ad9211` |
| Source commit associated with the release | `737a6c4236e843034680c951005b38d15815363f` |
| opendbc source | `sunnypilot/opendbc` — `1a1fd1af7f1dbdcaaef733adf4a5901f37cf4858` |
| Panda source | `sunnypilot/panda` — `7eab6fd61bae085e0fd44cccb79dc6451163029e` |
| Target hardware | Original comma three; tici platform; DOS Panda; STM32F413 / F4 |
| Required operating system | **AGNOS 12.8**, as specified by this release's launch scripts |
| Beta vehicle identity | `HYUNDAI_AZERA_HG_LATERAL_BETA` |
| Read-only vehicle identity | `HYUNDAI_AZERA_HG_READ_ONLY` |
| Safety model | `hyundaiHgExperimental` |
| Safety parameter | `12672 = 384 \| 0x1000 \| 0x2000` |
| Firmware | `HG-BETA384-v0.3.11-unknown-DEBUG`, signed with the Panda development key |
| F4 application size | 72,620 bytes |
| Firmware SHA256 | `e3cbea23430d79a976fea2e34a91561b9dcd6ea1ca3080b5d0e76d37fc145cb8` |

This package is **not an AGNOS image** and does not support comma 3X / H7. It leaves the matching base release's bootstub files unchanged. The recovery installer does not issue a direct flashing command; after reboot, the normal `pandad` process loads the Panda application when its signature differs. The original automatic recovery behavior in pandad remains in place, including its handling of Panda boot failures. No physical boot-failure test was performed here.

This is a dedicated HG build. Its fingerprinting path uses passive HG identification and ignores forced fingerprints, cached identification, and VIN/firmware queries. It should not be treated as a general sunnypilot release for other vehicles.

## 2. Project status at the time of this snapshot

- The owner reported that steering worked from zero speed and with the stock LKAS camera disconnected after these changes.
- The 384-count limit and rise/fall rates of 4/6 are development settings, not the result of a completed measurement of the MDPS limits.
- Some attempts still produced disengagement or an LKAS CAN signal error during torque requests. Exceeding the maximum torque was not established as the cause. This archive does not claim that the issue has been resolved or that the build is certified.
- No accurate conversion between requested counts and the motor-torque reading in DiagZone has been established. **Do not equate 384 counts with an assumed Nm value.**
- This recovery package does not change PID gains, timing, or vehicle conditions to test a new fix. It preserves and restores the recorded software state.
- Recovery verification covered files, transactions, DBC definitions, and firmware locally. The new recovery installer was not executed on the owner's comma device from this environment.

## 3. Package contents

| Path | Contents |
|---|---|
| `restore.py` | Stages, installs, and rolls back a complete installation; initially selects READ_ONLY |
| `device_guard.py` | Reads device, Panda, and CAN state before changing the installation or selecting the beta |
| `check_runtime.py` | Passive report of bus topology, forwarding, and inactive transmission |
| `base/sunnypilot-1f7233c.bundle` | Complete original release repository pinned to the exact commit, including models and binaries |
| `payload/` | All 29 HG files needed from the initial read-only integration through v0.3.11 |
| `originals/` | Original base versions of files that existed before the HG changes |
| `manifest.json` | Build identity, limits, file hashes, and hardware requirements |
| `SHA256SUMS` | Hashes of the other package files; detects changed/corrupted contents, but is not an independent publisher signature |
| `dbc/hyundai_azera_hg_receive_only.dbc` | **The unchanged runtime DBC** |
| `dbc/HG_248_v0311_analysis.dbc` | Additional analysis DBC for SavvyCAN, including both speed messages, HUD, and raw VSM data |
| `docs/CAN_SIGNALS.csv` and `.json` | Index of 20 messages and 62 documented/raw signals, including bit positions, sizes, factors, and offsets |
| `tools/` | Original reporting, monitoring, and verification utilities; these are not the old upgrade installers |
| `reference/HG_Camera_Free_Beta_v0311.py` | Original standalone upgrade file, preserved for reference only |
| `reference/v0311_sources_and_historical_tests.zip` | Sources and historical evidence, including the complete F4 build sources and gateway/timing changes |
| `VALIDATION_RECOVERY.md` | Verification results for the new recovery distribution |

The package does not contain the device's personal `/data/params`, SSH/Wi-Fi credentials, Dongle ID, trip recordings, camera-position calibration, or operating-system image. Recovery preserves device data that is still present. A complete reformat requires initial device setup and calibration again.

## 4. Required wiring

| Logical Panda bus | Connection | Bit rate |
|---|---|---|
| CAN0 | Original vehicle network, CAR | 500 kbit/s |
| CAN2 | MDPS branch isolated from the vehicle network | 500 kbit/s |
| CAN1 | Unused; stock LKAS camera disconnected | Not required for operation |

The harness relay reconnects CAN0 and CAN2 when it returns to its bypass position. During an HG session, the gateway separates the branches and forwards traffic in firmware. Forwarding remains active under the HG safety profile even when the LKAS button has not been pressed. Do not move MDPS to CAN1: CAN1 is not the relay branch that reconnects it to the vehicle.

Preserve the original MDPS power, ground, and ignition wiring, along with the CAN-H/CAN-L connections and termination that worked in the tested setup. Turn power off before changing wiring. The package does not correct missing termination or a reversed pair. A 60 km/h reading in DiagZone does not mean the original CAN0 speed or comma's measured vehicle speed has become 60 km/h.

“Stock LKAS camera” means the vehicle's original/retrofitted camera that transmitted `0x248` and `0x508`. **The comma device's own road camera is still required for steering.** With the stock camera disconnected, its original LKAS function will not return when comma is switched off.

## 5. Recovery after reformatting the device

### Prerequisites

1. Use an original comma three running **AGNOS 12.8**. If `/VERSION` differs, the installer stops without attempting to change the operating system. Do not assume this frozen release is compatible with another AGNOS version.
2. Complete initial device setup, boot a working openpilot/sunnypilot installation, and enable SSH. Installation requires live Panda state to confirm DOS hardware and inactive controls. The exact sunnypilot release is already included in this ZIP; the currently installed software does not have to be at the matching commit.
3. Allow approximately **2 GiB of free space after extracting the ZIP**. Staging creates a complete checkout and preserves the previous installation. Also account for the ZIP and its extracted contents when planning space before transfer.
4. Run installation while stationary, in P, with the brake held and LKAS disengaged. If power remains available with ignition off, installation may also run in a confirmed offroad session. Switching ignition off is unnecessary when fresh P/brake/zero-speed evidence is available.
5. Turn JoystickDebugMode off. Disconnect any ESP32 or other transmitter competing with comma on `0x248` or `0x3A0`. Do not run the SavvyCAN SPAS experiment during recovery.

### Transfer from Windows PowerShell

After downloading the ZIP to Downloads:

```powershell
scp "$env:USERPROFILE\Downloads\Azera_HG_248_Beta_v0.3.11_Full.zip" comma@192.168.3.151:/data/
```

From Termux, after granting storage permission and placing the ZIP in Downloads:

```bash
scp ~/storage/downloads/Azera_HG_248_Beta_v0.3.11_Full.zip comma@192.168.3.151:/data/
```

The IP address is the device address used during this project; change it if necessary. `~/storage/downloads` is a Termux path, not a Windows path.

### Extract and verify

In a separate SSH shell on comma, outside the application's tmux session:

```bash
cd /data &&
python3 -m zipfile -e /data/Azera_HG_248_Beta_v0.3.11_Full.zip /data &&
python3 /data/Azera_HG_248_Beta_v0.3.11_Full/restore.py --verify-package
```

Success prints `PACKAGE_OK`. This checks package contents without sending CAN or changing the running installation.

### Clean installation, then reboot

```bash
cd /data &&
python3 /data/Azera_HG_248_Beta_v0.3.11_Full/restore.py --install &&
sudo reboot
```

The installer creates the matching checkout locally from the bundled repository, applies all 29 files, verifies their original and final hashes, checks device state, and stops the application launcher. It preserves the previous installation at `/data/hg-248-previous-<timestamp>` and places the new installation at `/data/openpilot`.

It preserves the old HG state, initially selects **READ_ONLY** for the new installation, pauses automatic updates, and invalidates activation markers for an already-staged update. It does not delete the old installation, recordings, or calibration, and it does not send a torque command. Keep the extracted recovery package outside `/data/openpilot`, because that directory will be replaced.

If a command fails, `&&` prevents the following reboot. Do not replace the chained commands with independent lines that reboot after a failed installation. Preserve the complete error output; do not use historical upgrade installers to bypass a failed check.

SSH normally disconnects after `sudo reboot`. Wait for startup and reconnect. Loading the new Panda application may add time to the first boot. **Dashcam mode at this stage is intentional.**

### Select the beta after the first reboot

Start the engine, remain in P with the brake held, and leave the LKAS button released. Keep OffroadMode and JoystickDebugMode off, and turn Enable openpilot on. Wait for passive HG identification, then run:

```bash
python3 /data/Azera_HG_248_Beta_v0.3.11_Full/restore.py --enable &&
sudo reboot
```

This checks the loaded F4 signature, HG identification, and original vehicle inputs. It does not require a camera or `0x250` before the neutral request generator starts; v0.3.11 already addresses that circular startup dependency. **Subsequent active torque still requires genuine, valid, fresh `0x250` feedback, approval from both host and Panda, and a new physical button press.** Selecting the beta does not engage steering torque.

### Check operation after the second reboot

Remain in P with the brake held and do not press LKAS:

```bash
python3 /data/Azera_HG_248_Beta_v0.3.11_Full/restore.py --check-buses --seconds 8
```

This reader sends no CAN. It observes the already-running beta, including its neutral `0x248` requests and forwarding. Genuine, healthy MDPS feedback is required at this stage. Reports are saved under `/data/azera-hg-beta-state/logs/`. A passing report confirms the observed messages and forwarding; it does not measure maximum torque or establish that the earlier disengagement problem has been resolved.

Do not force the fingerprint or bypass a CAN/MDPS error if this check fails. MOCK means passive identification did not collect the required signature. Having HG files installed does not by itself prove that vehicle data is arriving.

### Stage and inspect on a Linux computer without a vehicle

```bash
python3 restore.py --verify-package
python3 restore.py --stage --stage-dir /tmp/hg-restore-preview/openpilot
```

This creates a complete checkout and verifies files without connecting to a vehicle. The bundled executables target ARM64/AGNOS. A failure to load those executables or libraries on an x86 workstation does not demonstrate a problem with the vehicle port.

## 6. Disable, roll back, or recover

Display installation and selection state:

```bash
python3 /data/Azera_HG_248_Beta_v0.3.11_Full/restore.py --status
```

Select READ_ONLY for the next boot while stationary and disengaged:

```bash
python3 /data/Azera_HG_248_Beta_v0.3.11_Full/restore.py --disable && sudo reboot
```

**`--disable` does not instantly cancel ongoing steering torque.** It changes the next session's selection. Disengage with the button first, then run the command while parked.

Restore the software installation that existed before recovery:

```bash
python3 /data/Azera_HG_248_Beta_v0.3.11_Full/restore.py --rollback && sudo reboot
```

Rollback retains the removed HG checkout instead of deleting it, then restores the previous checkout and HG state. Any restored HG selection remains disabled, and updates remain paused until the previous installation has been reviewed. If that installation expects different wiring, restore its matching wiring with power off before using it. Rolling back to an installation created after a reformat cannot recover data erased by the reformat.

If power is lost or the operation stops during a directory swap, the transaction is recorded at `/data/azera-hg-recovery-state/journal.json`. With the vehicle parked, the application stopped, and an SSH shell available:

```bash
python3 /data/Azera_HG_248_Beta_v0.3.11_Full/restore.py --recover && sudo reboot
```

`--recover` rolls back an interrupted transaction; it does not attempt to complete steering activation. It refuses to replace a directory while a runtime is executing from it. If the program has restarted and there is no interrupted installation, use `--status` and `--rollback` instead.

If installation stops after shutting down tmux but before moving files, the display may remain stopped. This does not necessarily mean SSH has failed. Inspect `--status`, address the error, and reboot. Do not manually delete backup directories before confirming recovery has succeeded.

The previous DisableUpdates value is recorded in `/data/azera-hg-recovery-state/update-settings.json`. Updates are paused because independently replacing sunnypilot or Panda firmware breaks this package's version pairing. Keep automatic updates disabled while relying on this frozen build.

## 7. Data flow

1. Panda receives original vehicle traffic on CAN0 and MDPS feedback on CAN2.
2. The safety profile forwards permitted traffic between the branches, modifying only the two speed copies sent toward MDPS.
3. Passive fingerprinting identifies HG from original traffic without diagnostic queries or a stock camera dependency.
4. CarState reads actual wheel speed, steering angle, gear, pedals, door/belt state, buttons, and measured driver torque.
5. Comma's road camera and path planner produce the normal steering demand. `latcontrol_hg.py` uses PID and prevents integral accumulation while steering is paused or inactive.
6. CarController converts normalized torque output to counts. The HG Controller then applies ramps, limits, and state logic before encoding `0x248`.
7. Panda independently checks the request, counter, timing, inputs, and torque limits before permitting CAN2 transmission. Host checks do not replace firmware checks.
8. `0x250` and `0x2B0` provide feedback. A TX echo indicates TXOK from the CAN controller; it does not prove ECU-level acceptance or a particular mechanical torque output.

In logs, sources 0/1/2 are physical RX; 128/129/130 are accepted TX echoes for the corresponding buses; and 192/193/194 are rejected TX echoes. A rejected `0x248` on source 194 disarms the host and requires a new physical press. The host does not continue requesting torque on the assumption that rejection was harmless.

## 8. Forwarding policy

| Source/message | Behavior under the current HG profile |
|---|---|
| CAN0 → CAN2 | Original messages are forwarded except for the exclusions below |
| `0x316` and `0x4F0` from CAN0 | A private copy with a speed floor goes to CAN2; the original RX data remains unchanged |
| `0x164` from CAN0 | All eight original bytes are forwarded unchanged to CAN2 only |
| `0x220` from CAN0 | Forwarded unchanged to CAN2 through the normal forwarding path |
| `0x250`, `0x165`, `0x5E4` on CAN0 | Not forwarded toward MDPS; the expected source is the isolated MDPS branch |
| `0x248`, `0x340`, `0x390` from any source | Not forwarded; comma owns the bounded replacement `0x248` producer |
| `0x3A0` from any source | Not forwarded; comma's own display message is sent only on CAN0 |
| `0x508`, `0x53E` on CAN0/2 | Not forwarded; beta operation does not depend on the stock camera |
| CAN2 → CAN0 | Original MDPS data is forwarded, excluding `0x4B0`, `0x316`, `0x4F0` and the command/camera exclusions |
| CAN1 | No forwarding to or from this branch; its data is not an input dependency |

Physical `0x250` on CAN0, or physical `0x4B0`/`0x316` on CAN2 after the relay-protection startup grace period, can indicate that the branches are not isolated. The safety policy monitors this. TX echoes are not treated as physical RX for that check.

The host is allowed to transmit only `0x248` DLC4 on CAN2 and `0x3A0` DLC8 on CAN0. Original ESC messages are forwarded from their real source. Missing ESC/EMS inputs are not replaced with fabricated healthy messages.

## 9. Engagement, braking, driver resistance, and limits

| Parameter | Preserved value and meaning |
|---|---|
| Torque request | −384 to +384 counts |
| Increasing magnitude | Up to 4 counts per frame, subject to the other limits |
| Decreasing magnitude | 6 counts per frame during ordinary ramping; cancellation/protective stops may request zero immediately |
| Direction reversal | Magnitude decreases toward zero before building in the other direction |
| Nominal request frequency | 100 Hz, or 10 ms |
| Host step timing | Intervals below 8 ms produce no new frame; a gap above 100 ms disarms the controller |
| Panda timing budget | 8000 µs period with at most 5000 µs of earned jitter credit; an absolute 3000 µs floor in the TX checker |
| Transport pacing | Dedicated request admission is paced at intervals of at least 8000 µs; incoming vehicle-message rates are unchanged |
| Real-time torque change | 104 counts over an approximately 250 ms window, in addition to per-frame limits |
| Actual vehicle speed | Engagement from 0; upper development limit 90 km/h |
| Gear for active steering | D only; active torque is not permitted in P/R/N |
| LKAS button | Must first be released, then physically pressed again; a press before inputs are ready is not queued |
| Braking | Lateral steering continues during braking, as requested by the owner; both brake readings remain truthful |
| Brake disagreement | A disagreement lasting more than 50 ms blocks/cancels control |
| Driver resistance | `abs(driver_counts) >= 150` pauses torque while keeping the session engaged, provided other conditions remain valid |
| Resume after resistance | Below 100 counts for 300 ms on the host; Panda waits 200 ms to avoid a race between receive clocks |
| Panda pause-response allowance | At most 50 ms for an already-pending request; the first zero closes the nonzero allowance until driver resistance has cleared |
| Torque opposing the driver's effort | Driver allowance 50 counts and multiplier 2, in addition to the overall torque and driver-pause limits |

The 5000 µs credit is a bounded allowance for closely spaced frames, not permission for a sustained 333 Hz stream or proof of MDPS capability. Likewise, 384 is not a measured maximum accepted torque request.

The package sends no accelerator, brake, or ACC commands. The HG integration disables the MADS automatic-engagement path and uses normal selfdrived engagement. `gasPressed` remains truthful, and the **DisengageOnAccelerator** setting is still honored: when enabled, the system disengages at the start of accelerator input. Recovery does not change that setting or copy personal `/data/params` values from a previous device. Review it after reformatting if you want the same preference as before.

Other requirements include valid ignition/RPM, steering-angle status 7, fresh inputs, the driver's door closed and seatbelt fastened, no specified MDPS faults, healthy heartbeat/relay conditions, and the normal openpilot engagement checks. A stop caused by one of these conditions does not by itself establish that maximum torque was reached.

## 10. CAN messages and DBC definitions

**Byte numbering is zero-based:** `byte0` is the first byte, shown as D1 in SavvyCAN. Bit numbering also starts at zero. The fields below use little-endian encoding unless stated otherwise. Do not confuse a rolling message counter with torque counts.

This catalog covers every named message used or monitored by the port. It does not claim to decode every unknown CAN ID on the vehicle. Other traffic follows the forwarding policy, and undocumented meanings remain unknown.

| ID | DLC | Source/path | Role in this build |
|---|---:|---|---|
| `0x050` | 4 | Vehicle CAN0 | LKAS button and turn-signal stalk inputs; read only |
| `0x164` | 8 | ESC CAN0 → MDPS2 | Original ESC/VSM channel; forwarded in full, internal fields not decoded here |
| `0x165` | 8 | MDPS2 → CAN0 | Opposite-sign driver-torque measurement and raw motor output; diagnostics |
| `0x220` | 8 | ESC CAN0 → MDPS2 | Dynamics, brake pressure, and yaw; forwarded unchanged |
| `0x248` | 4 | Comma → MDPS2 | LKAS torque request, active flag, counter, and checksum |
| `0x250` | 4 | MDPS2 → CAN0 | Driver torque and MDPS status; required for active control |
| `0x260` | 8 | CAN0 | Optional additional accelerator input |
| `0x2B0` | 5 | SAS/MDPS on CAN0 or CAN2 | Angle, rate, quality, counter, and checksum; one physical source is selected |
| `0x316` | 8 | EMS CAN0 → MDPS2 | Ignition, RPM, and speed; only the MDPS-bound speed copy is modified |
| `0x329` | 8 | EMS CAN0 | Brake switch and accelerator pedal; required input |
| `0x3A0` | 8 | Comma → cluster on CAN0 | Idle/active/pause display using this project's custom format |
| `0x420` | 8 | CAN0 | Cruise display state, read only; the package does not control cruise |
| `0x430` | 8 | CAN0 | Second brake input at bit 46 |
| `0x4B0` | 8 | Vehicle CAN0 → MDPS2 | Four actual wheel speeds; never modified |
| `0x4F0` | 8 | CLU CAN0 → MDPS2 | Display speed, units, and counter; speed is modified only in the MDPS copy |
| `0x508` | 5 | Historical stock camera | Historical LKAS display-state decoding; not required by the beta |
| `0x53E` | 6 | Historical stock camera | Historical raw status; not required |
| `0x59B` | 8 | CAN0 | Transmission gear |
| `0x5E4` | 3 | MDPS2 → CAN0 | Raw MDPS/status-lamp candidate; optional diagnostics |
| `0x690` | 8 | BCM/body CAN0 | Door, belt, indicators, and hazard switch |

### 0x248 — LKAS torque request

- Torque: bits 0–10, unsigned raw value minus 1024. A raw value of zero does not mean zero torque.
- Active: bit 12. Bit 13 remains zero in this build's command producer.
- Counter: bits 14–17, modulo 16.
- Checksum: `byte3 = (byte0 + byte1 + byte2) & 0xFF`.
- Reserved bits in the preserved template are zero. The neutral format at counter zero is `00 04 00 04`.
- The first active frame requests zero torque. On cancellation, a zero-torque active frame precedes inactive frames. The active flag alone does not prove that the motor produced torque.
- The nominal stream is 100 Hz. Historical stock-camera requests were approximately −218 to +200 counts. The selected ±384 envelope is not a measurement of the MDPS maximum.

### 0x250 — MDPS status

- DriverTorque: bits 0–10 minus 1024, in counts.
- Bits 11/12: candidate default/unavailable indicators. Their HG meanings are less firmly established than the observed fault indicators.
- Bit 13: ToiActive; bit 14: ToiFault; bit 15: FailStat.
- Counter: bits 16–19. Checksum byte3 is the sum of the first three bytes modulo 256.
- Its appearance after neutral LKAS requests is part of startup without a stock camera. The software does not synthesize substitute MDPS feedback.
- Flags matching `byte1 & 0xD8`, implausible driver torque with `abs(driver) >= 1000`, missing data, and invalid data prevent active control.

### 0x2B0 — Steering angle

- Bytes 0–1: signed 16-bit value × 0.1 degree. Positive is left and negative is right in the project recordings.
- Byte2 × 4 is an unsigned steering-rate field in the DBC. CarState derives a signed rate from angle changes over time.
- Byte3: SensorStatus; expected value 7.
- Low nibble of byte4: modulo-16 counter. High nibble: XOR checksum of all the other nibbles.
- The input source cannot switch between CAN0 and CAN2 while armed. Counters from two sources are not blended.

### 0x316 — EMS speed and engine state

- Bit 0: ignition. Bit 1: engine-speed invalid indicator. This profile expects the low two bits to equal 1 and RPM to be nonzero.
- RPM: `uint16LE(byte2, byte3) × 0.25`.
- EMS speed: byte6 in km/h; 255 means unavailable.
- Only in the CAN2 forwarding copy, valid messages use `speed = max(original_speed, 60)`. All other bytes, including RPM, remain unchanged.
- This message carries engine-state information as well as speed, which is relevant to the MDPS requirement for EMS communication.

### 0x4F0 — The second speed input

- This is the HG layout on **0x4F0**, not the common later Hyundai CLU11 message on 0x4F1.
- Bit 6 selects units: 0 = km/h, 1 = mph.
- Raw speed: bits 8–16. Display speed is raw × 0.5. Raw 511 means unavailable.
- Counter: bits 17–23, modulo 128; preserved from the original vehicle message.
- The MDPS copy has a minimum raw value of 120 in km/h mode, meaning 60 km/h, or 76 in mph mode, meaning 38 mph. Higher original speeds pass unchanged.
- The host does not create a second independent speed-message stream. Panda modifies a private forwarding copy.
- In the owner's experiment, modifying only 0x316 made DiagZone show 60 but did not enable steering from zero. Successful zero-speed operation followed the additional 0x4F0 modification. This is evidence from that unit, not a guarantee for every HG MDPS.

### 0x4B0 — Actual speed used by the controller

Four 16-bit words occupy bytes 0–7. Take the low 14 bits of each word and multiply by 0.03125 km/h, in FL/FR/RL/RR order. The upper bits are not part of the speed. **This message is not modified.** Speed limits and stationary checks use these real values rather than the two edited speed copies.

### 0x329, 0x430, and 0x260 — Pedal inputs

- `0x329` bits 32–33: 1 = brake released; 2 = brake pressed. Other values are invalid. Byte6 is accelerator position, scaled by 0.390625% for display.
- `0x430` bit 46, or byte5 bit6: the second brake reading.
- Both brake readings are used. A disagreement lasting more than 50 ms prevents control. Continuing lateral steering while braking does not mean brake-input validity is ignored.
- `0x260` bits 62–63: nonzero indicates accelerator input in the recordings; this is an optional CarState input.

### 0x164 and 0x220 — ESC/VSM

On this HG, `0x164` was observed with DLC8 at approximately 100 Hz. The generic Hyundai DBC describes a DLC4 VSM11 layout at the same ID, so its full field mapping is not assumed to apply here. The analysis DBC deliberately represents the HG frame as `RawData`. All eight bytes, the original counter, and original timing are preserved. The owner reported that the ESC timeout error disappeared after the required ESC channels were restored.

The `0x220` layout used from the HG recordings is:

- Lateral acceleration: bits 0–10 × 0.01 − 10.23 m/s².
- Longitudinal acceleration: bits 16–26 × 0.01 − 10.23 m/s².
- Brake pressure: bits 32–43, or `byte4 + 256 × (byte5 & 0x0F)`. This remains a **raw value**; a bar conversion has not been confirmed.
- Yaw rate: bits 48–60 × 0.01 − 40.95 degrees/s.

These interpretations have different levels of validation, as documented in the DBC comments. Forwarding does not depend on converting them into assumed physical units.

### 0x165 — MDPS torque/output

- First 12 bits: a driver-torque measurement with the opposite sign to 0x250. The DBC uses a candidate factor of 0.01 and offset of −20.48 Nm from a later layout; this has not been independently calibrated here.
- Bits 12–23: MotorOutputRaw minus 2048, in **counts without a confirmed Nm conversion**.
- Bits 48–51: counter. Checksum byte7 is the XOR of bytes 0–6.
- Do not use signal saturation or a DiagZone value to declare a safe or ultimate torque limit without independent calibration.

### 0x050, 0x690, 0x59B, and 0x420

- `0x050`: bit 28 is the LKAS button; bit 20 is the right stalk; bit 21 is the left stalk. Reference frequency is 5 Hz. The package does not synthesize button presses.
- `0x690`: bit 6 = driver's door open; bit 16 = seatbelt unlatched; bits 24–25 = indicator lamps, with 1 left, 2 right, and 3 both; bit 49 = hazard switch; bits 50–53 = counter.
- `0x59B`: byte1 is gear: 0 = P, 7 = R, 6 = N, 5 = D. Sport value 8 was mentioned earlier but is not included in the current active-steering gear mapping.
- `0x420`: byte0 is cruise display state: 0 = Off, 0x20 = Ready, 0x28 = On. Bits 12–15 are the counter. This is not an ACC command source.

### 0x3A0 — Cluster indications

| State | Payload, DLC8 |
|---|---|
| Idle: white car between lane lines | `01 00 00 00 00 00 00 00` |
| Active steering: green | `02 00 00 00 00 00 00 00` |
| Pause: flashing orange | `06 00 00 00 00 00 00 00` |

These are **whole-byte values in byte0**, not three definitions of bit 0. Comma transmits at up to 20 Hz after a 2.5-second startup observation window and while the required data is valid. The cluster produces the orange flashing effect. If another physical source is detected transmitting 0x3A0 on CAN0, comma's HUD producer stops for that session. Disconnect the old ESP32 display transmitter.

The historical runtime DBC contains a DLC6 camera definition for 0x3A0, but that camera parser is not a control input in this beta. `HG_248_v0311_analysis.dbc` uses the custom DLC8 cluster format for this ID. Use it to inspect the current display traffic; do not replace the runtime DBC with it.

### Historical and optional messages

`0x508` describes the old camera's LKAS display: SysState bits 2–5, SysWarning bits 6–9, LeftDeparture bits 10–11, RightDeparture bits 12–13, and counter bits 14–15. Warning 4 corresponds to “keep hands on wheel” in the labeled recording; warning 9 corresponds to shutdown after the warning was ignored. These are display states, not torque requests or direct proof of active assistance.

`0x53E` is a DLC6 raw camera-status message. `0x5E4` is a DLC3 raw MDPS/status-lamp candidate. Unverified bit meanings are not invented. `0x340` and `0x390` appear in the forwarding exclusions but are not transmitted by this package. SPAS experiments are outside this archive.

## 11. Fingerprinting and input validity

Passive identification collects 200 receive packets and requires repeated messages of the correct lengths on CAN0:

`0x316/8`, `0x4B0/8`, `0x329/8`, `0x430/8`, `0x59B/8`, `0x4F0/8`, `0x050/4`, and `0x690/8`.

It also requires `0x2B0/5` with a valid checksum and status 7 on CAN0 or CAN2. Identification does not require `0x248`, `0x508`, or `0x250`.

This is a protocol signature, not an MDPS part-number readout or proof that every HG model year and trim is identical. Missing matches remain MOCK; the installer does not force identification.

Required Controller inputs and host freshness deadlines:

| Messages | Maximum host age |
|---|---:|
| 0x250, 0x2B0, 0x316, 0x4B0, 0x4F0 | 100 ms |
| 0x329, 0x430 | 150 ms |
| 0x59B, 0x690 | 300 ms |
| 0x050 | 600 ms |

The 0x250/0x2B0 counters must advance by one modulo 16, and the 0x4F0 counter by one modulo 128. These deadlines are not instructions to alter message rates or intentionally drop frames. Firmware performs independent receive checks; its reference frequencies are defined in `hyundai_hg.h`.

## 12. PID settings and main files

| Setting | Value |
|---|---|
| Mass | 1700 kg |
| Wheelbase | 2.845 m |
| Steering ratio | 14.5 |
| Center-to-front ratio | 0.4 |
| Tire stiffness factor | 1.0 |
| Actuator delay | 0.1 s |
| PID speed breakpoints | 55/3.6 and 90/3.6 m/s |
| Kp | 0.05, 0.04 |
| Ki | 0.005, 0.004 |
| Kf | 0.00002 |
| Torque sign | +1 |

These are preserved starting values, **not the results of a completed vehicle calibration**. Weak steering can relate to controller output, limiting, or MDPS acceptance. Raising the 384-count ceiling alone does not resolve which mechanism is responsible.

| Runtime file | Responsibility |
|---|---|
| `opendbc_repo/opendbc/car/car_helpers.py` and `values.py` | HG registration and passive identification routing |
| `hyundai_hg/fingerprint.py` | Camera-independent vehicle identification |
| `hyundai_hg/selection.py` | Explicit selection from `/data/azera-hg-beta-state/selection.json` |
| `hyundai_hg/values.py` | Platforms and routing physical CAN sources into the logical parser |
| `hyundai_hg/parser.py` and `carstate.py` | Decoding, input validity, and CarState construction |
| `hyundai_hg/interface.py` and `beta_config.py` | CarParams, safety profile, PID settings, and build limits |
| `hyundai_hg/hg_controller.py` and `carcontroller.py` | Arming, stopping, torque limits, 0x248 encoding, and HUD |
| `selfdrive/controls/lib/latcontrol_hg.py` and `controlsd.py` | HG PID integration in the normal control loop |
| `selfdrive/car/card.py` and `car_specific.py` | HG state integration, output transmission, and logging |
| `selfdrive/selfdrived/selfdrived.py` and MADS files | Engagement/disengagement events, driver resistance, and brake behavior |
| `opendbc_repo/opendbc/car/car.capnp` | HG safety-model enum; cereal links to this schema |
| `opendbc_repo/opendbc/safety/modes/hyundai_hg.h` | Panda limits, input checks, and 0x248 validation |
| `opendbc_repo/opendbc/safety/safety.h` | Forwarding, private speed copies, and the lateral-on-brake exception |
| `panda/board/obj/panda.bin.signed` | Actual F4 application loaded by pandad |

This README describes operation. `manifest.json` contains the exact list and hashes of all 29 installed files. Firmware timing/forwarding sources such as `main_comms.h`, `main.c`, and `drivers/bxcan.h` are inside the reference source archive, because the built sunnypilot release does not ship the complete Panda build sources in its runtime tree.

## 13. Collecting evidence when development resumes

Use `--check-buses` for passive observation while parked without pressing LKAS. `tools/collect_last_log.py` contains the last-route collector; consult its `--help` output for options. Logs may contain personal route data, so share only what is needed for the investigation.

Review the time sequence of the Controller reason, onroadEvents/selfdriveState, requested 0x248 torque and counter, Panda acceptance/rejection, arriving 0x250 status, and MDPS measurements. The absence of a stored DTC does not prove that no transient message rejection occurred.

SPAS tests and their SavvyCAN files remain separate. This installation contains no 0x390 producer or SPAS handshake changes.

## 14. Sources and rebuilding

Base software: [sunnypilot at the preserved commit](https://github.com/sunnypilot/sunnypilot/tree/1f7233cb983f3c13fdbba47a86f8fbc796ad9211).

AGNOS version declaration: [launch_env.sh](https://github.com/sunnypilot/sunnypilot/blob/1f7233cb983f3c13fdbba47a86f8fbc796ad9211/launch_env.sh).

File licenses are retained in the base Git repository, with `LICENSE_UPSTREAM.md` in the recovery package. `reference/v0311_sources_and_historical_tests.zip` preserves SCons files, F4 and opendbc sources, historical build reports, and earlier READMEs. **Historical installation commands in that archive are reference material; follow this recovery guide for installation.** The cross-compiler toolchain and AGNOS operating-system image are not bundled. Runtime sources, models, binaries, and the built application are included.

For ordinary recovery, use the preserved firmware identity and hash rather than rebuilding a different binary with an unmatched toolchain. Do not independently rebuild or flash Panda as part of normal restoration. `SHA256SUMS` and `--verify-package` help confirm that the saved package has not been corrupted.
