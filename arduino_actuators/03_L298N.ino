/*
  Управление скоростью и направлением одного DC-мотора через L298N.
  Arduino Uno -> L298N: ENA -> D5 (снимите перемычку ENA), IN1 -> D7, IN2 -> D8.
  Мотор -> OUT1 и OUT2. GND Arduino -> GND L298N.
  Моторное питание подключите к клемме +12V/Vs и GND L298N по напряжению мотора.
  Не питайте мотор от 5V Arduino. Для мотора нужна внешняя батарея/БП.
*/
const int enA = 5;
const int in1 = 7;
const int in2 = 8;

void setup() {
  pinMode(enA, OUTPUT);
  pinMode(in1, OUTPUT);
  pinMode(in2, OUTPUT);
}

void loop() {
  // Вперёд, средняя скорость
  digitalWrite(in1, HIGH);
  digitalWrite(in2, LOW);
  analogWrite(enA, 180);
  delay(2000);

  // Остановка
  analogWrite(enA, 0);
  delay(1000);

  // Назад, меньшая скорость
  digitalWrite(in1, LOW);
  digitalWrite(in2, HIGH);
  analogWrite(enA, 120);
  delay(2000);

  analogWrite(enA, 0);
  delay(1000);
}
