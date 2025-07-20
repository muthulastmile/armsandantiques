from django.urls import path, include
from django.contrib import admin
from django.conf import settings

from appconfig import views as appconfig
from catalog import views as catalog
from orders import views as orders
from orders.paypal import views as paypal
from feedback import views as feedback
from staticpages import views as pages
from gallery import views as gallery
from subscription import views as subscription
from apidocs.views import render_docs
from arms.views import health_check, trigger_error, visitors_counter

api_urlpatterns = [
    path('health-check/', health_check),
    path('trigger-error/', trigger_error),
    path('visitors-counter/', visitors_counter),

    path('app-config/', appconfig.AppConfigView.as_view()),
    path('orders/', orders.OrderCreateView.as_view()),

    path('paypal/test/', paypal.test_payment),
    path('paypal/webhook/', paypal.WebhookView.as_view()),
    path('paypal/create-payment/', paypal.CreatePaymentView.as_view()),
    path('paypal/execute-payment/', paypal.ExecutePaymentView.as_view()),

    path('countries/', orders.CountryListView.as_view()),
    path('countries/<int:country_id>/states/', orders.StateListView.as_view()),

    path('regions/', catalog.RegionListView.as_view()),
    path('regions/with-products/', catalog.RegionWithProductList.as_view()),

    path('product-types/', catalog.ProductTypeListView.as_view()),
    path('product-types/with-products/', catalog.ProductTypeWithProductsListView.as_view()),

    path('products/', catalog.ProductListView.as_view()),
    path('products/sold/', catalog.ProductSoldListView.as_view()),
    path('products/for-sale/', catalog.ProductForSaleListView.as_view()),
    path('products/<slug:slug>/', catalog.ProductDetailView.as_view()),

    path('feedback/upload-file/', feedback.FileUploadView.as_view()),
    path('feedback/new-message/', feedback.CreateMessageView.as_view()),

    path('albums/', gallery.AlbumListView.as_view()),
    path('albums/<slug:slug>/', gallery.AlbumDetailView.as_view()),

    path('pages/<slug:slug>/', pages.PageView.as_view()),

    path('subscribe/', subscription.SubscribeView.as_view()),
    path('summernote/', include('django_summernote.urls')),
]

urlpatterns = [
    path('django/', admin.site.urls),
    path('apidocs/', render_docs),
] + api_urlpatterns

if settings.DEBUG:
    from django.conf.urls.static import static
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

    import debug_toolbar
    urlpatterns += [path('__debug__/', include(debug_toolbar.urls))]
