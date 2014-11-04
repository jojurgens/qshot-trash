import sys, random
# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot.qt import QtGui, QtCore, Qt, PYSIDE
if PYSIDE:
	from PySide.QtTest import QTest
else:
	from PyQt4.QtTest import QTest

import qshot.qt.qthelpers as qth
from qshot.qt.darkscheme import applyScheme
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


def setup_project():
	m.set_sqlite_session()
	_PROJECTNAME = 'sm_%i' % random.randint(1,999)
	_SEQNAME     = 'q%03d.0' % random.randint(1,999)
	_SHOTNAME    = '%s_s%03d.0' % (_SEQNAME, random.randint(1,999))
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

	#return PRJ, SEQ, SHOT, BOBBY, BILLY, TASK_anim, TASK_light
	return {
		'drive': take_paths.DRIVE,
		'project': PRJ,
		'projectname': PRJ.code,
		'sequence': SEQ,
		'seqname': SEQ.code,
		'shot':SHOT,
		'shotname':SHOT.code,
		'scenename': SHOT.code.replace('.','-'),
		'bobby': BOBBY,
		'billy': BILLY,
		'task_anim': TASK_anim,
		'task_light': TASK_light
	}


def show_gui(layer='anim2', takenum=2):
	print '    Setup project'
	values = setup_project()
	ARGS = take_commands.extract_args_from_shot(values['shot'].id)
	print '    ', ARGS
	#assert_dicts_equal(expect, ARGS)

	print '    Starting window'
	app = QtGui.QApplication([])
	window = crui.CreateTakeGui(_show_messageboxes=False, **ARGS)
	applyScheme(window)
	window.show()
	print '    Showed window'
	form = window.form.gui

	if layer:
		qth.setValue(form.f_layer, layer, True)
		values['layer'] = qth.getValue(form.f_layer)
		print '    Set layer'
	if takenum:
		qth.setValue(form.f_takenum, takenum, False)
		values['takenum'] = qth.getValue(form.f_takenum)
		print '    Set takenum'

	if layer and takenum:
		path = qth.getValue(form.f_path)

		scenename = values['shot'].code.replace('.','-')
		path_tpl = ('{drive}{projectname}/footage/{seqname}/shots/{shotname}/'
		             'take/{scenename}.dgn/'
		             '{scenename}_Take_{layer}-t{takenum}')
		if path != path_tpl.format(**values):
			print 'LOCAL SHOOT?'
		#print path,'\n', path_tpl.format(**values)

		expect = {'animator': u'Bobby',
				  'lighting_camera': u'Billy',
				  'projectname': values['projectname'],
				  'seqname': values['projectname'],
				  'shot_id': values['shot'].id,
				  'shotname': values['shotname'],
				  'shot_length': 100,
				  'shot_seconds': '4.1 sec'}
# deprecated
##		assertions = [('f_animator', 'Bobby'),
##				      ('f_lighting_camera', 'Billy'),
##				      ('f_camera_assistant', '')]
##		for ass in assertions:
##			assert_gui_value(form, *ass)
	values['window'] = window
	values['app'] = app
	return values


def create_take(values=None, shoot_frames=3):
	values = values or show_gui()
	gui = values['window'].form.gui
	print '    Click b_create'
	assert gui.mode_create.isChecked()

	QTest.mouseClick(gui.b_create, Qt.LeftButton)
	print '    Clicked b_create'
	assert gui.mode_edit.isChecked()
	#for i in range(shoot_frames):
	#	QTest.mouseClick(form.button_shoot, Qt.LeftButton)
	return values


def edit_take(values=None):
	values = values or create_take()
	gui = values['window'].form.gui

	for k in ('animator', 'lighting_camera', 'camera_assistant',
		      'lens', 'camera', 'aperture'):#, 'shutter', 'iso'):
		qth.setValue(getattr(gui, 'f_'+k), '-1', blockSignals=False)
	QTest.keyClicks(gui.f_comment, 'hello world')

# cant get signals to fire correctly
##	gui.f_comment.setValue('happy monkey')
##	gui.f_comment.looseFocus.emit(gui.f_comment, gui.f_comment.toPlainText())

	gui.f_status.setValue('rev')

	take = values['shot'].takes[0]
	for k in ('animator', 'lighting_camera', 'camera_assistant',
		      'lens', 'camera', 'aperture'):#, 'shutter', 'iso'):
		assert take.DATA[k] == '-1', (k, take.DATA[k])
	assert take.iso == '100' # iso not set
	assert take.shutter == '1/125' # iso not set
##	assert take.comment == 'hello world'


def scan_take(values=None, expect_take_values=None):
	values = values or create_take()
	form = values['window'].form.gui
	QTest.mouseClick(form.b_refresh_qshot, Qt.LeftButton)

	TAKE = values['shot'].takes[-1].DATA
	for k in ['comment', 'description', 'camera_assistant', 'finished', 'aspect', 'lens',
		      'length_full', 'camera', 'path_base', 'aperture', u'created_by_id', 'camera_motion']:
		assert TAKE[k] is None, k

	expect = {'animator': u'Bobby',
		      #'audio': u'c:/qshot_unittests/sm_979/editorial/sequences/q255.0/audio/shots/q255.0_s915.0_v001.wav',
		      'audio_offset': 0,
		      'code': values['shot'].code + '_anim2_t2',
		      'cut_in': 10,
		      'cut_out': -1,
		      'head': 1,
		      'id': 1,
		      'image_quality': u'Med Normal JPG',
		      'iso': u'100',
		      'layer': u'anim2',
		      'length_real': 3,
		      'length_xsheet': 3,
		      'lighting_camera': u'Billy',
		      'name': values['shot'].code + '_anim2_t2',
		      'project_id': 1,
		      'projectname': values['projectname'],
		      'seqname': values['seqname'],
		      'sequence_id': 1,
		      'shotname': values['shotname'],
		      'shutter': u'1/125',
		      'status': u'rdy',
		      'tail': 3,
		      'takenum': 2
		      }
	if expect_take_values:
		expect.update(expect_take_values)
	for k,v in expect.items():
		if  TAKE[k] != v:
			print '\n',k,'\n',TAKE[k],'\n', v

	return values



def assert_gui_value(gui, code, value):
	widget = getattr(gui, code)
	assert qth.getValue(widget) == value, code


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
	# run chained tests (faster)
	values = show_gui()
	ui = values['window'].form.gui

	values = create_take(values)
##	QTest.mouseClick(ui.mode_create, Qt.LeftButton)
##	values = create_take(values)
##	QTest.mouseClick(ui.mode_create, Qt.LeftButton)
##	values = create_take(values)
##	QTest.mouseClick(ui.mode_create, Qt.LeftButton)
##	values['app'].exec_()
	values = scan_take(values)
	edit_take(values)

	# create new take
##	ui = values['window'].form.gui
##	QTest.mouseClick(ui.mode_create, Qt.LeftButton)
	#values['app'].exec_()

	# just make sure these dont rais
	ui = values['window'].form.gui
	QTest.mouseClick(ui.b_copy_path, Qt.LeftButton)
	#values['app'].exec_()

	# create new take
##	a
##	# tests independent of each other
##	edit_take()
##	values = scan_take()
##	values = create_take()
##	values = show_gui()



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