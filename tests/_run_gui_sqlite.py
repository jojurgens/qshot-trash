# /home/jo/djangostack-2.1.7-0
# 127.0.1.1

import _init_qt
import _qshot_bootstrap as bootstrap
bootstrap.ERRORLOGGER = ''
default_user = bootstrap.setup_test_environment()
default_user.commit()

import qshot.api.project 
project = qshot.api.project.create_default_project()

qapp, splashscreen = _init_qt.show_qshot_splashscreen(qshot_version=bootstrap.__version__)


import qshot
import qshot.sql.model_sqlite as m

app, gui = qshot.qshot()
from qshot.qt.QtGui import QApplication
QApplication.instance().exec_()