from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from blog.models import Post
from .forms import CustomUserCreationForm


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            send_mail(
                subject='Добро пожаловать в Блогикум!',
                message=(
                    f'Здравствуйте, {user.username}! '
                    'Спасибо за регистрацию.'
                ),
                from_email='from@example.com',
                recipient_list=[user.email],
                fail_silently=False,
            )
            return redirect('blog:index')
    else:
        form = CustomUserCreationForm()
    return render(
        request,
        'users/registration.html',
        {'form': form}
    )


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(
        author=profile_user
    ).order_by('-pub_date')
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'users/profile.html', {
        'profile_user': profile_user,
        'page_obj': page_obj,
    })


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = UserChangeForm(
            request.POST,
            instance=request.user
        )
        if form.is_valid():
            form.save()
            return redirect(
                'users:profile',
                username=request.user.username
            )
    else:
        form = UserChangeForm(instance=request.user)
    return render(
        request,
        'users/edit_profile.html',
        {'form': form}
    )
