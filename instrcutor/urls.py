from django.urls import path
from .views import *


urlpatterns=[
    path('instructorreg',InstructorCreateView.as_view(),name='inscreate')
]