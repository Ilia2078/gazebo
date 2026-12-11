const byte ledPins[] = {2, 3, 4, 5, 6};
const byte buttonPin = 7;
const unsigned long stepInterval = 180;
const unsigned long debounceDelay = 35;
const unsigned long longPressTime = 700;

bool running = false;
bool reverseDirection = false;
int currentLed = 0;
unsigned long lastStepTime = 0;

bool lastButtonReading = LOW;
bool stableButtonState = LOW;
unsigned long lastDebounceTime = 0;
unsigned long pressStartedAt = 0;
bool longPressHandled = false;

void showLed() {
  for (byte i = 0; i < 5; i++) {
    digitalWrite(ledPins[i], LOW);
  }
  digitalWrite(ledPins[currentLed], HIGH);
}

void setup() {
  for (byte i = 0; i < 5; i++) {
    pinMode(ledPins[i], OUTPUT);
  }
  // Внешний pulldown 10 кОм: кнопка соединяет D7 с +5V при нажатии.
  pinMode(buttonPin, INPUT);
  showLed();
}

void loop() {
  unsigned long now = millis();
  bool reading = digitalRead(buttonPin);

  if (reading != lastButtonReading) {
    lastDebounceTime = now;
    lastButtonReading = reading;
  }

  if (now - lastDebounceTime >= debounceDelay && reading != stableButtonState) {
    stableButtonState = reading;
    if (stableButtonState == HIGH) {
      pressStartedAt = now;
      longPressHandled = false;
    } else if (!longPressHandled) {
      running = !running;
      lastStepTime = now;
    }
  }

  if (stableButtonState == HIGH && !longPressHandled && now - pressStartedAt >= longPressTime) {
    reverseDirection = !reverseDirection;
    longPressHandled = true;
  }

  if (running && now - lastStepTime >= stepInterval) {
    lastStepTime = now;
    currentLed += reverseDirection ? -1 : 1;
    if (currentLed < 0) currentLed = 4;
    if (currentLed > 4) currentLed = 0;
    showLed();
  }
}
