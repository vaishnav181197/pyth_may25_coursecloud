from django.shortcuts import render,redirect
from django.urls import reverse,reverse_lazy
from .forms import *
from django.views import View
from django.views.generic import CreateView,FormView,TemplateView,ListView,DetailView
from django.contrib.auth import authenticate,login,logout
from instrcutor.models import Course,Cart,Order,Module,Lesson
from django.db.models import Sum
from student.auth_decorator import signin_required
from django.utils.decorators import method_decorator
import razorpay
from decouple import config
# Create your views here.
RAZORPAY_KEY_ID = config('RAZORPAY_KEY_ID')
RAZORPAY_KEY_SECRET = config('RAZORPAY_KEY_SECRET')


class StudentRegistrationView(CreateView):
    template_name="student_register.html"
    form_class=StudentRegForm
    success_url=reverse_lazy('student-signin')
    

class LoginView(FormView):
    template_name="signin.html"
    form_class=LoginForm

    def post(self,request,*args,**kwargs):
        form=LoginForm(data=request.POST)
        if form.is_valid():
            uname=form.cleaned_data.get('username')
            pswd=form.cleaned_data.get('password')
            user=authenticate(request,username=uname,password=pswd)
            if user:
                login(request,user)
                if user.role=="Student":
                    return redirect('home')
                else:
                    return redirect(reverse('admin:login'))
            else:
                return redirect('student-signin')
        else:
            return render(request,"signin.html",{"form":form})


@method_decorator(signin_required,name="dispatch")
class IndexView(ListView):
    template_name="home.html"
    queryset=Course.objects.all()
    context_object_name="courses"

    def get_context_data(self, **kwargs):
        data=super().get_context_data(**kwargs)
        purchased_course=Order.objects.filter(student=self.request.user).values_list("course_object",flat=True)
        # print(purchased_course)
        data["purchased_course"]=purchased_course
        # print(data)
        return data

@method_decorator(signin_required,name="dispatch")
class CourseDetailsView(DetailView):
    template_name="course_details.html"
    queryset=Course.objects.all()
    
@method_decorator(signin_required,name="dispatch")
class AddToCartView(View):
    def get(self,request,*args,**kwargs):
        id=kwargs.get('pk')
        c_obj=Course.objects.get(id=id)
        user_object=request.user
        cartitem,created=Cart.objects.get_or_create(course_object=c_obj,user_object=user_object)
        print(created,"==========")
        return redirect('home')
        

@method_decorator(signin_required,name="dispatch")
class CartSummeryView(View):
    def get(self,request):
        qs=request.user.basket.all()
        cart_total=qs.values("course_object__price").aggregate(total=Sum("course_object__price")).get('total')
        return render(request,"cartSummery.html",{"carts":qs,"basket_total":cart_total})
    

@method_decorator(signin_required,name="dispatch")
class RemoveFromCartView(View):
    def get(self,request,*args,**kwargs):
        id=kwargs.get('pk')
        Cart.objects.get(id=id).delete()
        return redirect('cart-summery')


@method_decorator(signin_required,name="dispatch")
class CheeckoutView(View):
    def get(self,request,*args,**kwargs):
        basket_items=request.user.basket.all()
        order_total=sum([ci.course_object.price for ci in basket_items])
        order_instance=Order.objects.create(student=request.user,total=order_total)
        for ci in basket_items:
            order_instance.course_object.add(ci.course_object)
            ci.delete()
        
        if order_total>0:
            #authenticate
            client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
            #create order
            data = { "amount": int(order_total*100), "currency": "INR", "receipt": "order_rcptid_11" }
            payment = client.order.create(data=data)
            print(payment,"++++++++++++++++++++++++++")
            
            rzp_id=payment.get('id')
            order_instance.rzr_order_id=rzp_id
            context={
                "rzp_key_id":RAZORPAY_KEY_ID,
                "amount":int(order_total*100),
                "rzp_order_id":rzp_id
            }
            order_instance.save()

            return render(request,"payment.html",context)
        return redirect("home")
    

@method_decorator(signin_required,name="dispatch")
class MyCoursesView(View):
    def get(self,request,*args,**kwargs):
        orders=Order.objects.filter(student=request.user)
        print(orders)
        return render(request,"myCourses.html",{"orders":orders})

#lessondetails/2/watch?module=1&lesson=3
@method_decorator(signin_required,name="dispatch")
class LessonDetailsView(View):
    def get(self,request,*args,**kwargs):
        cid=kwargs.get('pk')
        course_instance=Course.objects.get(id=cid)
        #request.GET={module:1,lesson:3}   => request.GET.get('module')/request.GET.get('lesson')
        query_params=request.GET
        # if 'module' in query_params:
        #     module_id=query_params.get('module')
        module_id=query_params.get('module') if 'module' in query_params else course_instance.modules.all().first().id
        module_instance=Module.objects.get(id=module_id,course_object=course_instance)
        lesson_id=query_params.get('lesson') if 'lesson' in query_params else module_instance.lessons.all().first().id
        lesson_instance=Lesson.objects.get(id=lesson_id,module_object=module_instance)
        return render(request,"lesson-details.html",{"course":course_instance,"lesson":lesson_instance})
    

@method_decorator(signin_required,name="dispatch")
class LogoutView(View):
    def get(self,request,*args,**kwrgs):
        logout(request)
        return redirect('student-signin')
    

from django.views.decorators.csrf import csrf_exempt

@method_decorator(csrf_exempt,name="dispatch")
class PaymentVerifyView(View):
    def post(self,request):
        print(request.POST,"++++++++++++++++++++++++++++++++")
        return redirect('home')