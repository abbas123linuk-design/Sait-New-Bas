# core/models.py 

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class SiteSetting(models.Model):
    """تنظیمات کلی سایت مانند پس‌زمینه صفحه ورود"""
    background_image = models.ImageField(upload_to='settings/', blank=True, null=True, verbose_name='عکس پس‌زمینه')

    def __str__(self):
        return "تنظیمات سایت"
    
    class Meta:
        verbose_name = "تنظیمات سایت"
        verbose_name_plural = "تنظیمات سایت"

class Branch(models.Model):
    """شعبه یا کلاس‌های آموزشی"""
    name = models.CharField(max_length=100, verbose_name='نام شعبه/کلاس')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'شعبه'
        verbose_name_plural = 'شعبات'

class Student(models.Model):
    """پروفایل دانش‌آموز مرتبط با کاربر Django"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='کاربر')
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True, verbose_name='شعبه')
    teacher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, limit_choices_to={'is_staff': True}, related_name='assigned_students', verbose_name='استاد راهنما')
    coins = models.IntegerField(default=0, verbose_name='امتیازات (سکه)')

    def __str__(self):
        branch_name = self.branch.name if self.branch else "بدون شعبه"
        return f"{self.user.first_name} {self.user.last_name} ({branch_name})" 

    class Meta:
        verbose_name = 'دانش‌آموز'
        verbose_name_plural = 'دانش‌آموزان'

class Attendance(models.Model):
    """سوابق حضور و غیاب"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name='دانش‌آموز')
    date = models.DateField(default=timezone.now, verbose_name='تاریخ')
    is_present = models.BooleanField(default=False, verbose_name='حاضر است؟')
    note = models.TextField(blank=True, verbose_name='توضیحات')

    def __str__(self):
        status = "حاضر" if self.is_present else "غایب"
        return f"{self.student.user.username} - {self.date} - {status}"

    class Meta:
        verbose_name = 'حضور و غیاب'
        verbose_name_plural = 'حضور و غیاب'
        unique_together = ('student', 'date')

class News(models.Model):
    """اخبار و اطلاعیه‌ها"""
    title = models.CharField(max_length=200, verbose_name='عنوان خبر')
    image = models.ImageField(upload_to='news_images/', blank=True, null=True, verbose_name='تصویر')
    video_url = models.URLField(blank=True, verbose_name='لینک آپارات/یوتوب')
    content = models.TextField(verbose_name='متن کامل خبر')
    date_posted = models.DateTimeField(default=timezone.now, verbose_name='تاریخ انتشار')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'خبر'
        verbose_name_plural = 'اخبار و اطلاعیه‌ها'