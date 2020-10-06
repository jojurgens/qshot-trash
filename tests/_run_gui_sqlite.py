import _init_qt
import _qshot_bootstrap as bootstrap

bootstrap.ERRORLOGGER = ''
default_user = bootstrap.setup_test_environment()
default_user.commit()

import _setup_testdata
data = _setup_testdata.project_seq_shots(commit=False,
										 project_args={'technique': 'Stop Motion',
													   'code': 'demo_project'})
_setup_testdata.shots_with_tasks(data, commit=False)
_setup_testdata.assets_with_tasks(data, commit=False)
_setup_testdata.takes_with_versions(data, commit=True)
_setup_testdata.assign_assets_to_shots(data)
_setup_testdata.assign_assets_to_shots(data)

##import qshot.api.project
##project = qshot.api.project.create_default_project()

qapp, splashscreen = _init_qt.show_qshot_splashscreen(qshot_version=bootstrap.__version__)


import qshot
import qshot.sql.model_sqlite as m

app, gui = qshot.qshot()
from qshot.qt.QtGui import QApplication
QApplication.instance().exec_()