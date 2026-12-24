# SmartMenu manufacturing and prototype test gates

## Supplier package
1. Membrane drawing: dimensions, artwork, key zones, tail length, pitch, pinout, adhesive stack, dome type, actuation force, contact resistance, bounce and cycle-life evidence.
2. PCB fabrication package: Gerbers, drill, stack-up, copper weight, finish, assembly drawing and test-point map.
3. BOM with manufacturer part numbers, approved alternates, lifecycle status and lead times.
4. Enclosure STEP, material, wall thickness, gasket, tether anchor and battery door details.
5. Firmware source/binary revision, provisioning instructions and factory test procedure.
6. Battery identity, protection circuit, transport documents and charger compatibility evidence.

## Prototype sequence
- EVT-A: one wired bench assembly, no enclosure; verify rails, boot, keys, display, tamper and Wi-Fi.
- EVT-B: three enclosed engineering samples; verify membrane alignment, antenna, battery service and charging temperature.
- DVT: ten pilot samples after EVT fixes; durability, spill, drop, RF coexistence, range and operational trials.
- PVT: only after design freeze, compliance review, supplier qualification and test-fixture approval.

## Required tests
### Electrical
Verify rails at min/max battery voltage; measure sleep, idle, display, transmit and peak current; check charger thermal rise; test reverse-polarity/short protection and brownout; verify ESD and connector retention.

### Input/display
Run 10,000 actuations per key as an early screening target and obtain supplier rated cycle life. Test for ghost presses, stuck keys and double increments. Check readability at restaurant lighting and seated distance. Spill/clean with approved agents and inspect membrane edges.

### Radio/order integrity
Test every table, kitchen, cashier and restaurant boundary under real walls, people and interference. Disconnect hub during basket entry, send, ACK and retry. Same order UUID must never create duplicate. Power-cycle menu and hub; preserve pending and acknowledged state. Complete 100 consecutive orders across multiple menus with zero loss, duplicate or price mismatch before pilot.

### Physical/security
Tether pull and emergency release test; open enclosure and cut/remove tether; tamper latch persists across power cycle; revoke device at hub; take menu outside coverage and verify lock after heartbeat timeout; verify it cannot enroll at another restaurant without authorised reprovisioning.

## Release blockers
Unreviewed schematic/layout; unqualified battery/charger; secrets in source or ordinary flash; no secure boot/update strategy; unverified RF legality/EMC; no measured runtime; no spill/drop/tether tests; no signed-off drawings or incoming inspection plan.

This is a prototype plan, not a certification claim.