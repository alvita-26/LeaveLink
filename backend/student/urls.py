from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RegisterViewSet,
    LoginViewSet,
    StudentViewSet,
    LeaveRequestViewSet,
)

router = DefaultRouter()
router.register(r'register', RegisterViewSet, basename='register')
router.register(r'students', StudentViewSet, basename='student_profile')
router.register(r'leaves', LeaveRequestViewSet, basename='leave')

urlpatterns = [
    path('', include(router.urls)),
    path('login/', LoginViewSet.as_view({'post': 'login'}), name='login'),
    path('attendance-summary/', LeaveRequestViewSet.as_view({'get': 'attendance_summary'}), name='attendance-summary'),
    path('leave-calendar/', LeaveRequestViewSet.as_view({'get': 'leave_calendar'}), name='leave-calendar'),
    path('admin/dashboard-stats/', LeaveRequestViewSet.as_view({'get': 'dashboard_stats'}), name='admin-dashboard-stats'),
]
