// ใช้ภาษาตามระบบ และขอหน้าเว็บภาษาไทยก่อน
pref("intl.locale.requested", "");
pref("intl.accept_languages", "th, en-US, en");
// หน้าแรกคือเว็บกระจิบฉบับในเครื่อง (คัดลอกจาก website/ ตอนสร้าง ISO) เปิดได้แม้ไม่ต่อเน็ต
// เมื่อมีที่อยู่บนเน็ตแล้ว ให้เปลี่ยนที่บรรทัดนี้
pref("browser.startup.homepage", "file:///usr/share/krajib/website/index.html");
// ไม่ให้หน้าต้อนรับของ Firefox ขึ้นแทนหน้าแรกในครั้งแรกที่เปิด
pref("browser.aboutwelcome.enabled", false);
pref("startup.homepage_welcome_url", "");
