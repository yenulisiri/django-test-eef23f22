from django.urls import path
from . import views

urlpatterns = [
    path('calculate/', views.CalculatorAPIView.as_view(), name='calculator'),
    path('calculations/', views.CalculatorAPIView.as_view(), name='calculations_list'),
    path('calculations/<int:pk>/', views.CalculatorAPIView.as_view(), name='calculations_detail'),
]