#!/bin/bash
# สร้าง ISO ของ Krajib OS ใน VM ของ Debian 13 (ไม่ต้องใช้ sudo และไม่แตะระบบของเครื่องนี้)
#   ./build.sh          สร้าง ISO ไว้ใน out/
#   ./build.sh --fast   บีบอัดน้อยลง เสร็จเร็วแต่ ISO ใหญ่ขึ้น (ไว้ทดสอบ)
#   ./build.sh --light  ใช้ CPU แรม และดิสก์น้อยลง ใช้เครื่องทำอย่างอื่นไปด้วยได้ แต่นานขึ้น
#   ./build.sh --fresh  ลบ VM เดิมแล้วเริ่มใหม่ทั้งหมด
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
. ./krajib.conf
W=$PWD/.build; IMG=debian-13-generic-amd64.qcow2
URL=https://cloud.debian.org/images/cloud/trixie/latest
PORT=${KRAJIB_SSH_PORT:-22022}
mkdir -p "$W" out

for c in qemu-system-x86_64 genisoimage curl ssh python3; do
    command -v $c >/dev/null || { echo "ไม่พบ $c: ติดตั้งด้วย sudo apt install qemu-system-x86 genisoimage curl openssh-client"; exit 1; }
done
[ -w /dev/kvm ] || { echo "ใช้ /dev/kvm ไม่ได้: เปิด virtualization ใน BIOS หรือเพิ่มตัวเองในกลุ่ม kvm"; exit 1; }

COMP=xz; CPUS=$(nproc); RAM=3072; DISK=
for a in "$@"; do
    case $a in
        --fast) COMP=zstd ;;
        --fresh) rm -f "$W/disk.qcow2" "$W/work.raw" ;;
        --light)
            CPUS=$(( $(nproc) / 2 )); [ "$CPUS" -ge 1 ] || CPUS=1
            RAM=2048
            # cache=none ไม่ให้งานเขียนของ VM ไปกองในแรมของเครื่องนี้ และจำกัดความเร็วดิสก์ไว้ไม่ให้เครื่องหน่วง
            DISK=,cache=none,throttling.bps-total=62914560,throttling.iops-total=2000
            # มีผลกับทุกคำสั่งที่สคริปต์นี้เรียก รวมถึง VM
            renice -n 19 -p $$ >/dev/null; ionice -c 3 -p $$ || true ;;
        *) echo "ไม่รู้จักตัวเลือก $a"; exit 1 ;;
    esac
done

if [ ! -f "$W/$IMG.ok" ]; then
    echo "==> ดาวน์โหลด Debian 13 และตรวจ checksum"
    curl -fsSL -o "$W/SHA512SUMS" $URL/SHA512SUMS
    check() { (cd "$W" && grep " $IMG\$" SHA512SUMS | sha512sum -c --quiet) 2>/dev/null; }
    if ! check; then
        # โหลดเป็นท่อน 4 ท่อนพร้อมกัน ท่อนไหนหลุดก็ลองเฉพาะท่อนนั้นใหม่
        size=$(curl -fsSIL $URL/$IMG | tr -d '\r' | awk 'tolower($1)=="content-length:"{n=$2} END{print n}')
        step=$((16 * 1024 * 1024)); rm -rf "$W/parts"; mkdir "$W/parts"
        get_part() {
            end=$(($2 + $3 - 1)); [ $end -lt "$4" ] || end=$(($4 - 1))
            for _ in $(seq 10); do
                curl -fsSL --speed-limit 1000 --speed-time 20 -r "$2-$end" -o "$1/$(printf %012d "$2")" "$5" && return 0; sleep 1
            done; return 1
        }
        export -f get_part
        seq 0 $step $((size - 1)) | xargs -P4 -I{} bash -c 'get_part "$@"' _ "$W/parts" {} $step "$size" $URL/$IMG
        cat "$W"/parts/* > "$W/$IMG"; rm -rf "$W/parts"
        check || { rm -f "$W/$IMG"; echo "checksum ไม่ตรง ลองรันใหม่อีกครั้ง"; exit 1; }
    fi
    touch "$W/$IMG.ok"
fi

[ -f "$W/key" ] || ssh-keygen -q -t ed25519 -N '' -C krajib-builder -f "$W/key"
if [ ! -f "$W/disk.qcow2" ]; then
    cp "$W/$IMG" "$W/disk.qcow2"
    rm -f "$W/work.raw"; truncate -s 30G "$W/work.raw"   # sparse: กินที่เท่าที่ใช้จริง
    mkdir -p "$W/seed"
    echo "instance-id: krajib-$(date +%s)" > "$W/seed/meta-data"
    printf '#cloud-config\ndisable_root: false\nusers:\n  - name: root\n    ssh_authorized_keys:\n      - %s\n' "$(cat "$W/key.pub")" > "$W/seed/user-data"
    genisoimage -quiet -output "$W/seed.iso" -volid cidata -joliet -rock "$W/seed/user-data" "$W/seed/meta-data"
fi

SSH=(ssh -q -i "$W/key" -p "$PORT" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=5 -o ServerAliveInterval=30 root@127.0.0.1)
stop() {
    [ -f "$W/vm.pid" ] || return 0   # qemu ลบไฟล์นี้เองเมื่อปิด
    pid=$(cat "$W/vm.pid")
    "${SSH[@]}" poweroff 2>/dev/null || true
    for _ in $(seq 30); do kill -0 "$pid" 2>/dev/null || return 0; sleep 1; done
    kill "$pid" 2>/dev/null || true
}
trap stop EXIT

echo "==> เปิด VM"
nice -n 15 qemu-system-x86_64 -enable-kvm -cpu host -smp "${KRAJIB_CPUS:-$CPUS}" -m "${KRAJIB_RAM:-$RAM}" \
    -drive file="$W/disk.qcow2",format=qcow2,if=none,id=sys"$DISK" -device virtio-blk-pci,drive=sys,bootindex=0 \
    -drive file="$W/work.raw",format=raw,if=none,id=work,discard=unmap"$DISK" \
    -device virtio-blk-pci,drive=work,serial=krajibwork \
    -drive file="$W/seed.iso",format=raw,if=virtio,media=cdrom,readonly=on \
    -nic user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:"$PORT"-:22 \
    -display none -serial file:"$W/vm.log" -daemonize -pidfile "$W/vm.pid"
for i in $(seq 60); do "${SSH[@]}" true && break; [ "$i" -lt 60 ] || { echo "VM ไม่ตอบ ดู $W/vm.log"; exit 1; }; sleep 2; done
"${SSH[@]}" 'timeout 60 cloud-init status --wait >/dev/null || true'

echo "==> สร้าง ISO (log: .build/build.log)"
tar c krajib.conf live builder website | "${SSH[@]}" 'rm -rf /root/krajib; mkdir /root/krajib; tar xo -C /root/krajib'
if ! "${SSH[@]}" "KRAJIB_COMP=$COMP bash /root/krajib/builder/make-iso.sh" 2>&1 | tee "$W/build.log"; then
    echo "build ไม่สำเร็จ"; exit 1
fi
N=$OS_ID-$OS_VERSION-amd64
# ใช้ SHA-256 จากใน VM เทียบกับไฟล์ที่คัดลอกออกมา อ่านซ้ำได้เพราะแรมเสียทำให้อ่านผิดเป็นบางครั้ง
"${SSH[@]}" "cat /root/work/out/$N.iso.sha256" > "out/$N.iso.sha256"
ok=
for _ in 1 2 3; do
    "${SSH[@]}" "cat /root/work/out/$N.iso" > "out/$N.iso.part"
    cp "out/$N.iso.sha256" "out/$N.iso.part.sha256"
    # อ่านทั้งไฟล์รวดเดียวอาจเพี้ยนทุกรอบ จึงอ่านซ้ำทีละช่วงแทน
    if builder/read-verified.py "out/$N.iso.part"; then ok=1; break; fi
done
[ -n "$ok" ] || { echo "คัดลอก ISO ออกมาแล้ว SHA-256 ไม่ตรง ลองรันใหม่ (ไฟล์อยู่ที่ out/$N.iso.part)"; exit 1; }
mv "out/$N.iso.part" "out/$N.iso"; rm -f "out/$N.iso.part.sha256"
"${SSH[@]}" "cat /root/work/out/$N.packages" > "out/$N.packages" || true
ls -lh "out/$N.iso"
