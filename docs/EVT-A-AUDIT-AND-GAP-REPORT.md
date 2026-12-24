# SmartMenu EVT-A Repository Audit and Gap Report

**Audit date:** 2026-12-24
**Repository:** akameredon/smartmenu-crypto-core
**Branch/commit inspected:** `main` at `88bfef7`
**Working tree at audit start:** clean

## Phase 1 evidence

### Inspected

- Repository status, branch and recent history
- Top-level and hardware documentation
- The EVT-A block schematic and net contract
- The preliminary BOM and pin map
- The firmware PlatformIO scaffold and source
- The security reference implementation and tests
- The power, manufacturing, regulatory and acceptance documents

### Verified baseline

- Git reports `main` at commit `88bfef7`.
- The working tree was clean before this audit.
- `cd security && python3 -m unittest -v` passes all 6 tests.
- KiCad 9.0.9 is now installed from the official KiCad 9 PPA.
- The native schematic loads and exports successfully in KiCad 9.
- KiCad 9 exports a schematic SVG and KiCad netlist into `build/evidence/`.

Evidence commands:

```text
kicad-cli version
9.0.9

kicad-cli sch export svg --output build/evidence/SmartMenu_EVT-A.svg hardware/kicad/SmartMenu_EVT-A.kicad_sch
kicad-cli sch export netlist --format kicadsexpr --output build/evidence/SmartMenu_EVT-A.net hardware/kicad/SmartMenu_EVT-A.kicad_sch
```

## Repository gaps and inconsistencies

1. **The schematic is not pin-to-pin CAD.**  
   The KiCad source contains block rectangles and text, has no `lib_symbols`, and does not contain real components, pins or wires. It is therefore not suitable for ERC, netlist review or PCB creation.

2. **No PCB exists.**  
   There is no `.kicad_pcb` project and no routed board. Placement, antenna keep-out, copper zones, routing, DRC and manufacturing geometry remain undone.

3. **Component selection is unresolved.**  
   Exact package variants, manufacturer part numbers, footprints and availability are not frozen for the ESP32 module, TCA9535, ATECC608C, OLED, MAX17048, BQ24074 or 18650 pack. The 3.3 V buck-boost has no selected part number.

4. **Power architecture is not validated.**  
   Charge current, NTC network, charger thermal limits, buck-boost transient capability, brownout threshold and battery runtime require calculations and measured test data.

5. **Firmware is a non-production scaffold.**  
   It implements key debounce, basket display and basic tamper locking only. It does not implement Wi-Fi/TLS, secure-element identity, challenge authentication, order signing, durable NVS queues, monotonic counters, fuel-gauge monitoring, secure boot or OTA.

6. **Security implementation is reference-only.**  
   The Python core validates reference HMAC and replay logic but does not represent embedded secure-element operations or durable hub storage. It uses test secrets and must not be reused as production credentials.

7. **No hub software exists.**  
   Registration, heartbeat, table assignment, revocation, atomic durable order storage, ACK, menu catalogue and duplicate handling have no repository implementation.

8. **No assembly or mechanical package exists.**  
   Membrane drawing, enclosure STEP, battery-door design, tether anchor, 4-layer stack-up and assembly drawing are unresolved.

9. **No physical test evidence exists.**  
   There are no measurements for current, runtime, charging temperature, RF range, display, keypad, tamper, spill, drop or tether.

10. **NCC status is not approval evidence.**  
    Nigeria/NCC requirements are documented, but no final test plan or approval from NCC or an NCC-accepted laboratory is available.

## Verification status

| Workstream | Verified completion | Status |
|---|---:|---|
| Hardware design | 15% | Architecture and net contract documented; pin-level schematic incomplete |
| PCB design | 5% | Native block schematic only; no PCB |
| Firmware | 20% | UI/input scaffold; core production behavior absent |
| Security | 35% | Reference logic and tests exist; secure element and hub integration absent |
| Hub software | 5% | Design contract exists; no implementation |
| Mechanical design | 5% | Requirements exist; no drawings or prototype |
| Testing | 10% | 6 security unit tests pass; no hardware tests |
| Manufacturing readiness | 5% | Candidate BOM exists; no frozen package or fabrication data |
| Regulatory readiness | 15% | Nigerian scope documented; approval/test evidence absent |

These percentages reflect verified work, not the volume of documentation.

## Immediate next work

1. Freeze exact components and datasheet-backed package/footprint variants.
2. Replace the block diagram schematic with real symbols, pin-level nets and passive components.
3. Run schematic ERC and fix every reported error.
4. Create the PCB, place and route it, enforce RF/antenna/mechanical constraints, and run DRC.
5. Complete the firmware and hub state machines with reference tests and hardware-driver tests.
6. Generate fabrication outputs only after the electrical and PCB release gates pass.
7. Arrange qualified engineering review and physical measurements before purchasing or manufacturing commitments.
