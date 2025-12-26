from django.urls import path
from . import views

app_name = 'management'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),      # ルート＝管制塔
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('unit/<int:unit_id>/mark-vacant/', views.mark_unit_vacant, name='mark_unit_vacant'),
]

