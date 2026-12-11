/*
  Измерение расстояния модулем HC-SR04.
  HC-SR04 -> Arduino Uno: VCC -> 5V, GND -> GND, TRIG -> D9, ECHO -> D10.
  Результат в сантиметрах появляется в Serial Monitor (9600 бод).
*/
const int trigPin = 9;
const int echoPin = 10;

void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  unsigned long duration = pulseIn(echoPin, HIGH, 30000UL);
  if (duration == 0) {
    Serial.println("Нет эха");
  } else {
    float distanceCm = duration * 0.0343 / 2.0;
    Serial.print(distanceCm);
    Serial.println(" cm");
  }
  delay(300);
}
