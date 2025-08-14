from django.urls import path
from . import views
app_name = 'exam'
urlpatterns = [
    path('', views.start_view, name='start'),
    path('test/', views.test_view, name='test'),
    path('test/start/', views.start_test, name='start_test'),
    path('test/submit/', views.submit_test, name='submit_test'),
    path('result/<uuid:attempt_id>/', views.result_view, name='result'),
]
