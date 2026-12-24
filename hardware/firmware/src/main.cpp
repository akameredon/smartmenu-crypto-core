#include <Arduino.h>
#include <Wire.h>
#include <U8g2lib.h>

// Prototype scaffold only. Confirm every GPIO against the exact ESP32-C3
// module datasheet before PCB layout. No production secrets belong here.
static constexpr uint8_t KEY_PINS[] = {0, 1, 2, 3, 4, 5, 6, 7};
static constexpr uint8_t KEY_COUNT = sizeof(KEY_PINS) / sizeof(KEY_PINS[0]);
static constexpr uint8_t TAMPER_PIN = 10;
static constexpr uint8_t OLED_SDA = 8;
static constexpr uint8_t OLED_SCL = 9;

enum Key : uint8_t { ITEM_1, ITEM_2, ITEM_3, ITEM_4, ITEM_5, ITEM_6, UNDO, SEND };
enum LinkState : uint8_t { LINK_OFFLINE, LINK_AUTHENTICATING, LINK_READY, LINK_LOCKED };
struct BasketLine { uint8_t itemId; uint8_t quantity; };
static BasketLine basket[6];
static uint8_t lineCount = 0;
static LinkState linkState = LINK_OFFLINE;
static bool tamperLatched = false;
static uint32_t lastHubHeartbeatMs = 0;
static bool lastKeyState[KEY_COUNT] = {};
static uint32_t lastDebounceMs[KEY_COUNT] = {};
static constexpr uint32_t DEBOUNCE_MS = 35;
static constexpr uint32_t HUB_TIMEOUT_MS = 30000;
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
  if (!lineCount) { drawScreen("YOUR ORDER", "Choose an item first"); return; }
  // TODO: persist UUID + counter + basket in NVS, authenticate with secure
  // element, POST to local hub, retry same UUID and wait for durable ACK.
  drawScreen("SENDING...", "Waiting for restaurant hub");
}
static void handleKey(uint8_t key) {
  if (tamperLatched || linkState == LINK_LOCKED) {
    drawScreen("MENU LOCKED", "Please call restaurant staff"); return;
  }
  if (key <= ITEM_6) { addItem(key + 1); drawScreen("ITEM ADDED", "Press UNDO to remove last change"); }
  else if (key == UNDO) { undoLastChange(); drawScreen("UPDATED", "Review your selection"); }
  else sendBasket();
}
void setup() {
  Serial.begin(115200);
  for (uint8_t i = 0; i < KEY_COUNT; ++i) {
    pinMode(KEY_PINS[i], INPUT_PULLUP);
    lastKeyState[i] = digitalRead(KEY_PINS[i]);
  }
  pinMode(TAMPER_PIN, INPUT_PULLUP); // NC loop; confirm board polarity.
  Wire.begin(OLED_SDA, OLED_SCL);
  display.begin();
  drawScreen("SMARTMENU READY", "Connecting to restaurant...");
  // TODO: load device identity from secure element; never store fleet keys in firmware.
}
void loop() {
  const uint32_t now = millis();
  if (digitalRead(TAMPER_PIN) == HIGH && !tamperLatched) {
    tamperLatched = true;
    linkState = LINK_LOCKED;
    // TODO: persist tamper latch in NVS and report on authenticated reconnect.
    drawScreen("TAMPER DETECTED", "Call restaurant staff");
  }
  for (uint8_t i = 0; i < KEY_COUNT; ++i) {
    const bool current = digitalRead(KEY_PINS[i]);
    if (current != lastKeyState[i] && now - lastDebounceMs[i] >= DEBOUNCE_MS) {
      lastDebounceMs[i] = now;
      lastKeyState[i] = current;
      if (current == LOW) handleKey(i);
    }
  }
  if (linkState == LINK_READY && now - lastHubHeartbeatMs > HUB_TIMEOUT_MS) {
    linkState = LINK_LOCKED;
    drawScreen("CONNECTION LOST", "Ordering is temporarily locked");
  }
  // TODO: authenticated local Wi-Fi state machine, hub heartbeat, signed OTA,
  // fuel-gauge sampling and safe low-voltage shutdown.
  delay(5);
}
