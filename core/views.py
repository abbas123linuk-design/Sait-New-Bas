from django.shortcuts import render, redirect, get_object_or_404
from .forms import SignUpForm, LoginForm, NewsForm, SiteSettingForm
from .models import SiteSetting, Student, Attendance, Branch, News 
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test 
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime

# ----------------------
# توابع کمکی
# ----------------------

def get_student_profile(user):
    try:
        return user.student
    except Student.DoesNotExist:
        return None

def is_news_manager(user):
    return user.is_authenticated and user.has_perm('core.change_news') and user.has_perm('core.change_sitesetting')

def is_teacher_of(user, student_id):
    try:
        student = Student.objects.get(id=student_id)
        return student.teacher == user
    except Student.DoesNotExist:
        return False

news_manager_required = user_passes_test(is_news_manager, login_url='/login/')

def get_site_background():
    """بازگرداندن مسیر عکس بک‌گراند سایت از SiteSetting"""
    setting = SiteSetting.objects.first()
    return setting.background_image.url if setting and setting.background_image else None

# ----------------------
# Viewهای اصلی
# ----------------------

def home(request):
    bg_url = get_site_background()
    return render(request, 'core/home.html', {'bg_url': bg_url})

# ----------------------
# احراز هویت
# ----------------------

def signup_view(request):
    background = get_site_background()
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name']
            )
            Student.objects.create(
                user=user,
                branch=form.cleaned_data['branch'],
                teacher=form.cleaned_data['teacher']
            )
            messages.success(request, 'ثبت‌نام با موفقیت انجام شد. می‌توانید وارد شوید.')
            return redirect('login')
        else:
            for error in form.non_field_errors():
                messages.error(request, error)
            for field, errors in form.errors.items():
                if field != '__all__':
                    for error in errors:
                        messages.error(request, f"{form.fields[field].label}: {error}")
    else:
        form = SignUpForm()
    
    return render(request, 'core/signup.html', {'form': form, 'background': background})

def login_view(request):
    background = get_site_background()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user:
                login(request, user)
                messages.success(request, f'خوش آمدید، {user.first_name}!')
                return redirect('teacher_panel' if user.is_staff else 'student_dashboard')
            else:
                messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')
    else:
        form = LoginForm()
    
    return render(request, 'core/login.html', {'form': form, 'background': background})

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'شما با موفقیت خارج شدید.')
    return redirect('home')

# ----------------------
# داشبوردها
# ----------------------

@login_required
def student_dashboard(request):
    if request.user.is_staff:
        return redirect('teacher_panel') 
        
    student_profile = get_student_profile(request.user)
    if not student_profile:
        messages.error(request, "پروفایل دانش‌آموزی شما یافت نشد.")
        logout(request)
        return redirect('login')

    context = {
        'student': student_profile,
        'total_coins': student_profile.coins,
        'background': get_site_background(),
    }
    return render(request, 'core/student_dashboard.html', context)

@login_required
def teacher_panel(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    all_branches = Branch.objects.filter(student__teacher=request.user).distinct().order_by('name')
    my_students_queryset = Student.objects.filter(teacher=request.user)
    
    selected_branch_id = request.GET.get('branch')
    if selected_branch_id and selected_branch_id != 'all':
        try:
            branch_id = int(selected_branch_id)
            my_students_queryset = my_students_queryset.filter(branch_id=branch_id)
        except ValueError:
            pass

    my_students = my_students_queryset.order_by('branch__name')
    
    attendance_stats = []
    for student in my_students:
        present_count = Attendance.objects.filter(student=student, is_present=True).count()
        absent_count = Attendance.objects.filter(student=student, is_present=False).count()
        attendance_stats.append({
            'student': student,
            'present': present_count,
            'absent': absent_count,
            'total_coins': student.coins,
        })

    context = {
        'my_students': attendance_stats,
        'page_title': 'پنل استاد',
        'all_branches': all_branches,
        'selected_branch_id': selected_branch_id,
        'background': get_site_background(),
    }
    return render(request, 'core/teacher_panel.html', context)

# ----------------------
# حضور و غیاب
# ----------------------

@login_required
def take_attendance(request, student_id):
    if not request.user.is_staff:
        return redirect('student_dashboard')
    if not is_teacher_of(request.user, student_id):
        messages.error(request, 'شما اجازه دسترسی به این دانش‌آموز را ندارید.')
        return redirect('teacher_panel')

    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        date_str = request.POST.get('date')
        is_present_val = request.POST.get('is_present')
        note = request.POST.get('note', '')

        try:
            attendance_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            is_present = is_present_val == 'True'
        except (ValueError, TypeError):
            messages.error(request, 'تاریخ یا وضعیت حضور و غیاب نامعتبر است.')
            return redirect('take_attendance', student_id=student_id)

        attendance_record, created = Attendance.objects.update_or_create(
            student=student,
            date=attendance_date,
            defaults={'is_present': is_present, 'note': note}
        )
        
        msg = f'حضور و غیاب {student.user.get_full_name()} برای تاریخ {date_str} '
        msg += 'ثبت شد.' if created else 'به‌روزرسانی شد.'
        messages.success(request, msg)

        return redirect('teacher_panel')

    context = {
        'student': student,
        'page_title': f'ثبت حضور و غیاب {student.user.get_full_name()}',
        'today': timezone.now().date(),
        'background': get_site_background(),
    }
    return render(request, 'core/take_attendance.html', context)

@login_required
def award_coins(request, student_id):
    if not request.user.is_staff:
        return redirect('student_dashboard')
    if not is_teacher_of(request.user, student_id):
        messages.error(request, 'شما اجازه دسترسی به این دانش‌آموز را ندارید.')
        return redirect('teacher_panel')

    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        coin_amount = request.POST.get('coin_amount')
        try:
            amount = int(coin_amount)
            if amount <= 0:
                raise ValueError
        except (ValueError, TypeError):
            messages.error(request, 'مقدار سکه باید یک عدد صحیح مثبت باشد.')
            return redirect('teacher_panel')

        student.coins += amount
        student.save()
        messages.success(request, f'{amount} سکه با موفقیت به {student.user.get_full_name()} اهدا شد. مجموع سکه‌ها: {student.coins}')
        
    return redirect('teacher_panel')

# ----------------------
# اخبار
# ----------------------

@login_required
def news_list(request):
    news_items = News.objects.filter(date_posted__lte=timezone.now()).order_by('-date_posted')
    return render(request, 'core/news_list.html', {'news_items': news_items, 'page_title': 'اخبار', 'background': get_site_background()})

@login_required
def news_detail_view(request, pk):
    item = get_object_or_404(News, pk=pk)
    return render(request, 'core/news_detail.html', {'item': item, 'page_title': item.title, 'background': get_site_background()})

# ----------------------
# حضور و غیاب و امتیازات دانش‌آموز
# ----------------------

@login_required
def my_attendance(request):
    student_profile = get_student_profile(request.user)
    if not student_profile:
        messages.error(request, "پروفایل شما یافت نشد.")
        return redirect('student_dashboard')
    
    attendance_records = Attendance.objects.filter(student=student_profile).order_by('-date')
    
    context = {
        'attendance_records': attendance_records,
        'page_title': 'حضور و غیاب من',
        'background': get_site_background(),
    }
    return render(request, 'core/my_attendance.html', context)

@login_required
def my_scores(request):
    student_profile = get_object_or_404(Student, user=request.user)
    return render(request, 'core/my_scores.html', {'student': student_profile, 'page_title': 'امتیازات من', 'background': get_site_background()})

# ----------------------
# مدیریت اخبار و سایت
# ----------------------

@news_manager_required
def news_manager_panel(request):
    news_list_data = News.objects.all().order_by('-date_posted')
    return render(request, 'core/news_manager/panel.html', {'news_list': news_list_data, 'page_title': 'داشبورد مدیر محتوا', 'background': get_site_background()})

@news_manager_required
def news_create_view(request):
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'خبر جدید با موفقیت ثبت شد.')
            return redirect('news_manager_panel')
    else:
        form = NewsForm()
    return render(request, 'core/news_manager/news_form.html', {'form': form, 'page_title': 'افزودن خبر جدید', 'background': get_site_background()})

@news_manager_required
def news_edit_view(request, pk):
    item = get_object_or_404(News, pk=pk)
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'خبر با موفقیت ویرایش شد.')
            return redirect('news_manager_panel')
    else:
        form = NewsForm(instance=item)
    return render(request, 'core/news_manager/news_form.html', {'form': form, 'page_title': f'ویرایش خبر: {item.title}', 'background': get_site_background()})

@news_manager_required
def sitesetting_edit_view(request):
    setting, created = SiteSetting.objects.get_or_create(pk=1)
    if request.method == 'POST':
        form = SiteSettingForm(request.POST, request.FILES, instance=setting)
        if form.is_valid():
            form.save()
            messages.success(request, 'پس‌زمینه سایت با موفقیت به‌روز شد.')
            return redirect('news_manager_panel')
    else:
        form = SiteSettingForm(instance=setting)
    return render(request, 'core/news_manager/sitesetting_form.html', {'form': form, 'page_title': 'تنظیمات پس‌زمینه سایت', 'background': get_site_background()})
