from django.urls import path
from . import views, shipping_views, admin_views

urlpatterns = [
    path('', views.home, name='home'),
    path('catalog/', views.product_list, name='product_list'),
    path('catalog/category/<slug:category_slug>/', views.product_list, name='product_list_by_category'),
    path('product/<int:id>/<slug:slug>/', views.product_detail, name='product_detail'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/update/<int:product_id>/', views.cart_update, name='cart_update'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('checkout/', views.checkout, name='checkout'),
    
    path('login/', views.login_request_otp, name='login_request_otp'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('logout/', views.logout_view, name='logout'),
    path('history/', views.purchase_history, name='purchase_history'),

    path("create_shipping_order",shipping_views.create_shipping_order,name="create_shipping_order"),
    
    # Admin Panel routes
    path('admin-login/', views.admin_login_view, name='admin_login'),
    path('dashboard/', admin_views.admin_dashboard_view, name='admin_dashboard'),
    path('dashboard/add/', admin_views.add_product_view, name='add_product'),
    path('dashboard/edit/<int:pk>/', admin_views.edit_product_view, name='edit_product'),
    path('dashboard/delete/<int:pk>/', admin_views.delete_product_view, name='delete_product'),

#     order history
    path('admin_purchase_history', admin_views.purchase_history, name='admin_purchase_history'),

    # payment callback
    path('payment-callback', views.payment_callback, name='payment-callback'),
]
