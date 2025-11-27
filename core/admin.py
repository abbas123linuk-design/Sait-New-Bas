# core/admin.py
from django.contrib import admin
from .models import SiteSetting, Branch, News, Student, Attendance

# ثبت مدل‌ها در پنل ادمین
admin.site.register(SiteSetting)
admin.site.register(Branch)
admin.site.register(News) # ✅ اطمینان از ثبت مدل News
admin.site.register(Student)
admin.site.register(Attendance)