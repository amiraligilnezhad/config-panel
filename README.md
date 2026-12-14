# پنل کانفیگ

پنل کانفیگ روی GitHub Pages؛ به‌روزرسانی و تست خودکار کانفیگ‌ها با GitHub Actions (بدون نیاز به کلادفلر یا سرور جدا).

## لینک‌ها

- پنل: https://amiraligilnezhad.github.io/config-panel/
- اشتراک: https://amiraligilnezhad.github.io/config-panel/sub.txt
- اشتراک Base64: https://amiraligilnezhad.github.io/config-panel/sub64.txt

لینک اشتراک را در برنامهٔ خود (v2rayNG، Streisand، Hiddify و مانند آن) به‌عنوان Subscription اضافه کنید.

## چطور کار می‌کند؟

1. GitHub Actions هر ۶ ساعت (و با اجرای دستی از تب Actions) اسکریپت `scripts/update.py` را اجرا می‌کند.
2. اسکریپت کانفیگ‌های عمومی VLESS/Trojan/VMess/SS را از منبع عمومی [barry-far/V2ray-Config](https://github.com/barry-far/V2ray-Config) می‌گیرد، تکراری‌ها و کانفیگ‌های نامعتبر را حذف می‌کند.
3. اتصال TCP هر سرور تست می‌شود و تا ۲۰۰ کانفیگ قابل دسترس، مرتب‌شده بر اساس تأخیر، نگه داشته می‌شود.
4. نتیجه به‌همراه صفحهٔ پنل (`index.html`) روی GitHub Pages منتشر می‌شود.

## توجه

- تست TCP از سرور گیت‌هاب انجام می‌شود؛ کارکرد نهایی به شبکهٔ شما بستگی دارد.
- این‌ها کانفیگ‌های عمومی‌اند؛ برای کارهای حساس از آن‌ها استفاده نکنید.
