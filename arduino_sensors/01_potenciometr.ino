/*
  Потенциометр управляет яркостью LED (ШИМ).
  Подключение Arduino Uno:
  Потенциометр: крайний вывод -> 5V, другой крайний -> GND, средний (ползунок) -> A0.
  LED: D9 -> резистор 220–330 Ом -> анод LED (длинная ножка); катод -> GND.
*/
const int potPin = A0;
const int ledPin = 9;

void setup() {
  pinMode(ledPin, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int value = analogRead(potPin);          // 0..1023
  int brightness = map(value, 0, 1023, 0, 255);
  analogWrite(ledPin, brightness);
  Serial.println(value);
  delay(10);
}
