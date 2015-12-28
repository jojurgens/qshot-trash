from django.conf.urls import include, url
from django.contrib import admin

import sys
sys.path.append(r'C:\qvisten_pipeline\qshot-dev\web\django\templates')
import xadmin
xadmin.autodiscover()

urlpatterns = [
    url(r'^admin/', include(admin.site.urls)),
    url(r'^xadmin/', include(xadmin.site.urls)),
    url(r'^qshot/', include('qshot1.urls')),
]