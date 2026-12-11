/*
  Вывод текста на LCD1602 с I2C-переходником.
  Arduino Uno -> I2C LCD: VCC -> 5V, GND -> GND, SDA -> A4, SCL -> A5.
  У некоторых плат Uno SDA/SCL также выведены отдельными контактами.
  Установите библиотеку LiquidCrystal_I2C через Менеджер библиотек IDE.
  Если дисплей не показывает текст, попробуйте адрес 0x3F вместо 0x27.
*/
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
LiquidCrystal_I2C lcd(0x27, 16, 2);

void setup() {
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Arduino Uno");
  lcd.setCursor(0, 1);
  lcd.print("LCD1602 I2C");
}

void loop() {
}
