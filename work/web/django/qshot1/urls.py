from django.conf.urls import url

from . import views
REG = '[a-zA-Z0-9_.-]+'

urlpatterns = [
    url(r'^$', views.index, name='index'),
    url(r'^projects', views.projectlist, name='projects'),
    url(r'^people', views.userlist, name='people'),
    url(r'^fetchprojects', views.fetch_projects, name='projects'),

    # project/bunny
    url(r'^project/(?P<code>%s)/$'%REG, views.project, name='project'),

    # project/bunny/assets
    url(r'^project/(?P<projectname>%s)/assets'%(REG), views.assets, name='assets'),

    # project/bunny/seqs
	url(r'^project/(?P<projectname>%s)/seqs/$'%REG, views.seqs, name='seqs'),
	url(r'^project/(?P<projectname>%s)/shots/$'%REG, views.shots, name='shots'),

    # project/bunny/seq/q001.0
    url(r'^project/(?P<projectname>%s)/seq/(?P<code>%s)'%(REG,REG), views.seq, name='seq'),

    # project/bunny/seq/q001.0/shots
    url(r'^project/(?P<projectname>%s)/seq/(?P<seqname>%s)/shots'%(REG,REG), views.shots, name='shots'),

    # project/bunny/shot/q001.0_s001.0
    url(r'^project/(?P<projectname>%s)/shot/(?P<seqname>%s)'%(REG,REG), views.shots, name='shots'),
]
# http://127.0.0.1:8000/qshot/project/big_buck_bunny/

# http://127.0.0.1:8000/qshot/project/big_buck_bunny
# http://127.0.0.1:8000/qshot/project/big_buck_bunny/seqs/
# http://127.0.0.1:8000/qshot/project/big_buck_bunny/shots/
# http://127.0.0.1:8000/qshot/project/big_buck_bunny/seq/q001
# http://127.0.0.1:8000/qshot/project/big_buck_bunny/seq/q001/shots
# http://127.0.0.1:8000/qshot/project/big_buck_bunny/seq/q001/shot/q001_s001