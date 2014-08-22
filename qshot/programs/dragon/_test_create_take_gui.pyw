import sys, random
import qshot
from qshot.qt import QtGui, QtCore, Qt, PYSIDE
if PYSIDE:
	from PySide.QtTest import QTest
else:
	from PyQt4.QtTest import QTest

import qshot.qt.qthelpers as qth
import qshot.sql.model_sqlite as m
import qshot.api.project as api_project
import qshot.api.user as api_user
import qshot.api.sequence as api_sequence
import qshot.api.shot as api_shot
import qshot.api.task as api_task

import qshot.programs.dragon.commands as take_commands
import qshot.programs.dragon.create_take_gui as crui

import qshot.programs.dragon.paths as take_paths
take_paths.DRIVE = 'c:/qshot_unittests/'


_PROJECTNAME = 'sm_%i' % random.randint(1,999)

_SEQNAME     = 'q%03d.0' % random.randint(1,999)
_SHOTNAME    = '%s_s%03d.0' % (_SEQNAME, random.randint(1,999))

##PRJ = m.Project('p')
##SEQ     = m.Sequence('q1', project=PRJ, rootdir='c:/qvisten_pipeline/sm')
##SHOT    = m.Shot('q1_s1', sequence=SEQ, project=PRJ)
##SHOT.add_to_session()
##TASKS = [m.Task('task_anim', shot=SHOT, )
##SHOT.commit()

PRJ   = api_project.create(code=_PROJECTNAME,
                           rootdir=take_paths.DRIVE+_PROJECTNAME, commit=False)

SEQ   = api_sequence.create(code=_SEQNAME, project=PRJ, commit=False)

SHOT  = api_shot.create(code=_SHOTNAME, project=PRJ, sequence=SEQ,
                        cut_in=1, cut_out=100, edit_in=1, edit_out=100,
                        audio_shot = take_paths.DRIVE + 'beep.wav',
                        assert_unique=False, commit=False)

BOBBY = api_user.create('Bobby', 'Bang', commit=False)
BILLY = api_user.create('Billy', 'Boing', commit=False)

TASK_anim  = api_task.create(SHOT, step='anim',  status='wtg', artist=BOBBY,  commit=False)
TASK_light = api_task.create(SHOT, step='light', status='wtg', artist=BILLY,  commit=False)

PRJ.commit()

for record in (PRJ, SEQ, SHOT, BOBBY, TASK_anim):
	assert record.id == 1

##assert SHOT.cut_duration == 100
##assert SHOT.seconds == '4.1 sec'


# ------------------------------------------------------------------------------

def assert_dicts_equal(first, second):
	for k in first.keys():
		if k not in second:
			raise AssertionError("Key '%s' missing in second dict")
	for k in second.keys():
		if k not in second:
			raise AssertionError("Key '%s' missing in second dict" % k)
	for k, v in first.items():
		if second[k] != v:
			raise AssertionError("Different values for key '%s" % k)

if __name__=='__main__':
	expect = {'animator': u'Bobby', 'lighting_camera': u'Billy',
	          'projectname': _PROJECTNAME, 'seqname': _SEQNAME,
	          'shot_id': 1, 'shotname': _SHOTNAME,
	          'shot_length': 100, 'shot_seconds': '4.1 sec'}
	ARGS = take_commands.extract_args_from_shot(SHOT.id)
	assert_dicts_equal(expect, ARGS)

	# LAUNCH GUI
	from qshot.qt.darkscheme import applyScheme
	app = QtGui.QApplication([])
	window = crui.CreateTakeGui(_show_messageboxes=False,
	                            **ARGS)
	#applyScheme(window)
	window.show()

	ui = window.form.gui

	def assert_gui_value(code, value):
		widget = getattr(ui, code)
		assert qth.getValue(widget) == value

	assertions = [('f_animator', 'Bobby'),
	              ('f_lighting_camera', 'Billy'),
	              ('f_camera_assistant', '')]
	for ass in assertions:
		assert_gui_value(*ass)

	# set values before creating take
	qth.setValue(ui.f_layer, 'anim2', True)
	qth.setValue(ui.f_takenum, 2, False)
	path = qth.getValue(ui.f_path)


	assert path == ('{drive}{projectname}/footage/{seqname}/takes/{scenename}.dgn/'
	                '{scenename}_Take_anim2-t2').format(drive=take_paths.DRIVE,
	                                                   projectname=_PROJECTNAME,
		                                               seqname=_SEQNAME,
		                                               scenename=_SHOTNAME.replace('.','-'))

	QTest.mouseClick(ui.button_create_take, Qt.LeftButton)

	import sys
	sys.exit(app.exec_())



"""
	SHOT = {'code': u'q349.9_s001.0',
	        'entity_type': 'Shot',
	        'cut_duration': 24,
	        'cut_in': 0,
	        'cut_order': None,
	        'cut_out': 23,
	        'edit_in': 0,
	        'edit_out': 23,
	        'has_dialogue': True,
	        'id': 20145,
	        'project': {'code': u'solan2',
	                    'id': 409,
	                    'name': u'Solan og Ludvig 2',
	                    },
	        'project_id': 409,
	        'projectname': u'solan2',
	        'seconds': '1.0 sec',
	        'tasks': [{'step': u'anim',
	                   'usernames': u'Bobby Bang'},
	                  {'step': u'light',
	                   'usernames': u'Morten.s'},
	                  {'step': u'xsheet',
	                   'usernames': u'Carl'}],
	        'thumbnail': {'filmstrip': {'frames': 12,
	                                    'gapsize': 2,
	                                    'imageHeight': 180,
	                                    'imageWidth': 3840,
	                                    'path': u'S:/pipeline/qshot_storage/thumbnails/Version/13371//q349.9_s001.0_filmstrip_%i.jpg',
	                                    'sizes': '320'},
	                      'thumbnail': {'imageHeight': 288,
	                                    'path': u'S:/pipeline/qshot_storage/thumbnails/Version/13371//q349.9_s001.0_thumbnail_%i.jpg',
	                                    'sizes': [64, 128, 240, 320, 512, 720]}}}
"""