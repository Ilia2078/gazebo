/*
  Управление встроенным LED командой Bluetooth через HC-05.
  HC-05 -> Arduino Uno: VCC -> 5V (для breakout-платы с регулятором), GND -> GND,
  TXD -> D10, RXD <- D11 через делитель напряжения до ~3,3 В.
  Откройте Bluetooth-терминал и отправьте символ 1 (включить) или 0 (выключить).
  Часто PIN сопряжения HC-05: 1234 или 0000.
*/
#include <SoftwareSerial.h>
SoftwareSerial bluetooth(10, 11); // RX Arduino, TX Arduino
const int ledPin = 13;

void setup() {
  pinMode(ledPin, OUTPUT);
  bluetooth.begin(9600);
}

void loop() {
  if (bluetooth.available()) {
    char command = bluetooth.read();
    if (command == '1') digitalWrite(ledPin, HIGH);
    if (command == '0') digitalWrite(ledPin, LOW);
  }
}
