from django.urls import path
from .views import *


urlpatterns=[
    path('studentreg',StudentRegistrationView.as_view(),name="student-register"),
    path('signin',LoginView.as_view(),name="student-signin"),
    path('home',IndexView.as_view(),name="home"),
    path('coursedet/<int:pk>',CourseDetailsView.as_view(),name='course-details'),
    path('coursedet/<int:pk>/addtocart',AddToCartView.as_view(),name='add-to-cart'),
    path('cartsummery',CartSummeryView.as_view(),name='cart-summery'),
    path('cartremove/<int:pk>',RemoveFromCartView.as_view(),name='delete-cart'),
    path('checkout',CheeckoutView.as_view(),name="checkout"),
    path('mycourses',MyCoursesView.as_view(),name="my-courses"),
    path('lessondetails/<int:pk>',LessonDetailsView.as_view(),name="lesson-details"),
    path('signout',LogoutView.as_view(),name="sign-out"),
    path('paymentVerify',PaymentVerifyView.as_view(),name="payment-verify")
]