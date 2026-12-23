#!/usr/bin/python3
"""คัดลอกไฟล์จากดิสก์ที่อ่านเพี้ยนเป็นบางครั้ง: read-verified.py ต้นทาง [ปลายทาง]

อ่านตรงจากดิสก์ทีละ 1 MB ซ้ำจนได้ข้อมูลตรงกันสองครั้ง แล้วเทียบกับ ต้นทาง.sha256
ถ้าไม่ใส่ปลายทาง จะตรวจอย่างเดียว
ปลายทางควรอยู่ในแรม เช่น /dev/shm จะได้ไม่ต้องอ่านจากดิสก์ซ้ำอีก
"""
import hashlib, mmap, os, sys

src = sys.argv[1]
dst = sys.argv[2] if len(sys.argv) > 2 else None
part = dst + '.part' if dst else os.devnull
want = open(src + '.sha256').read().split()[0]
size, block = os.path.getsize(src), 1 << 20
buf = mmap.mmap(-1, block)   # O_DIRECT ต้องใช้หน่วยความจำที่ตรงขอบหน้า
fd = os.open(src, os.O_RDONLY | os.O_DIRECT)
total, retried = hashlib.sha256(), 0
with open(part, 'wb') as out:
    for pos in range(0, size, block):
        seen = []
        while len(seen) < 20:
            data = buf[:min(os.preadv(fd, [buf], pos), size - pos)]
            if data in seen:
                break
            seen.append(data)
        else:
            sys.exit(f'อ่าน {src} ที่ตำแหน่ง {pos} ไม่ได้ผลตรงกันเลย')
        retried += len(seen) > 1
        total.update(data)
        out.write(data)
if total.hexdigest() != want:
    if dst:
        os.remove(part)
    sys.exit(f'{src}: SHA-256 ไม่ตรง ไฟล์บนดิสก์เสีย')
if dst:
    os.replace(part, dst)
print(f'SHA-256 ตรง (อ่านเพี้ยนและแก้แล้ว {retried} ช่วง)')
