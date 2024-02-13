from __future__ import print_function
import os, time
os.environ['PRINT_IMPORT_API_TIMING'] = '1'
os.environ['QSHOT_SQLITE'] = '1'
os.environ['QSHOT_SQLITE_FILE'] = '.'

#os.environ['QAPI_URL'] = 'https://api.qvisten.no/qapi-livedev/v1'
#os.environ['QAPI_API_NAME'] = 'qclock'
#os.environ['QAPI_API_KEY'] = 'q_eAfBW1uWkFWMPKZG4kmcYZDAKjAIO0AllCJ1-gha'

os.environ['QSHOT_CREDENTIALS_FILE'] = r'C:\qvisten_pipeline\mega_secret_password_hide_in_a_safe_place.py'

tm = time.time()
import _init_qt
print('IMPORT INIT_QT:', time.time()-tm)

import time
tm = time.time()
import qshot
print('IMPORT QSHOT:', time.time()-tm)

import time
tm = time.time()
import qshot.qt
print('IMPORT QSHOT QT:', time.time()-tm)

tm = time.time()
import qshot.api
print('IMPORTT QSHOT API:', time.time()-tm)
