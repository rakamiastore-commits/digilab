# تطبيق أندرويد (الخيار 1) - Kivy + SQLite
اسم المحل: المكتبة الرقمية

هذا مشروع Kivy جاهز (مصدر) يمكن تجميعه إلى APK عبر Buildozer على لينكس/WSL.

## المتطلبات للتجميع (على جهازك)
- Linux (أو WSL2 على ويندوز)
- Python 3.10+
- buildozer + Android SDK/NDK (Buildozer يثبتها غالباً)

## خطوات سريعة (Linux/WSL)
1) ثبّت buildozer:
   pip install buildozer
2) ادخل إلى مجلد المشروع:
   cd maktaba_digital_android_kivy
3) جهّز buildozer:
   buildozer init
   (لقد وفرنا buildozer.spec جاهز—يمكنك تعديله حسب اسم الحزمة)
4) ابنِ APK:
   buildozer -v android debug

الملف الناتج سيكون داخل bin/

## بيانات الدخول الافتراضية
- admin / admin123
- cashier / cashier123

## ملاحظات
- يتم توليد PDF للإيصال ويمكن فتحه/مشاركته عبر زر "PDF/مشاركة" (يعتمد على دعم الجهاز).
- التقارير اليومي/الشهري نصية داخل التطبيق (يمكن لاحقاً تصدير PDF أيضاً).
