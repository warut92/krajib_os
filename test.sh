#!/bin/bash
# เปิด ISO ล่าสุดใน QEMU:  ./test.sh  หรือ  ./test.sh --uefi
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
. ./krajib.conf
args=()
[ "${1:-}" != --uefi ] || args=(-bios /usr/share/ovmf/OVMF.fd)
exec qemu-system-x86_64 -enable-kvm -cpu host -smp 2 -m 2048 -vga virtio \
    -cdrom "out/$OS_ID-$OS_VERSION-amd64.iso" -nic user,model=virtio-net-pci \
    -audiodev pa,id=a -device intel-hda -device hda-duplex,audiodev=a "${args[@]}"
