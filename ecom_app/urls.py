"""
URL configuration for ecom_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from . import views as v
from django.contrib.auth import views as auth_views

app_name = 'ecom_app'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', v.home, name='home'),
    path('about', v.about, name='about'),
    path('contact', v.contact, name='contact'),
    path('reg', v.register_view, name='register'),
    path('login/', v.login_view, name='login'),
    path('logout/', v.logout_view, name='logout'),
    path("password_reset/", auth_views.PasswordResetView.as_view(), name="password_reset"),
    path("password_reset/done/", auth_views.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(), name="password_reset_complete"),
    path('plist', v.product_list, name='plist'),
    path('<int:id>', v.cato_wise_pro, name='cato'),
    path('product/<int:product_id>/', v.view_product, name='view_product'),
    # path('add-to-cart/<int:id>/', v.add_to_cart, name='add_to_cart'),
    # path('cart/', v.view_cart, name='view_cart'),
    path('addtocart/<int:pid>/', v.add_to_cart, name='add'),
    path('clist', v.cart_list, name='clist'),
    # path('view_product/<int:id>/', v.view_product, name='view_product'),
    path('p_search', v.product_search, name='p_search'),
    path('delete1/<int:cart_id>',v.delete_cart_item, name='delete1'),
    path('create_order/',v.create_order,name='create_order'),
    # path('checkout',v.checkout, name='checkout'),
    path('place',v.place_data),
    path('payment_success',v.payment_success, name='payment_success'),
    path('product/<int:id>/', v.product_detail, name='product_detail'),
    path('order_history/', v.order_history, name='order_history'), 
    path('order/<int:order_id>/', v.order_detail, name='order_detail'),
]