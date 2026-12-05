#pragma once
// AI Thinker ESP32-CAM example, camera disabled by default, no SD card.
// Verify against your actual board. GPS UART pin assignment requires separate validation.
constexpr int WIFI_CHANNEL=6, SDA_PIN=13, SCL_PIN=14;
constexpr uint32_t SENSOR_MS=2000,NORMAL_MS=30000,FIRE_MS=5000,HEARTBEAT_MS=10000;
constexpr int MAX_HOPS=5, MAX_PENDING=48;
constexpr bool ENABLE_GPS=false;
constexpr int GPS_RX=3,GPS_TX=-1;
// These are uncalibrated demo alert thresholds, NOT scientific fire thresholds.
constexpr float DEMO_TEMP=50, DEMO_GAS=12000;
