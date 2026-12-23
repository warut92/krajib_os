# console แบบข้อความวาดสระและวรรณยุกต์ไทยไม่ได้ จึงแสดงข้อความเป็นอังกฤษเฉพาะที่นั่น
if [ "$TERM" = linux ]; then
    export LC_MESSAGES=en_US.UTF-8 LC_TIME=en_US.UTF-8
    unset LANGUAGE
fi
