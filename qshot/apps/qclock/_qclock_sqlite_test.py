import os, os.path as op
import datetime as dt
os.environ['RUNNING_UNITTEST'] = 'True'
os.environ['QSHOT_SQLITE'] = '1'
os.environ['QSHOT_SQLITE_FILE'] = sqlitefile = op.join(op.dirname(__file__), '_qclock_sqlite_test.db')

if os.path.exists(sqlitefile):
	os.remove(sqlitefile)

def _showSplashScreen():
	import _qshot_bootstrap
	from _init_qt import show_qshot_splashscreen
	_qapp, _SPLASHSCREEN = show_qshot_splashscreen('qclock_beta',
												   applyStyle=_qshot_bootstrap.GUI_STYLE,
												   max_dimensions = [500, 600])
	return _qapp, _SPLASHSCREEN

if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup',
					*imp.find_module('startup', [x])).startup()


	from qshot.apps.qclock.api import _sqlite_check
	_sqlite_check()

	_QAPP, _SPLASHSCREEN = _showSplashScreen()

import _qshot_bootstrap
user = _qshot_bootstrap.setup_test_environment()

from qshot.sql.model import (Project, Asset, Sequence,
							 TaskGroupDefault, TaskGroup, TaskWork, Task)

project = Project.find(Project.code=='pr1')
if not project:
	project_pr1 = Project('pr1', status='Active', project_type='Feature', add_to_session=True)
	project_pr2 = Project('pr2', status='Active', project_type='Feature', add_to_session=True)

	tg_defaults = {
		'char_model': TaskGroupDefault(category='43 ANIMASJON', code='CHAR MODEL', qshot_type='Asset',   asset_type='Char', step='model'),
		'char_rig':   TaskGroupDefault(category='43 ANIMASJON', code='CHAR RIG',   qshot_type='Asset',   asset_type='Char', step='rig'),
		'seq_anim':   TaskGroupDefault(category='43 ANIMASJON', code='SEQ ANIM',   qshot_type='Sequence', asset_type='',    step='anim'),
		'admin':      TaskGroupDefault(category='66 ADMIN',     code='ADMIN'),
	}
	taskgroups = {
		'pr1_char_model': TaskGroup(code='CHAR MODEL', project=project_pr1, taskgroupdefault=tg_defaults['char_model'], qshot_type='Asset',    asset_type='Char', step='model'),
		'pr1_char_rig':   TaskGroup(code='CHAR RIG',   project=project_pr1, taskgroupdefault=tg_defaults['char_rig'],   qshot_type='Asset',    asset_type='Char', step='rig'),
		'pr1_seq_anim':   TaskGroup(code='SEQ ANIM',   project=project_pr1, taskgroupdefault=tg_defaults['seq_anim'],   qshot_type='Sequence', asset_type='',     step='anim'),
		'pr1_carpentry':  TaskGroup(code='Carpentry',  project=project_pr1, taskgroupdefault=tg_defaults['admin']),
		'pr1_ended':      TaskGroup(code='Ended Activity',  project=project_pr1, taskgroupdefault=tg_defaults['admin'], ended=True)
	}

	assets = {
		'pr1_bobby': Asset('bobby', type='Char', project=project_pr1),
		'pr1_billy': Asset('billy', type='Char', project=project_pr1),
		'pr2_larry': Asset('larry', type='Char', project=project_pr2),
		'pr2_larry': Asset('larry', type='Char', project=project_pr2),
	}
	seqs   = {
		'pr1_seq1':   Sequence('seq1', project=project_pr1),
		'pr1_seq2':   Sequence('seq1', project=project_pr1),
		'pr2_seq101': Sequence('seq1', project=project_pr1),
		'pr2_seq102': Sequence('seq1', project=project_pr1),
	}

	tasks = {
		'pr1_bobby_char_model': Task('bobby_model', step='model', status='fin', asset=assets['pr1_bobby'],  taskgroup=taskgroups['pr1_char_model'], project=project_pr1),
		'pr1_bobby_char_rig':   Task('bobby_rig',   step='model', status='ip',  asset=assets['pr1_billy'],  taskgroup=taskgroups['pr1_char_model'], project=project_pr1),
		'pr1_seq_anim':         Task('seq1_anim',   step='anim',  status='wtg', sequence=seqs['pr1_seq1'],  taskgroup=taskgroups['pr1_seq_anim']  , project=project_pr1),
		'pr1_ended_activity':   Task('ended_activity', taskgroup=taskgroups['pr1_ended'], project=project_pr1),
	}

	today = dt.date.today()
	yday = today - dt.timedelta(days=1)
	_taskwork_args = {'user': user, 'hours': 1, 'project': project}
	taskworks = [
		TaskWork('pr1x',  task=tasks['pr1_bobby_char_rig'],   taskgroup=taskgroups['pr1_char_rig'],   date=yday,  user=user, hours=1, project=project_pr1),
		TaskWork('pr11',  task=tasks['pr1_bobby_char_model'], taskgroup=taskgroups['pr1_char_model'], date=yday,  user=user, hours=1, project=project_pr1),
		TaskWork('pr12',  task=tasks['pr1_bobby_char_model'], taskgroup=taskgroups['pr1_char_model'], date=today, user=user, hours=2, project=project_pr1),
		TaskWork('anim1', task=tasks['pr1_seq_anim'],         taskgroup=taskgroups['pr1_seq_anim'],   date=yday,  user=user, hours=3, project=project_pr1),
		TaskWork('anim2', task=tasks['pr1_seq_anim'],         taskgroup=taskgroups['pr1_seq_anim'],   date=today, user=user, hours=4, project=project_pr1),
		TaskWork('anim2', task=tasks['pr1_seq_anim'],         taskgroup=taskgroups['pr1_seq_anim'],   date=today, user=user, hours=4, project=project_pr1),

		TaskWork('ended', task=tasks['pr1_ended_activity'],   taskgroup=taskgroups['pr1_ended'],      date=yday,  user=user, hours=3, project=project_pr1),
		TaskWork('ended', task=tasks['pr1_ended_activity'],   taskgroup=taskgroups['pr1_ended'],      date=today, user=user, hours=4, project=project_pr1),
	]
	Project.commit()

	##project.submenu = '' # custom column hack
	assert project_pr1.assets[0].tasks[0].taskwork[0].project == project_pr1
	print(project)
	print(list(tg_defaults.values()))
	print(list(taskgroups.values()))
	print(assets)
	print(seqs)
	print(taskworks)

from qshot.apps.qclock.app import window_factory
kuk = window_factory(user=user, report_exceptions=False)
##from  qshot.qt.QtGui import QApplication
#QApplication.installEventFilter