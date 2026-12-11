/*
  Управление углом SG90 потенциометром.
  SG90: сигнальный (обычно оранжевый/жёлтый) -> D9; красный -> +5V;
  коричневый/чёрный -> GND. Потенциометр: крайние -> 5V и GND, средний -> A0.
  Если серво питается от отдельного 5V источника, объедините его GND с GND Arduino.
*/
#include <Servo.h>
Servo servo;
const int potPin = A0;

void setup() {
  servo.attach(9);
}

void loop() {
  int value = analogRead(potPin);
  int angle = map(value, 0, 1023, 0, 180);
  servo.write(angle);
  delay(15);
}
