# SmartMenu EVT-A — Nigeria (Owerri) regulatory and release basis

**Target market:** Nigeria  
**Pilot location:** Owerri, Imo State  
**Board revision:** EVT-A  
**Radio architecture:** ESP32-C3-MINI-1, 2.4 GHz Wi-Fi to a local restaurant hub; no cellular modem, SIM or public-network dependency.

## Regulatory position

The Nigerian Communications Commission (NCC) states that communications equipment must obtain applicable type approval before importation, marketing, supply, sale, deployment or use in Nigeria. Its consumer guidance says type approval is required for communications-capable equipment and that SONCAP is not a substitute for NCC type approval.

The NCC's published type-approval standards page identifies, among others:
- ETSI EN 300 328 for 2.4 GHz wideband data-transmission equipment.
- ETSI EN 301 489-17 for EMC conditions applicable to 2.4 GHz wideband and 5 GHz RLAN equipment.
- Applicable health/safety, EMC and effective-use-of-radio-spectrum evidence, as determined by NCC for the final product category.

Official references (reviewed 24 December 2026):
- NCC Type Approval: https://ncc.gov.ng/industry/numbering-type-approval/type-approval
- NCC Type Approval Requirements: https://www.ncc.gov.ng/type-approval-requirements
- NCC Consumer FAQ: https://consumer.ncc.gov.ng/information-education/faqs/9-type-approvals
- NCC E-Services: https://eservices.ncc.gov.ng/home-page/dashboard

The NCC page notes that its detailed requirements were published as of October 2022. Confirm the current application checklist, test scope, fees, sample requirements and whether a pre-certified radio module changes the evidence required for the complete SmartMenu host product directly with NCC or an NCC-accepted accredited test laboratory before commercial import or deployment. Module-level approvals or CE/RED reports must not be assumed to approve the complete assembled menu.

## Engineering implications

1. Keep EVT-A on 2.4 GHz Wi-Fi; do not add 5 GHz, cellular, BLE or sub-GHz radios without a separate regulatory review.
2. Use the exact ESP32-C3-MINI-1 module variant and preserve its manufacturer antenna keep-out and reference layout. Any enclosure, antenna, PCB ground or RF layout change can affect radiated performance and test results.
3. Reserve compliance test access and documentation: RF configuration/firmware, antenna/module identification, schematics, PCB layout, BOM, enclosure photographs, labels, user/service manual, risk assessment and supplier declarations.
4. The final product's EMC emissions/immunity, electrical/battery safety, RF exposure applicability and radio performance must be assessed by a competent laboratory against the NCC-confirmed scope.
5. Do not print an NCC approval mark, claim type approval, or distribute the device commercially until the required approval is actually granted.
6. A local closed restaurant LAN and no internet dependency do not by themselves remove the radio-equipment type-approval question.

## EVT-A release blockers (not yet cleared)

- Pin-level schematic and exact manufacturer orderable part numbers/package suffixes.
- Selection and calculation of the 3.3 V buck-boost regulator for measured Wi-Fi peak current and the full battery voltage range.
- Final charger current, thermal design, battery pack protection, NTC implementation and cell qualification.
- Exact secure-element package/provisioning profile and factory key-injection process.
- OLED module/connector pinout and membrane FPC drawing.
- Complete PCB placement/routing, antenna/enclosure review and mechanical stack-up.
- KiCad ERC and PCB DRC run on the final native design; independent schematic/layout review.
- Prototype electrical, RF, thermal, battery, abuse, spill and restaurant-range tests.
- NCC-confirmed test plan and approval evidence for the final model.

## Release rule

This document establishes the Nigerian target and compliance workstream only. It does not constitute an NCC approval, test report, finished schematic, PCB, or fabrication release. Do not generate or send Gerbers, drill files, pick-and-place data or assembly files to a factory until the exact design is complete and ERC/DRC and engineering release checks pass.
