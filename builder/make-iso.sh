#!/bin/bash
# รันเป็น root ใน VM: สร้าง ISO จาก /root/krajib
set -euo pipefail
cd /root/krajib
. ./krajib.conf
export DEBIAN_FRONTEND=noninteractive
# HTTPS จับข้อมูลที่เสียระหว่างทางได้ทันที apt จึงโหลดใหม่เองแทนที่จะล้มด้วย Hash Sum mismatch
echo 'Acquire::Retries "10";' > /etc/apt/apt.conf.d/80krajib-retries
D=/dev/disk/by-id/virtio-krajibwork
# btrfs เก็บข้อมูลสองชุดพร้อม checksum: SSD ที่อ่านเพี้ยนเป็นบางครั้งจะถูกจับได้ และใช้อีกชุดแทนเอง
if [ "$(blkid -o value -s TYPE "$D")" != btrfs ]; then
    command -v mkfs.btrfs >/dev/null || { apt-get update -q; apt-get install -qy --no-install-recommends btrfs-progs; }
    mkfs.btrfs -q -f -d dup -m dup "$D"
fi
mkdir -p /root/work
mountpoint -q /root/work || mount -o discard "$D" /root/work
if ! command -v lb >/dev/null || ! command -v msgfmt >/dev/null || [ ! -x /usr/lib/qt6/bin/lrelease ]; then
    apt-get update -q
    apt-get install -qy --no-install-recommends live-build debootstrap xorriso squashfs-tools \
        mtools dosfstools rsync grub-pc-bin grub-efi-amd64-bin qt6-l10n-tools gettext
fi
# /root/work เก็บ cache แพ็กเกจไว้ รอบต่อไปจึงเร็วขึ้น
btrfs device stats /root/work || true
mkdir -p /root/work/live
cp krajib.conf /root/work/
cd /root/work/live
[ ! -d config ] || lb clean
# cache รุ่นเก่าไม่มี ca-certificates จึงใช้ HTTPS ไม่ได้
[ ! -d cache/bootstrap ] || [ -e cache/bootstrap/usr/sbin/update-ca-certificates ] || rm -rf cache/bootstrap
rm -rf auto config installer translations
cp -a /root/krajib/live/. .
# คำแปลไทยของตัวติดตั้ง
i=config/includes.chroot_after_packages
/usr/lib/qt6/bin/lrelease installer/calamares-krajib_th.ts -qm $i/etc/calamares/branding/krajib/lang/calamares-krajib_th.qm
mkdir -p $i/usr/share/locale/th/LC_MESSAGES
msgfmt -o $i/usr/share/locale/th/LC_MESSAGES/calamares-python.mo installer/calamares-python_th.po
msgfmt -o $i/usr/share/locale/th/LC_MESSAGES/lightdm-gtk-greeter.mo installer/lightdm-gtk-greeter_th.po
# คำแปลที่โปรแกรมของ Debian ยังไม่มี: krajib-l10n เติมลงในระบบอีกที
for po in translations/*.po; do
    msgfmt -o "$i/usr/share/krajib/l10n/$(basename "$po" .po).mo" "$po"
done
# เว็บกระจิบ เป็นหน้าแรกของ Firefox
cp -a /root/krajib/website $i/usr/share/krajib/
lb config
# แกะ ISO ที่ได้ แล้วเทียบทุกไฟล์กับ checksum ของแพ็กเกจ Debian: เครื่องที่แรมเสียทำให้ไฟล์ข้างในเสียได้โดย build ไม่ล้ม
check_iso() {
    local t=/root/work/check bad
    rm -rf $t; mkdir $t
    xorriso -osirrox on -indev ./*.iso -extract /live $t/live 2>/dev/null || { echo "ตรวจ ISO: อ่านไม่ได้"; return 1; }
    unsquashfs -q -n -d $t/root $t/live/filesystem.squashfs > $t/log 2>&1 || { tail -5 $t/log; return 1; }
    for f in $t/live/initrd* $t/live/vmlinuz*; do
        cmp "$f" "$t/root/boot/$(basename "$f")" || return 1
        case $f in *initrd*) lsinitramfs "$f" >/dev/null || return 1 ;; esac
    done
    # ไฟล์ที่ Krajib ตั้งใจแก้ และไฟล์ที่ krajib-slim ไม่ได้ติดตั้ง ไม่นับ
    bad=$(cd $t/root && cat var/lib/dpkg/info/*.md5sums | LC_ALL=C md5sum -c --quiet --ignore-missing 2>&1 \
        | grep -E ': FAILED|Input/output' \
        | grep -vE '^usr/(lib/os-release:|share/X11/xkb/rules/|share/applications/|share/polkit-1/actions/|share/backgrounds/xfce/|share/xsessions/|share/locale/.*/LC_MESSAGES/|share/X11/xkb/symbols/th:|share/desktop-directories/xfce-science\.directory:|share/xfce4/panel/plugins/whiskermenu\.desktop:)' || true)
    [ -z "$bad" ] || { echo "ตรวจ ISO: ไฟล์ไม่ตรงกับแพ็กเกจ"; echo "$bad"; return 1; }
    rm -rf $t; echo "ตรวจ ISO: ไฟล์ข้างในครบและตรงกับแพ็กเกจ"
}
for try in 1 2 3; do
    ! { lb build && check_iso; } || break
    [ "$try" -lt 3 ] || exit 1
    echo "==> build ล้ม ลองใหม่ครั้งที่ $((try + 1)) (ใช้แพ็กเกจจาก cache)"
    lb clean; lb config
done
# เก็บในดิสก์ build เพราะดิสก์ระบบของ VM มีแค่ 3 GB
mkdir -p /root/work/out; rm -f /root/work/out/* /root/*.iso
mv ./*.iso "/root/work/out/$OS_ID-$OS_VERSION-amd64.iso"
(cd /root/work/out && sha256sum "$OS_ID-$OS_VERSION-amd64.iso" > "$OS_ID-$OS_VERSION-amd64.iso.sha256")
echo "จำนวนครั้งที่ดิสก์อ่านเพี้ยนและแก้ได้:"; btrfs device stats /root/work | grep corruption || true
cp chroot.packages.live "/root/work/out/$OS_ID-$OS_VERSION-amd64.packages" 2>/dev/null || true
