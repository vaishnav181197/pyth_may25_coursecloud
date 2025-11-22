from django.contrib import messages
from django.shortcuts import redirect


# a special function that can change functionality of a function, without changing its body content


def signin_required(fn):
    def wrapper(request,*args,**kwargs):
        if request.user.is_authenticated:
            return fn(request,*args,**kwargs)
        else:
            messages.error(request,"Invalid Request.Please Login First!")
            return redirect('student-signin')
    return wrapper
