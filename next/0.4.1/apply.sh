#!/bin/sh
# ใส่ชุด 0.4.1 ลงใน live/ (ยังไม่ build): next/0.4.1/apply.sh  รันซ้ำได้
set -e
cd "$(dirname "$(readlink -f "$0")")/../.."
n=next/0.4.1 i=live/config/includes.chroot_after_packages g=live/config/bootloaders/grub-pc
mkdir -p $i/etc/skel $g/krajib
cp -a $n/skel/. $i/etc/skel/
cp -a $n/usr $n/etc $i/
cp -a $n/bootloaders/grub-pc/. $g/
cp -a $n/usr/share/grub/themes/krajib/. $g/krajib/

p=live/config/package-lists/desktop.list.chroot
for pkg in gnome-mines gnome-sudoku sgt-puzzles plymouth pciutils; do grep -qx "$pkg" $p || echo "$pkg" >> $p; done

# หน้าโหลด: ระบบ live ต้องมีคำว่า splash ส่วนเครื่องที่ติดตั้งแล้ว Calamares เติมให้เอง
grep -q 'quiet splash' live/auto/config || sed -i 's/components quiet /components quiet splash /' live/auto/config
c=$i/etc/calamares/modules/grubcfg.conf
grep -q GRUB_THEME $c || sed -i 's|^defaults:|&\n  GRUB_THEME: "/usr/share/grub/themes/krajib/theme.txt"|' $c
grep -q 'quiet splash' live/auto/config && grep -q GRUB_THEME $c || { echo "ใส่ค่าไม่สำเร็จ" >&2; exit 1; }
echo "ใส่ชุด 0.4.1 แล้ว ต่อไปเปลี่ยนเลขรุ่น แล้ว ./build.sh --light"
