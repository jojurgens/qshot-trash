"""
Attempt to keep track of what differ5ent apps we currently have. This
doesn't serve much purpose at the moment - and the list is far from complete -
but anyway...
"""

import time
tm = time.time()
import qshot
import qshot.api
print 'import qshot.api: {:2f}'.format(time.time()-tm)

##tm = time.time()
##qshot.api.execute('SELECT id from Shot LIMIT 1')
##print 'Connect to db: {:2f}'.format(time.time()-tm)

tm = time.time()
import qshot.application
import qshot.gui.manage
print 'Import qshot: {:2f}'.format(time.time()-tm)
##tm = time.time()
##import qshot.gui.pages.entity_page
##print 'Import qshot stuff: {:2f}'.format(time.time()-tm)


tm = time.time()
import qshot.apps.published
import qshot.apps.published.application
print 'Import QLoad: {:2f}'.format(time.time()-tm)

import qshot.apps.ms_project_sync
import qshot.apps.ms_project_sync.app

import qshot.sql._maintenance.maintenance


APPS = {
    'qshot': {
        'path': r'C:\qvisten_pipeline\qshot-dev\qshot\application.py',
        'id': ['Qshot', qshot.__id2__],
        'func': qshot
    },
    'qload': {
        'path': r'C:\qvisten_pipeline\qshot-dev\qshot\apps\published\application.py',
        'id': ['QLoad', qshot.apps.published.__version__],
        'module': qshot.apps.published.application,
        'class': qshot.apps.published.application.PublishApp
    },
    'maintenance': {
        'path': r'c:\qvisten_pipeline\qshot-dev\qshot\sql\_maintenance\maintenance.py',
        'id': ['QLoad', qshot.apps.published.__version__],
        'module': qshot.apps.published.application,
        'class': qshot.apps.published.application.PublishApp
    },
    'mssync': {
        'path': r'C:\qvisten_pipeline\qshot-dev\qshot\apps\published\application.py',
        'id': ['MsSync', qshot.apps.ms_project_sync.__version__],
        'module': qshot.apps.ms_project_sync.app,
        'class': qshot.apps.ms_project_sync.app.MsSyncApp,
        'launch': qshot.apps.ms_project_sync.app,
        'main': r'C:\qvisten_pipeline\qshot-dev\qshot\apps\ms_project_sync\MAIN.pyw'
    },
    'mssync_gui': {
        'path': r'C:\qvisten_pipeline\qshot-dev\qshot\apps\published\application.py',
        'id': ['MsSync', qshot.apps.ms_project_sync.__version__],
        'module': qshot.apps.ms_project_sync.app,
        'class': qshot.apps.ms_project_sync.app.MsGuiApp
    },
}