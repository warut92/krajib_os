#!/bin/bash
# เปิด ISO ล่าสุดใน QEMU:  ./test.sh  หรือ  ./test.sh --uefi
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
. ./krajib.conf
args=()
# เปิดจากสำเนาในแรมที่ตรวจแล้ว: ถ้าดิสก์อ่านเพี้ยน โปรแกรมใหญ่อย่าง Firefox จะเปิดไม่ขึ้นทั้งที่ ISO ไม่เสีย
iso=$(mktemp /dev/shm/krajib-XXXXXX.iso)
trap 'rm -f "$iso" "$iso.part"' EXIT
builder/read-verified.py "out/$OS_ID-$OS_VERSION-amd64.iso" "$iso"
[ "${1:-}" != --uefi ] || args=(-bios /usr/share/ovmf/OVMF.fd)
qemu-system-x86_64 -enable-kvm -cpu host -smp 2 -m 2048 -vga virtio \
    -cdrom "$iso" -nic user,model=virtio-net-pci \
    -audiodev pa,id=a -device intel-hda -device hda-duplex,audiodev=a "${args[@]}"
