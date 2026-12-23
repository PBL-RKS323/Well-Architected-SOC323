#!/bin/sh
# OPNsense r1, zona subnet Z01 sampai Z07. Bawaan hanya verifikasi.
# APPLY=1 mengganti label interface lama VLAN 10..70 menjadi nama zona,
# dengan backup config.xml dulu. Subnet, aturan, dan NAT tidak diubah.
# Catatan 17 Desember 2026: permitrootlogin di OPNsense adalah izin
# root login keseluruhan, bukan hanya password. Konfigurasi benar:
# Root Login aktif, Password Authentication nonaktif, key-only.
set -eu

echo "== Interface dan gateway zona =="
ifconfig | grep -E '^[a-z]|description:|inet 192\.168\.' || true
for gw in 192.168.10.1 192.168.20.1 192.168.30.1 192.168.40.1 \
          192.168.50.1 192.168.60.1 192.168.70.1; do
  ping -c 1 -t 2 "$gw" >/dev/null && echo "OK  $gw" || echo "FAIL $gw"
done

echo "== Layanan =="
for svc in lighttpd sshd suricata tailscaled; do
  pgrep -x "$svc" >/dev/null && echo "OK  $svc" || echo "FAIL $svc"
done
sockstat -4 -l | grep -E ':(22|443)[[:space:]]' || true
echo "GUI harus HTTPS 443 saja, SSH key-only dari Z07 dan Tailscale."

if [ "${APPLY:-0}" = "1" ]; then
  backup="/conf/backup/config-$(date +%Y%m%d-%H%M%S)-before-zone-rename.xml"
  cp /conf/config.xml "$backup"
  chmod 600 "$backup"
  echo "Backup: $backup"
  sed -i '' \
    -e 's|<descr>VLAN 10</descr>|<descr>Z01-DMZ</descr>|' \
    -e 's|<descr>VLAN 20</descr>|<descr>Z02-Client</descr>|' \
    -e 's|<descr>VLAN 30</descr>|<descr>Z03-SOC</descr>|' \
    -e 's|<descr>VLAN 40</descr>|<descr>Z04-Analyst</descr>|' \
    -e 's|<descr>VLAN 50</descr>|<descr>Z05-DC</descr>|' \
    -e 's|<descr>VLAN 60</descr>|<descr>Z06-DB-Primary</descr>|' \
    -e 's|<descr>VLAN 70</descr>|<descr>Z07-DB-Backup</descr>|' \
    /conf/config.xml
  echo "Label zona ditulis. Terapkan lewat GUI atau reboot terjadwal,"
  echo "lalu verifikasi tujuh gateway dan sesi SSH baru."
fi
