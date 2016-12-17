import os, sys, imp; x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
del(x,imp)

import _qshot_core
import qshot
qshot.NO_SPLASHSCREEN = True
import config as appconfig

x,y,z, qapp = _qshot_core._init_qt()

_splashscreen  = _qshot_core._show_splashscreen(appconfig._splashscreen)

import app
gui = app.show_gui(_splashscreen)