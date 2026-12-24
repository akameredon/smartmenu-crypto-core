#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>

// SmartMenu EVT firmware scaffold.
// Board: ESP32-C3-MINI-1. Confirm the final module pinout and board layout.
// No production keys, hub credentials or fleet secrets belong in this source.
static constexpr uint8_t I2C_SDA = 4;
static constexpr uint8_t I2C_SCL = 5;
static constexpr uint8_t TCA9535_ADDR = 0x20; // A0/A1/A2 strapped low.
static constexpr uint8_t TCA_INPUT_PORT0 = 0x00;
static constexpr uint8_t TCA_INPUT_PORT1 = 0x01;
static constexpr uint8_t TCA_CONFIG_PORT0 = 0x06;
static constexpr uint8_t TCA_CONFIG_PORT1 = 0x07;
static constexpr uint32_t SCAN_INTERVAL_MS = 10;
static constexpr uint32_t DEBOUNCE_MS = 35;
static constexpr uint32_t HUB_TIMEOUT_MS = 30000;

enum Key : uint8_t { ITEM_1, ITEM_2, ITEM_3, ITEM_4, ITEM_5, ITEM_6, UNDO, SEND };
enum LinkState : uint8_t { LINK_OFFLINE, LINK_AUTHENTICATING, LINK_READY, LINK_LOCKED };
struct BasketLine { uint8_t itemId; uint8_t quantity; };

static BasketLine basket[6];
static uint8_t lineCount = 0;
static LinkState linkState = LINK_OFFLINE;
static bool tamperLatched = false;
static uint32_t lastHubHeartbeatMs = 0;
static uint32_t lastScanMs = 0;
static uint8_t stableKeys = 0xFF;
static uint8_t candidateKeys = 0xFF;
static uint32_t keyCandidateSince[8] = {};

U8G2_SSD1306_128X64_NONAME_F_HW_I2C display(U8G2_R0, U8X8_PIN_NONE);

static void drawScreen(const char* headline, const char* detail) {
  display.clearBuffer();
  display.setFont(u8g2_font_6x12_tf);
  display.drawStr(0, 12, "SMARTMENU PROTOTYPE");
  display.drawHLine(0, 16, 128);
  display.drawStr(0, 31, headline);
  display.drawStr(0, 47, detail);
  display.sendBuffer();
}

static bool tcaWrite(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(TCA9535_ADDR);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

static bool tcaReadInputs(uint16_t &inputs) {
  Wire.beginTransmission(TCA9535_ADDR);
  Wire.write(TCA_INPUT_PORT0);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(TCA9535_ADDR, (uint8_t)2) != 2) return false;
  const uint8_t p0 = Wire.read();
  const uint8_t p1 = Wire.read();
  inputs = (uint16_t)p0 | ((uint16_t)p1 << 8);
  return true;
}

static void addItem(uint8_t itemId) {
  for (uint8_t i = 0; i < lineCount; ++i) {
    if (basket[i].itemId == itemId) {
      if (basket[i].quantity < 99) ++basket[i].quantity;
      return;
    }
  }
  if (lineCount < 6) basket[lineCount++] = {itemId, 1};
}

static void undoLastChange() {
  if (!lineCount) return;
  if (basket[lineCount - 1].quantity > 1) --basket[lineCount - 1].quantity;
  else --lineCount;
}

static void sendBasket() {
  if (linkState != LINK_READY || tamperLatched) {
    drawScreen("ORDER NOT SENT", "Restaurant connection unavailable");
    return;
  }
  if (!lineCount) {
    drawScreen("YOUR ORDER", "Choose an item first");
    return;
  }
  // TODO: create and persist one order UUID + monotonic counter in NVS;
  // authenticate with ATECC608C; submit over TLS to local hub; retry the
  // identical UUID after timeout; show confirmed only after durable hub ACK.
  drawScreen("SENDING...", "Waiting for restaurant hub");
}

static void handleKeyPress(uint8_t key) {
  if (tamperLatched || linkState == LINK_LOCKED) {
    drawScreen("MENU LOCKED", "Please call restaurant staff");
    return;
  }
  if (key <= ITEM_6) {
    addItem(key + 1);
    drawScreen("ITEM ADDED", "Press UNDO to reverse last change");
  } else if (key == UNDO) {
    undoLastChange();
    drawScreen("UPDATED", "Review your selection");
  } else {
    sendBasket();
  }
}

static void scanInputs() {
  uint16_t inputs = 0xFFFF;
  if (!tcaReadInputs(inputs)) {
    linkState = LINK_LOCKED;
    drawScreen("INPUT FAULT", "Please call restaurant staff");
    return;
  }

  // TCA P1.0 is the normally-closed tamper loop. Intact = low;
  // open circuit / cut tether = high. Hardware pull-up is required.
  const bool tamperOpen = (inputs & (1u << 8)) != 0;
  if (tamperOpen && !tamperLatched) {
    tamperLatched = true;
    linkState = LINK_LOCKED;
    // TODO: persist tamper latch in protected NVS and report after reconnect.
    drawScreen("TAMPER DETECTED", "Call restaurant staff");
  }

  // P0.0..P0.7 map to six item keys, UNDO, SEND. Inputs are active-low.
  const uint8_t rawKeys = (uint8_t)(inputs & 0x00FF);
  const uint32_t now = millis();
  for (uint8_t i = 0; i < 8; ++i) {
    const bool rawPressed = (rawKeys & (1u << i)) == 0;
    const bool candidatePressed = (candidateKeys & (1u << i)) == 0;
    if (rawPressed != candidatePressed) {
      if (rawPressed) candidateKeys &= ~(1u << i);
      else candidateKeys |= (1u << i);
      keyCandidateSince[i] = now;
    }
    if (now - keyCandidateSince[i] >= DEBOUNCE_MS) {
      const bool stablePressed = (stableKeys & (1u << i)) == 0;
      const bool nextPressed = (candidateKeys & (1u << i)) == 0;
      if (stablePressed != nextPressed) {
        if (nextPressed) stableKeys &= ~(1u << i);
        else stableKeys |= (1u << i);
        if (nextPressed) handleKeyPress(i);
      }
    }
  }
}

void setup() {
  Serial.begin(115200);
  Wire.begin(I2C_SDA, I2C_SCL);
  Wire.setClock(100000); // Begin conservatively; validate bus capacitance.
  display.begin();

  // TCA9535 configuration: all pins are inputs. External 10k pull-ups
  // are required on the eight key lines and the normally-closed tamper loop.
  const bool expanderReady =
      tcaWrite(TCA_CONFIG_PORT0, 0xFF) &&
      tcaWrite(TCA_CONFIG_PORT1, 0xFF);
  if (!expanderReady) {
    linkState = LINK_LOCKED;
    drawScreen("HARDWARE FAULT", "Input controller not found");
    return;
  }

  uint16_t inputs = 0xFFFF;
  if (!tcaReadInputs(inputs) || (inputs & (1u << 8))) {
    tamperLatched = true;
    linkState = LINK_LOCKED;
    drawScreen("TAMPER / INPUT", "Call restaurant staff");
    return;
  }

  stableKeys = (uint8_t)(inputs & 0xFF);
  candidateKeys = stableKeys;
  drawScreen("SMARTMENU READY", "Connecting to restaurant...");
  // TODO: load device identity from ATECC608C; initialise signed firmware
  // policy, secure boot, Wi-Fi TLS and authenticated local hub handshake.
}

void loop() {
  const uint32_t now = millis();
  if (now - lastScanMs >= SCAN_INTERVAL_MS) {
    lastScanMs = now;
    scanInputs();
  }
  if (linkState == LINK_READY && now - lastHubHeartbeatMs > HUB_TIMEOUT_MS) {
    linkState = LINK_LOCKED;
    drawScreen("CONNECTION LOST", "Ordering is temporarily locked");
  }
  // TODO: authenticated Wi-Fi heartbeat/order state machine, NVS order queue,
  // MAX17048 battery monitoring, signed OTA and safe low-voltage shutdown.
  delay(2);
}
