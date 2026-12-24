# SmartMenu power budget — measurement required

No battery-life figure is promised until the assembled prototype is measured.

## Load states to measure
1. Deep sleep, display off, Wi-Fi disconnected.
2. Idle authenticated heartbeat interval.
3. OLED awake with typical basket.
4. Key presses and local basket updates.
5. Wi-Fi association and reassociation.
6. Order send, hub ACK and retry after packet loss.
7. Low-battery warning and safe shutdown.
8. Charging while powered off and while active.

Record battery-input average and peak current, duration, temperature and firmware build for every state. Repeat with final enclosure and antenna.

## Runtime estimate
Runtime hours ≈ measured usable capacity in mAh × conservative derating / measured average current in mA. Derating must account for cell age, temperature, cutoff voltage, pulse loads and supplier tolerance. Nominal label capacity is not usable capacity. Validate across multiple charge/discharge cycles and publish the tested duty cycle.

## Safeguards
- Undervoltage warning before controller instability.
- Brownout-safe pending-order storage.
- No sent/confirmed display before hub acknowledgement.
- Staff-only battery compartment and service charging.
- Protected cell, keyed connector, charger thermal review and safe enclosure.
- Battery removal must not corrupt an acknowledged order.

## Evidence
Attach current-analyser/oscilloscope captures and duty-cycle worksheet to the release record. Include busy-service and quiet-service profiles, sample size and test temperature.