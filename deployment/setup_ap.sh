#!/usr/bin/env bash
set -euo pipefail
# Raspberry Pi OS with NetworkManager. Run locally: this can disconnect SSH.
: "${AP_PASSWORD:?Set AP_PASSWORD first (8+ chars)}"
sudo nmcli connection add type wifi ifname wlan0 con-name fire-ap ssid FireRobot_Network
sudo nmcli connection modify fire-ap 802-11-wireless.mode ap 802-11-wireless.band bg 802-11-wireless.channel 6 ipv4.method shared ipv4.addresses 192.168.4.1/24 wifi-sec.key-mgmt wpa-psk wifi-sec.psk "$AP_PASSWORD"
sudo nmcli connection up fire-ap
