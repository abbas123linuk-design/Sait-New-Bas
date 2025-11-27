# core/forms.py (کد کامل و صحیح)
from django import forms
from django.contrib.auth.models import User
from .models import Branch, News, SiteSetting 
from django.core.exceptions import ValidationError

# --- Auth Forms ---
class LoginForm(forms.Form):
    username = forms.CharField(
        label='نام کاربری',
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'نام کاربری انگلیسی'})
    )
    password = forms.CharField(
        label='رمز عبور',
        widget=forms.PasswordInput(attrs={'placeholder': 'رمز عبور'})
    )

class SignUpForm(forms.Form):
    first_name = forms.CharField(label='نام', max_length=30)
    last_name = forms.CharField(label='نام خانوادگی', max_length=30)
    username = forms.CharField(label='نام کاربری', max_length=150)
    email = forms.EmailField(label='ایمیل', required=False)
    password = forms.CharField(label='رمز عبور', widget=forms.PasswordInput)
    confirm_password = forms.CharField(label='تکرار رمز عبور', widget=forms.PasswordInput)
    branch = forms.ModelChoiceField(
        queryset=Branch.objects.all(),
        label='انتخاب کلاس/شعبه',
        empty_label='--- انتخاب کنید ---'
    )
    teacher = forms.ModelChoiceField(
        queryset=User.objects.filter(is_staff=True),
        label='انتخاب استاد راهنما',
        empty_label='--- انتخاب کنید ---'
    )
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("رمزهای عبور وارد شده یکسان نیستند.")
        username = cleaned_data.get("username")
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("این نام کاربری قبلاً توسط شخص دیگری انتخاب شده است.")
        return cleaned_data

# --- Custom Manager Forms ---
class NewsForm(forms.ModelForm):
    class Meta:
        model = News
        fields = ['title', 'image', 'video_url', 'content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 5, 'placeholder': 'متن کامل خبر را وارد کنید...'}),
            'title': forms.TextInput(attrs={'placeholder': 'عنوان خبر'})
        }

class SiteSettingForm(forms.ModelForm):
    class Meta:
        model = SiteSetting
        fields = ['background_image']