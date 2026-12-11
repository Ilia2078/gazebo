/*
  Тактовая кнопка переключает встроенный LED (D13).
  Подключение: один контакт кнопки -> D2, противоположный контакт -> GND.
  Используется внутренняя подтяжка INPUT_PULLUP, внешний резистор не нужен.
*/
const int buttonPin = 2;
const int ledPin = 13;
bool ledOn = false;
int lastReading = HIGH;
int stableButton = HIGH;
unsigned long lastChange = 0;

void setup() {
  pinMode(buttonPin, INPUT);
  pinMode(ledPin, OUTPUT);
}

void loop() {
  int reading = digitalRead(buttonPin);
  if (reading != lastReading) {
    lastChange = millis();
    lastReading = reading;
  }
  if (millis() - lastChange > 35 && reading != stableButton) {
    stableButton = reading;
    if (stableButton == LOW) {
      ledOn = !ledOn;
      digitalWrite(ledPin, ledOn ? HIGH : LOW);
    }
  }
}
