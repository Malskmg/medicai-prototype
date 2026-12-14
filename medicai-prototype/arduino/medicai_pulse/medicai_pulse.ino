// Sketch de démonstration MAX30102 — non testé sur matériel dans ce dépôt.
// Bibliothèque : SparkFun MAX3010x Pulse and Proximity Sensor Library.
// Sortie série (115200 bauds) : "bpm,ir" par ligne.
#include <Wire.h>
#include "MAX30105.h"
#include "heartRate.h"

MAX30105 particleSensor;
long lastBeat = 0;
float beatsPerMinute = 0;

void setup() {
  Serial.begin(115200);
  if (!particleSensor.begin(Wire, I2C_SPEED_FAST)) {
    Serial.println("MAX30102 not found");
    while (1);
  }
  particleSensor.setup();
  particleSensor.setPulseAmplitudeRed(0x0A);
  particleSensor.setPulseAmplitudeGreen(0);
}

void loop() {
  long irValue = particleSensor.getIR();
  if (checkForBeat(irValue)) {
    long delta = millis() - lastBeat;
    lastBeat = millis();
    beatsPerMinute = 60 / (delta / 1000.0);
    if (irValue > 50000 && beatsPerMinute > 20 && beatsPerMinute < 255) {
      Serial.print(beatsPerMinute);
      Serial.print(",");
      Serial.println(irValue);
    }
  }
}
