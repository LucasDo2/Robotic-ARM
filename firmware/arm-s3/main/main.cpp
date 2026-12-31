#include <Arduino.h>
#include "controller.hpp"

#ifndef CONFIG_IDF_TARGET_ESP32S3
#error This build is only for the ESP32-S3
#endif

// Intentionally no GPIO, transport, or command source.
static arm::MockDriver driver;
static arm::Controller controller(arm::Config{}, driver);
void setup() { controller.stop(); }
void loop() {
    controller.tick(millis());
    delay(1);
}

