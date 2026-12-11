/*
  Чтение освещённости фоторезистора (LDR) через делитель напряжения.
  Соединение: 5V -> LDR -> узел A0 -> резистор 10 кОм -> GND.
  Значение отправляется в Serial Monitor со скоростью 9600 бод.
*/
const int sensorPin = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(sensorPin));
  delay(250);
}
