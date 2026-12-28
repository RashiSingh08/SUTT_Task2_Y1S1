from functools import wraps
from urllib.parse import urlencode
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.urls import reverse
from .models import Student

def profile_required(view):
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not Student.objects.filter(user = request.user).exists():
            query = urlencode({"next": request.get_full_path()})
            return redirect(f"{reverse('profile')}?{query}")
        return view(request, *args, **kwargs)
    return wrapper

