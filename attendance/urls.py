from django.urls import path
from . import views

urlpatterns = [
    path('leaves/', views.leave_list_create, name='leave-list'),
    path('leaves/<int:pk>/', views.leave_detail, name='leave-detail'),
]