from django.shortcuts import redirect, render

from .forms import RegistrationForm


def registration(request):
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        from django.contrib.auth import login
        login(request, user)
        return redirect('blog:index')

    return render(
        request,
        'registration/registration_form.html',
        {'form': form},
    )
