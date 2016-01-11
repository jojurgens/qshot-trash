from django.conf.urls import include, url
from django.contrib import admin


urlpatterns = [
    url(r'^admin/', include(admin.site.urls)),
    url(r'^qshot/', include('qshot1.urls')),
]
try:
	import xadmin
	xadmin.autodiscover()

	from xadmin.plugins import xversion
	xversion.register_models()

	urlpatterns.append(url(r'^xadmin/', include(xadmin.site.urls)))

	from xadmin.plugins import xversion
	xversion.register_models()
except:
	print 'xadmin not loaded'