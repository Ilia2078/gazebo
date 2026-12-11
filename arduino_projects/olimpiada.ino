const byte ledPins[] = {2, 3, 4, 5, 6};
const byte buttonPin = 7;
const unsigned long debounceMs = 50;
const unsigned long intervalMs = 1000;
byte mode = 2;
byte currentLed = 0;
int lastReading = HIGH;
int stableButtonState = HIGH;
unsigned long lastDebounceTime = 0;
unsigned long lastActionTime = 0;
void allLeds(bool state) {
  for (byte i = 0; i < 5; i++) {
    digitalWrite(ledPins[i], state ? HIGH : LOW);
  }
}
void setup() {
  for (byte i = 0; i < 5; i++) {
    pinMode(ledPins[i], OUTPUT);
  }
  pinMode(buttonPin, INPUT_PULLUP);
  allLeds(LOW);
}
void loop() {
  readButton();
  runMode();
}
void readButton() {
  int reading = digitalRead(buttonPin);
  if (reading != lastReading) {
    lastDebounceTime = millis();
    lastReading = reading;
  }
  if (millis() - lastDebounceTime >= debounceMs) {
    if (reading != stableButtonState) {
      stableButtonState = reading;
      if (stableButtonState == LOW) {
        mode = (mode + 1) % 4;
        currentLed = 0;
        lastActionTime = millis();
        if (mode == 0) {
          allLeds(LOW);
          digitalWrite(ledPins[currentLed], HIGH);
        } else if (mode == 1) {
          allLeds(HIGH);
        } else if (mode == 2) {
          allLeds(HIGH);
        } else {
          allLeds(LOW);
        }
      }
    }
  }
}
void runMode() {
  unsigned long now = millis();
  if (mode == 0 && now - lastActionTime >= intervalMs) {
    lastActionTime = now;
    digitalWrite(ledPins[currentLed], LOW);
    currentLed = (currentLed + 1) % 5;
    digitalWrite(ledPins[currentLed], HIGH);
  }
  if (mode == 1 && now - lastActionTime >= intervalMs) {
    lastActionTime = now;
    for (byte i = 0; i < 5; i++) {
      digitalWrite(ledPins[i], !digitalRead(ledPins[i]));
    }
  }
}
