# Audit of public tactile, force and contact-audio datasets (Nov 2026)

![Checks failed per release](audit_matrix.png)


Kinous Limited (https://kinous.ai), November 2026. We audited 23 public releases on their released files, not on their papers: 9 from vision-based tactile sensors, 7 from
taxel arrays and skins, 6 robot datasets with wrist force/torque, joint torque or contact audio, and EgoForce in full
(all 18,311 tactile files). About 16 GB was downloaded in total; for split archives only the needed members were read
by HTTP range request. No pickle was executed; pickle-only payloads were parsed with a static opcode reader.
Values marked *[inferred]* are interpretations of a
measurement, everything else was measured.

None of the 23 releases passes every check below. The defects recur across sensor types.

## 1. Checks

Each check lists the releases that fail it and, where noted, releases that show good practice.

### A. Units, conversion and calibration
| # | Check | Releases concerned (failures; good practice where noted) |
|---|---|---|
| A1 | Channel semantics: a channel named force or pressure carries physical units and a calibration, otherwise it is named `raw_counts` | STAG, OpenTouch, XELA (counts stored as pressure or force) |
| A2 | `transfer_function` per channel (curve or table and parameters) and `calibration_applied` ∈ {none, shared nominal, per unit} | EgoForce (one curve for every glove, thumb gain 1.83) |
| A3 | `conversion_clip` separate from `sensor_raw_max`; check that the force clip is not reached below raw full scale | EgoForce (force clips at 4.06 N on fingers and 7.42 N on the thumb while the raw count keeps rising to 255) |
| A4 | Declared ADC range and `effective_bit_depth`; dtype and bit-pattern sanity check | STAG (≈5% of range used), Tactile MNIST (≈5.5 bits in green), XELA (float bits stored as int32) |
| A5 | `polarity` and `rest_value`, with a flag when rest sits on a rail | OpenTouch (rest pinned at 3072, load decreases the value) |
| A6 | Clipping flags at both rails, including clamping after baseline subtraction | OpenTouch (0 and 3072), BioTac_slide (negatives clamped to 0 *[inferred]*) |
| A7 | `detection_threshold`, `deadband` and `quantization_step`; check the share of samples with raw > 0 and force = 0 | EgoForce (per-taxel offsets hide 12–14% of samples with press > 0), PaXini (97–99.8% exact zeros) |
| A8 | `baseline_subtracted`, the stored baseline vectors and tare times, so raw values can be reconstructed | AnySkin (Earth field lost *[inferred]*), BioTac_slide (absolute pressure and temperature lost), STAG (3–9 count offsets between recordings) |
| A9 | Wrench: expressed-in frame, moment reference point, sign convention and transform chain; check that \|F\| is preserved across frames | REASSEMBLE (axis flip; torque about the base origin *[inferred]*), FeelAnyForce (tensile Fz, frame unstated) |
| A10 | Wrench source ∈ {dedicated sensor, joint-torque observer, motor current, simulation} | ForceVLA, REASSEMBLE, AIC (simulated wrench stored as `environment_state`) |
| A11 | Compensation record (bias tare, tool gravity, inertia, payload parameters); check the residual wrench in free motion against orientation, and start-to-end bias drift | RH20T ("zeroed" varies by up to 6.75 N with orientation), REASSEMBLE (−13.5 N tool weight kept), ForceVLA (0.8 N·m residual) |
| A12 | Effort semantics: measured, commanded or estimated; gravity included; joint or motor side | DROID (good), REASSEMBLE and FurnitureBench (undocumented) |

### B. Missing, screened and invalid data
| # | Check | Releases concerned (failures; good practice where noted) |
|---|---|---|
| B1 | `taxel_valid_mask` and declared taxel count; check declared vs live channels | STAG (476 non-sensor cells filled with 510), OpenTouch (169 claimed, 253 live), XELA (438 padding cells at 0) |
| B2 | Missing is never zero: dropouts, invalid rows, unworn devices and chunk fill values use NaN or a mask | XELA (up to 13% zero taxel-frames), PaXini (unworn glove stored as zero contact), ManiWAV (missing audio reads as silence), EgoForce (invalid rows and IMU dropouts stored as zeros) |
| B3 | Screening and invalidity never overwrite raw values; `flag` ⊆ `valid`; screener coverage per channel published | EgoForce (flagged spans zero both force and press; the pinky is never flagged; 77–79% of flagged spans fall inside grasps) |
| B4 | Per-field validity masks (force, IMU, bend separately) | EgoForce (153k–174k zero quaternions on rows marked valid) |
| B5 | `dropout_fill_method` and per-sample `imputed` flag | XELA (README says dropouts were interpolated; files hold zeros) |
| B6 | Device state `worn` / `connected` over time, kept separate from contact | PaXini |
| B7 | Placeholder detection: all-zero or constant fields and padded arrays need an explicit mask | Sparsh (`delta_*` fields all zero), Tactile MNIST (zero-padded timestamps) |
| B8 | Channel health per session: dead, stuck, constant, saturated for a whole recording | EgoForce (stuck taxels in ≈1,000 recordings), XELA |

### C. Time
| # | Check | Releases concerned (failures; good practice where noted) |
|---|---|---|
| C1 | Native per-stream timestamps kept after alignment, with `timestamp_source` ∈ {sensor, host arrival, video grid, derived} | PaXini (native timestamps dropped), OpenTouch and EgoForce (synthetic 30 Hz grid), DROID (camera capture time = receipt − 41 ms constant) |
| C2 | `clock_domain` per stream and `sync_method` with an estimated offset and uncertainty; index-only alignment rejected | DROID (−2.3 s to +5.2 s between clocks by lab), YCB-Slide (wall-clock strings from two PCs), Sparsh and Touch and Go (index pairing), EgoForce (wrist video lags 0.55–0.62 s despite a "shared origin") |
| C3 | Declared vs measured rate (README, container header, timestamps) | YCB-Slide (30 vs 61 Hz), DROID (15 vs 14.1 Hz), Touch and Go (27.17 vs 29.15 Hz), REASSEMBLE (1.7 vs 1.0 kHz) |
| C4 | Stale-sample check: bit-identical consecutive samples, per-sample `repeated` flag | XELA (84–94% of taxel-frames), RH20T (52% of F/T), Kuka (49%), PaXini (40–76%), TacQuad (24.5% of GelSight frames), VisGel (41/253 in every recording) |
| C5 | Gap and periodic-gap check against the declared rate | AnySkin (24.6 ms gap every ≈0.33 s, ≈6% loss), RH20T (gaps up to 30 s), TacQuad (≈0.56 s gaps) |
| C6 | Timestamp/payload cardinality: rows = files, every referenced file exists, no external symlinks | TacQuad (43 mismatched streams), YCB-Slide (webcam frames referenced, not shipped), Sparsh-X (dangling symlinks) |
| C7 | Stream span and coverage check (start, end, duration per stream) | RH20T (audio ends a median 4.4 s before F/T), PaXini (4.5 s tactile vs 8.6 s audio), ManiWAV (last ≈8% of audio missing) |
| C8 | `resampling_method` (nearest, anti-aliased, hold) | REASSEMBLE port, ForceVLA, RH20T |
| C9 | Timestamp kind: sample time vs arrival time; burst detection | REASSEMBLE (26–29% of F/T intervals under 0.1 ms) |

### D. Images and audio encoding
| # | Check | Releases concerned (failures; good practice where noted) |
|---|---|---|
| D1 | Compression record per stream (codec, quality or bitrate, chroma subsampling, generation count); lossy-only primary data flagged | Touch and Go (MPEG-4 then JPEG), TVL SSVTP (JPEG quality 75), REASSEMBLE (32 kbps MP3 stored as int64 bytes) |
| D2 | `channel_order` with a raw-vs-derived consistency check | Sparsh (red and blue swapped between raw and processed GelSight images) |
| D3 | `preprocessing_transform` (rotation, crop, scale) and native vs stored resolution | Sparsh (270° rotation and crop), TacQuad (DIGIT upsampled *[inferred]*) |
| D4 | `reference_frame` (no-contact image) per session or gel, at no lower quality than the data | TVL (quality 75 vs 95, 19 missing), FeelAnyForce (not shipped) |
| D5 | `modality_role` validated against sensor resolution | TVL (tactile and vision folders swapped in 21 episodes) |
| D6 | Audio channel map (transducer type, mount, polarity); duplicate-channel and anti-phase checks | ManiWAV (two mics identical in 15/140 episodes), REASSEMBLE (stereo pair at r ≈ −0.8) |
| D7 | Gain, full-scale reference and anti-alias bandwidth per channel; headroom check | RH20T (peaks ≈ −30 dBFS), ManiWAV (peaks at 0.96), REASSEMBLE (webcam mics cut at ≈7.3 kHz) |

### E. Identity and geometry
| # | Check | Releases concerned (failures; good practice where noted) |
|---|---|---|
| E1 | `device_serial`, `gel_id`, `session_id` non-null; `illumination_config` for optical sensors | Sparsh-X (`device_id: null`), YCB-Slide, BTS3 (per-finger offsets of 300–600 counts, no IDs), TVL (background jumps of 30 DN with no session ID); Tactile MNIST and Sparsh-X are the examples to copy |
| E2 | Person ID separate from session ID | EgoForce (191 "collectors" are sessions; ≤107 people *[inferred]*) |
| E3 | `side` / chirality checked against channel names and verified by cross-modal correlation | PaXini (right-hand pads named `*L`), EgoForce (verified correct on 6 recordings) |
| E4 | Taxel geometry (positions, normals, pitch) or a named frame per pad; mounting extrinsics from tracked body to sensor | all taxel releases except XELA; SharpaDex is the example to copy (URDF elastomer frames) |
| E5 | Pose conventions (quaternion order or Euler, units) | REASSEMBLE (README and port disagree), Sparsh, YCB-Slide, EgoForce |
| E6 | Label provenance: method, threshold, `label_source`, timing uncertainty, a "not usable" code separate from classes, indices in range | XELA (contact area 367/368 with no object), Kuka (codes 0/1/3/4/5), TacQuad (indices out of range), Touch and Go (33% labelled −1) |

### F. Release integrity
| # | Check | Releases concerned (failures; good practice where noted) |
|---|---|---|
| F1 | Non-executable containers (no pickle or object `.npy`) | RH20T, Sparsh, YCB-Slide, BioTac_slide |
| F2 | File integrity: magic bytes, LFS-pointer detection, checksum manifest | XELA (15 of 16 raw files are 133-byte LFS pointers) |
| F3 | Manifest totals checked against claimed totals; numbering gaps reported | XELA (53 of 180 recordings), EgoForce (739 h, 25 tasks vs ≈2k h, ≈1k tasks claimed) |
| F4 | Split integrity: no file hash, path or episode shared across splits; declared split unit | FeelAnyForce (67% of test rows are train images with identical labels), TVL (every test episode also in train) |
| F5 | Unique content hashes and capture times; IDs consistent in case | EgoForce (one recording filed under two collector codes) |
| F6 | Derivation chain for ports: source version, transforms, dropped channels | LeRobot ports of DROID, Stanford Kuka and FurnitureBench (torques and F/T dropped silently), REASSEMBLE port (MP3 → 16 kHz mono labelled raw PCM) |
| F7 | Self-describing files: units, frames and rates as in-file attributes; documentation-vs-file name and shape check | REASSEMBLE (no HDF5 attributes, four README mismatches) |
| F8 | Machine-readable licence; privacy (speech present, no personal data in metadata); `access` block (host, size, partial access) | BioTac_slide and VisGel (no licence), DROID (operator names), RH20T (volunteers' voices), Touch and Go (Drive quota), ObjectFolder Real (404) |

## 2. Findings per release

### EgoForce (FACT, Cao et al., arXiv 2610.19155), all 18,311 tactile files
- Force = k_finger · G(press − o_taxel) with one curve G for every glove, collector and taxel (fits 99.995% of
  1.44 M taxel tables); k = 1.83 for the thumb, 1.0 otherwise. G saturates 52 counts above the offset, so force clips
  at 7.42 N on the thumb and 4.06 N on the other fingers while raw press continues to 255 (209,383 taxel-recordings).
  The paper's per-taxel bladder calibration therefore appears in the release only as the fixed thumb factor *[inferred]*.
- Two hidden thresholds: press values 1–5 never occur, and per-taxel offsets of up to 77 counts, set per session,
  report force 0 for 11.6% (left) and 13.9% (right) of samples with press > 0.
- Noise screening zeroes force and press, never covers the pinky, and 77–79% of flagged spans occur while the other
  fingers are in contact.
- Timestamps are a synthetic 1/30 s grid (0.68% duplicate timestamps with copied tactile rows); native glove times are
  not released. Wrist video lags 0.55–0.62 s behind the glove IMU in 12 of 12 hands checked.
- 739 h, 18,373 recordings, 25 tasks, 191 session codes from ≤107 people, collected over 7 days; one recording appears
  under two codes. CC-BY-NC 4.0.

### Vision-based tactile
- **TVL** (DIGIT): tactile/vision folders swapped in 21 of 1,486 HCT episodes; every HCT test episode also in train;
  backgrounds at JPEG quality 75 against 95 for data; background intensity jumps up to 30 DN between episodes with no
  session ID; no licence tag.
- **TacQuad** (four sensors): 24.5% of GelSight frames duplicated; timestamp rows ≠ files in 43 streams; each sensor's
  clock has its own zero; Tac3D force units undocumented. PNG for GelSight is good practice.
- **FeelAnyForce** (GelSight Mini + F/T): 67% of test rows reuse a train image with the same label; F/T stored as
  mixed-format text, units and frame unstated; one F/T value per image, no stream or sync; 8 DN lighting drift.
- **Sparsh force/slip** (DIGIT, GelSight + Nano17): red and blue swapped between raw and processed images; undocumented
  270° rotation and crop; three fields all zero; index-only alignment with ±5-sample offsets; pickle only.
- **YCB-Slide** (DIGIT + OptiTrack): 61 Hz measured vs 30 Hz documented; sync from two PCs' wall clocks; mislabelled
  OptiTrack take; referenced webcam frames not shipped; object pose varies 3–5 mm in a vise.
- **Tactile MNIST** (GelSight Mini): JPEG with block steps 2.4–8× the gradient inside blocks; ≈5.5 effective bits.
  `gel_id`, `run_id` and pre-contact frames are good practice.
- **Touch and Go** (GelSight): tactile only as MPEG-4, re-encoded to JPEG by the official script; container rate
  27.17 fps vs 29.15 Hz measured; index pairing; Drive quota blocks download.
- **VisGel** (GelSight): JPEG only, no timestamps, force or metadata; 41 of 253 frames duplicated in every recording;
  split lists unreachable.
- **Sparsh-X** (Digit 360, image + audio + IMU + pressure): dangling symlinks in the small archives; 13 GB MCAP files
  inside gzip; `device_id: null`; 15 kPa pressure offset between sensors. Host and sensor clocks, lighting config and
  temperature streams are good practice.
- **ObjectFolder Real**: download page returns 404.

### Taxel arrays and skins
- **STAG glove** (piezoresistive 32×32): counts named pressure; ≈5% of ADC range used; 476 non-sensor cells filled with
  a plausible 510; non-commercial, no redistribution.
- **AnySkin slip** (magnetic): units undocumented (µT *[inferred]*); baseline subtracted and not released; a 24.6 ms
  gap every ≈0.33 s (≈6% loss).
- **LEAP-XELA** (uSkin, 368 taxels): 15 of 16 raw files are LFS pointers; 53 of 180 recordings present; 84–94% stale
  taxel-frames; dropouts as zeros; float bits stored as int32 in two recordings; "TODO" licence.
- **OpenTouch** (piezoresistive glove): counts named pressure, inverted polarity, 47.6% of samples on the rest rail;
  169 taxels claimed vs 253 live; synthetic 30 Hz grid with duplicated frames.
- **PaXini OmniSharing** (exoskeleton gloves): unworn glove stored as zero contact; dead band undocumented; native
  timestamps dropped; right-hand pads named as left; stream spans disagree.
- **BTS3** (BioTac SP): 24 unlabelled 12-bit channels per finger, no baseline, no serials; clean splits.
- **BioTac_slide**: baselines subtracted and negatives clamped *[inferred]*; no licence; model files are pickles.

### Robot force/torque and contact audio
- **REASSEMBLE**: audio stored as MP3 bytes in int64 arrays, no audio timestamps, anti-phase webcam stereo; F/T
  timestamps are bursty arrival times; frames, sign and moment point undocumented; F/T invalid for 8 s noted only in
  the README. Native-rate streams and raw plus compensated F/T are good practice.
- **RH20T**: pickle-only F/T; no native-rate F/T (empty in 300/300 scenes); 52% held samples; "zeroed" depends on
  orientation; audio truncated to whole seconds and ends 4.4 s early; voices present.
- **DROID**: 14.1 Hz measured vs 15 Hz in the port; lab-dependent clock offsets; constant-offset "capture" times;
  measured and commanded torques present in raw but dropped by the port; operator names in attributes.
- **ManiWAV**: missing audio reads as 0.0; no sample rate or gain metadata; duplicated mic channel in 15/140 episodes.
- **Stanford Kuka multimodal**: ≈500 Hz F/T presented as 1 kHz *[inferred]*; undocumented contact codes; the LeRobot
  port drops F/T.
- **ForceVLA** (Flexiv, USB and plug insertion): wrench only at 30 Hz, so insertion transients are not resolved; peak |Fz| median 61 N (USB), up to 174 N (plug); 0.8 N·m free-motion residual.

---
`audit_matrix.png` is generated from the check tables above by `make_audit_matrix.py`; each cell counts the checks
for which a release is listed as failing. Report and figure: CC BY 4.0. Code: Apache-2.0. © 2026 Kinous
Limited. Corrections from dataset authors are welcome as issues.
