from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm, CustomAuthenticationForm

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
    else:
        form = CustomAuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

def social_mock_login(request):
    # Simulating a social login securely
    try:
        user = User.objects.get(email="demo_social@explorify.com")
    except User.DoesNotExist:
        user = User.objects.create(email="demo_social@explorify.com", first_name="Demo", last_name="User")
        user.set_password("password123")
        user.save()
    
    # Must specify backend to prevent login errors in modern Django
    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    return redirect('dashboard')

@login_required
def profile_view(request):
    if request.method == 'POST':
        request.user.email = request.POST.get('email', request.user.email)
        request.user.first_name = request.POST.get('first_name', request.user.first_name)
        request.user.last_name = request.POST.get('last_name', request.user.last_name)
        if 'profile_photo' in request.FILES:
            request.user.profile_photo = request.FILES['profile_photo']
        request.user.save()
        return redirect('profile')
    return render(request, 'accounts/profile.html')
