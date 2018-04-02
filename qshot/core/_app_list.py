# More trash code...

import qshot

import qshot.apps.published
import qshot.apps.published.application

import qshot.apps.ms_project_sync
import qshot.apps.ms_project_sync.app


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