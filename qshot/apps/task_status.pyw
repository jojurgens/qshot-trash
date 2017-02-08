# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp,time
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot import Path

_splashscreen = None
if __name__=='__main__':
	qapp = QtGui.QApplication([])
	try:
		_splash_pix = QtGui.QPixmap(Path(__file__).parent / 'task_status.png')
		_splashscreen = QtGui.QSplashScreen(_splash_pix)
		_splashscreen.showMessage('Task Status', QtCore.Qt.AlignTop|QtCore.Qt.AlignRight,
		                          QtCore.Qt.black)
		_splashscreen.show()
	except:
		pass

GROUPING = True
SHOW_TEXT = False

import MySQLdb
import MySQLdb.cursors

import qshot
BETA_3 = qshot.__version__.startswith('3')

import qshot
if BETA_3:
	from qshot.qgrid2.controller import Controller
else:
	from qshot.qgrid2.controller import Controller

import database_config as qsconfig
import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.qt.qtwidgets as qwidgets
from qshot.lib.edl.timecode import time_pretty
import qshot.config as CONFIG
from qshot.qt.window import MainWindow
import qshot.entities.task.page.task_columns as task_columns

DEFAULT_IGNORE = {'elias': {'Shot': ['q501.0', 'q504.0', 'q505.0', 'q666.6', 'q701.0',
                                     'q901.0', 'q902.0', 'q903.0', 'xAnimatic 1']
                            }
                  }

def execute_query(querystring):
	db = MySQLdb.connect(host = qsconfig.mysql_hostname,
	                     port = qsconfig.mysql_port,
	                     user = qsconfig.mysql_user,
	                     passwd = qsconfig.mysql_password,
	                     db = 'qshot4', # GODDAMN IDIOT - was using qshot3 db for shot count in TaskWindow
	                     cursorclass=MySQLdb.cursors.DictCursor)
	cursor = db.cursor()
	cursor.execute(querystring)
	result = cursor.fetchall()
	cursor.close()
	return list(result)

def shotcount(entity_type, projectname, total_frames=None, ignore=None, ignore_types=None):
	# sqlalchemy fucks this up cause of SELECT... FROM Shot, Task
	tm = time.time()
	if entity_type=='Asset':
		query, result, all_records = _asset_query(ignore, ignore_types, projectname)
	else:
		query, result, all_records = _shot_query(ignore, projectname)
	print 'shotcount query', round(time.time()-tm, 3)

	shots_and_steps, all_known_steps, row = {}, [], None
	for row in result:
		shots_and_steps.setdefault(row['code'], {'shot': row, 'steps': []})
		#if row['step'] not in ('FIST','FUCK'):
		shots_and_steps[row['code']]['steps'].append(row['step'])
		all_known_steps.append(row['step'])
	del(row)
	all_known_steps = list(set(all_known_steps))


	fake_records = []
	shot, default_step, tiss = None, None, None
	for shot in sorted(shots_and_steps.keys()):
		shot_steps = shots_and_steps[shot]
		if len(shot_steps['steps']) != len(all_known_steps):
			for default_step in all_known_steps:
				if default_step not in shot_steps['steps']:
					tiss =  shot_steps['shot'].copy()
					tiss['step'] = default_step
					tiss['status'] = 'wtg'
					fake_records.append(tiss)
	del(shot, default_step)
	result.extend(fake_records)

	data = {}
	shots = {}
	found_tasks_on = []
	tmx = time.time()
	for row in result:
		row['id'] = int(row['id'])
		step, status = row['step'].lower(), row['status']
		if not status:
			status = 'wtg'
		data.setdefault(step, {})
		data[step].setdefault(status, {'entities':[], 'frames':0})
		data[step][status]['entities'].append(row)
		if entity_type=='Shot' and row['cut_duration']:
			row['cut_duration'] = int(row['cut_duration'])
			data[step][status]['frames'] += row['cut_duration']
		found_tasks_on.append((step, row['id']))
		shots[row['code']] = row
	print 'shotcount A', round(time.time()-tmx, 3)


##	tm_tits = time.time()
##
	total_shots = len(all_records)
##
##	tm_total = 0
##	time_A = 0
##	time_B = 0
##	loops_A = 0
##	loops_B = 0
##	DID_THE_DOODLE = {}
##	for step, stepdata in data.items():
##		DID_THE_DOODLE.setdefault(step, [])
##		loops_A += 1
##		if 'wtg' not in stepdata:
##			stepdata['wtg'] = {'entities':[], 'frames':0}
##		for s in all_records:
##			loops_B += 1
##			tm_B = time.time()
##			if (step, s['id']) not in found_tasks_on:
##				stepdata['wtg']['entities'].append(s)
##				DID_THE_DOODLE[step].append(s)
##				if entity_type == 'Shot':
##					if s['cut_duration']:
##						stepdata['wtg']['frames'] += s['cut_duration']
##			time_B += time.time()-tm_B
##	#print 'shotcount A', round(time.time()-tm_tits, 3), '- %i iterations'%loops_B
##	print 'shotcount B', round(time_B, 3), '- %i iterations'%loops_B
##	print 'len(found_tasks_on)', len(found_tasks_on)
####	print 'X:',Y
####	print 'Y:',Y
##	tmx = time.time()

	if entity_type=='Shot':
		if not total_frames:
			total_frames = sum([s['cut_duration']
			                    for s in all_records if s['cut_duration']])
		counts = {}
		for step, by_status in data.items():
			frames = sum([x['frames'] for x in by_status.values()])
			counts[step] = frames
			for status, entry in by_status.items():
				entry['percent'] =  round((100.0 * float(entry['frames'])/float(total_frames)), 2)
				seqs = [s['seqname'] for s in entry['entities']]
				entry['sequences'] = sorted(set(seqs))
				#seqs = map(seqnum, sorted(list(seqs)))
		print 'shotcount C', round(time.time()-tmx, 3)

	elif entity_type=='Asset':
		counts = {}
		for step, by_status in data.items():
			#frames = sum([x['frames'] for x in by_status.values()])
			#counts[step] = frames
			for status, entry in by_status.items():
				entry['percent'] =  round((100.0 * len(entry['entities'])/total_shots), 2)
				types = {}
				for e in entry['entities']:
					types.setdefault(e['type'], [])
					types[e['type']].append(e)
				entry['asset_types'] = types

	if entity_type=='Shot':
		result = {
		    'data': data,
		    'looks_correct': all([c==counts.values()[0] for c in counts.values()]),
		    #'text': text,
		    'total_shots': total_shots,
		    'total_frames': total_frames
		}
	elif entity_type=='Asset':
		result = {
		    'data': data,
		    'total_shots': total_shots,
		    'total_frames': 22
		}

	print 'shotcount total', round(time.time()-tm, 3)
	return result

def _shot_query(ignore, projectname):
	query = """SELECT Shot.id, Shot.code, Shot.seqname, Shot.cut_duration, Task.step, Task.status
	           FROM Shot
	           LEFT OUTER JOIN Task ON Shot.id = Task.shot_id
	           WHERE Shot.retired = 0
	               AND Shot.seqname NOT IN ('q666.0','q667.0','q668.0','q669.0','q670.0')
	               AND Task.retired = 0
	               AND Task.projectname = '%s'
	               AND Task.link_type = 'Shot'
	               AND Task.step NOT IN ('animatic','convert','editorial')
	               GROUP BY Shot.id, Task.step, Task.status
	               ORDER BY Shot.code, Task.step"""
	ignorestring = "AND Shot.seqname NOT IN ('q666.0','q667.0','q668.0')"
	if ignore:
		ignores =  "', '".join(ignore)
		ignorestring += " AND Shot.seqname NOT IN ('%s') " % ignores
		query = query.replace('retired = 0', 'retired = 0 '+ignorestring)
	all_records = execute_query(
	                 ("SELECT id, seqname, cut_duration from Shot where retired=0 " +\
	                  ignorestring +\
	                  "AND projectname='%s' ")% projectname)
	result = execute_query(query  % projectname)
	return query, result, all_records


def _asset_query(ignore, ignore_types, projectname):
	query = """SELECT Asset.id, Asset.type, Asset.code, Task.step, Task.status
	           FROM Asset
	           LEFT OUTER JOIN Task ON Asset.id = Task.Asset_id
	           WHERE Asset.retired = 0
	               AND Task.retired = 0
	               AND Task.projectname = '%s'
	               AND Task.link_type = 'Asset'
	               GROUP BY Asset.id, Task.step, Task.status
	               ORDER BY Asset.code, Task.step"""
	ignorestring = ''
	if ignore:
		ignores =  "', '".join(ignore)
		ignorestring += " AND Asset.code NOT IN ('%s') " % ignores
		query = query.replace('retired = 0', 'retired = 0 '+ignorestring)

	ignoretypesstring = ''
	if ignore_types:
		ignores =  "', '".join(ignore_types)
		ignoretypesstring += " AND Asset.type NOT IN ('%s') " % ignores
		query = query.replace('retired = 0', 'retired = 0 '+ignoretypesstring)

	all_records = execute_query(("SELECT id, type from Asset where retired=0 "+\
	                             ignorestring + ignoretypesstring+\
	                             "AND projectname='%s' ")% projectname)
	result = execute_query(query  % projectname)
	return query, result, all_records



class StatusGrid(Controller):

	def __init__(self, parent, data, entity_type, project_name, app_id):
		self._entity_type = entity_type
		self._projectname = project_name
		self._sourcedata = self.get_data(data)
		self._assume_length = None

		Controller.__init__(
		    self, parent,
		    name = 'Pelle Shots Status',
		    app_id = app_id,
		    data = self._sourcedata,
		    columnConfig = self.columns()
		)

	def refresh(self, data):
		#self._assume_length = assume_length
		self._sourcedata = self.get_data(data)
		self.updateView(self._sourcedata, True)

	def columns(self):
		if self._entity_type=='Shot':
			columns = [
			    #{'name':' ', 'datatype': 'str',   'width':20, 'groupHack': True},
			    {'name': 'code',                             'datatype': 'str', 'hidden': True},
			    task_columns.TaskStepColumn3(editable=False, width=70),
			    task_columns.TaskStatusColumn(editable=False, width=110),
			    #{'name': 'Step',   'datatype': 'str', 'width': 120},
			    {'name': 'Percent',                          'datatype': 'int', 'width': 100, 'delegate': 'ProgressBar'},
			    {'name': 'Shots',     'code': 'entities',    'datatype': 'int', 'width': 40},
			    {'name': 'Frames',                           'datatype': 'int', 'width': 46},
			    {'name': 'Duration',                         'datatype': 'str', 'width': 60, 'align': 'right'},
			    {'name': 'Shot Ids',  'code': 'entity_ids',  'datatype': 'str', 'hidden': True},
			    {'name': 'Sequences',                        'datatype': 'str', 'width': 80},
			    {'name': 'entity_type',                      'datatype': 'str', 'width': 80, 'private': True, 'hidden':True},
			    {'name': 'id',                               'datatype': 'str', 'hidden': True, 'priate': True},
			    #{'name': 'Sequences','datatype': 'str', 'width': 80}
			]
		else:
			columns = [
			    {'name':' ', 'datatype': 'str',   'width':20, 'groupHack': True},
			    task_columns.TaskStepColumn3(editable=False, width=70),
			    task_columns.TaskStatusColumn(editable=False, width=110),
			    {'name': 'Percent',                           'datatype': 'int', 'width': 100, 'delegate': 'ProgressBar'},
			    {'name': 'Assets',     'code': 'entities',    'datatype': 'int', 'width': 40},
			    {'name': 'Asset Ids',  'code': 'entity_ids',  'datatype': 'str', 'hidden': True},
			    {'name': 'Types',                             'datatype': 'str', 'width': 80},
			    {'name': 'entity_type',                       'datatype': 'str', 'width': 80, 'private': True, 'hidden':True},
			    {'name': 'id',                               'datatype': 'str', 'hidden': True, 'priate': True},
			    #{'name': 'Sequences','datatype': 'str', 'width': 80},
			]

		for c in columns:
			if 'code' not in c:
				c['code'] = c['name']
			if 'nicename' not in c:
				c['nicename'] = c['name']

		return columns

	def get_data(self, data):
		import qshot.config_tasks as config_tasks
		step_config = config_tasks.STEPS3[self._entity_type]
		status_config = dict((st.code, st) \
		                     for st in config_tasks.get_statuses('Task', '',  ''))
		#self._source_data = data

		import random
		grid_data = []

		#status_icons = qicons2.StatusIcons()
		def seqnum(seq):
			if not seq or 'kill' in seq.lower() or 'delete' in seq.lower():
				return ''
			if seq=='08_a-team':
				return '8'
			if seq=='09_tree_trunk':
				return '9'
			if not seq.endswith('.0'):
				try:
					seq = float(seq[1:])
				except:
					print 'FAIL', seq
			else:
				seq = int(seq[1:4])
			return str(seq)

		for step, statuses in data['data'].items():
			for status, entry in statuses.items():
				if self._entity_type == 'Shot':
					seqs = [s['seqname'] for s in entry['entities']]
					seqs = sorted(set(seqs))
					seqs = map(seqnum, sorted(list(seqs)))
				else:
					seqs = ['']

				code = ''
				if step in (None,'-1') and status in (None,'-1'):
					code = '00_00'
				elif step in (None,'-1', ''):
					code = '00_%02d' % status_config[status]['weight']
				elif status in (None,'-1', ''):
					code = '%02d_00' % step_config[step]['weight']
				else:
##					if 'qshot-dev' in __file__:
##						code = '%02d_%02d' % (step_config[step]['weight'],
##							                  status_config[status]['weight'])
##					else:
					try:
						code = '%02d_%02d' % (step_config[step]['weight'],
						                      status_config[status]['weight'])
					except KeyError:
						try:
							code = '%02d_666' % step_config[step]['weight']
						except:
							code = '666_666'

				row_data = {
				    'code': code,
				    'step': step,
				    'status': status,
				    'entities': len(entry['entities']),
				    'Percent': int(entry['percent']),
				    'Shot Ids': [e['id'] for e in entry['entities']],
				    'entity_type': self._entity_type,
				}
				if self._entity_type=='Shot':
					row_data.update({
					    'Frames': entry['frames'],
					    'Duration': time_pretty(entry['frames']),
					    'Sequences': ', '.join(map(str, seqs))})
				else:
					types = []
					for name, entities in entry['asset_types'].items():
						if not name:
							name = 'None'
						if 'SubAsset' in name or 'setdress' in name.lower():
							continue
						s = ['','s'][len(entities)>1]
						types.append('%i %s%s'%(len(entities), name.lower(), s))
					row_data['Types'] = '  '+', '.join(types)

				grid_data.append(row_data)
		grid_data = sorted(grid_data, key=lambda x: x['code'])
		return grid_data


class StatusWidget(QtGui.QWidget):
	afterSelectionChanged = QtCore.pyqtSignal(str, str, dict) # @2qr2-1

	def __init__(self, parent, entity_type, projectname):
		super(StatusWidget, self).__init__(parent)
		set_windows_app_id('TaskStatus')
		self.setWindowTitle('Task Status')
		self.setWindowIcon(qicons2.view.bar_chart_grey.QIcon)
		self.DICT = self.__dict__

		self._entity_type = entity_type
		self._projectname = projectname
		self._built = False

		self.DICT = self.__dict__

	def showEvent(self, event):
		super(StatusWidget, self).showEvent(event)
		if not self._built:
			self.parent().setCursor(Qt.BusyCursor)
			ignore = DEFAULT_IGNORE.get(self._projectname,{}).get(self._entity_type)
			self.data = shotcount(self._entity_type, self._projectname, ignore=ignore)
			#self.setWindowTitle('Task Status - %s %ss' % (self._projectname.capitalize(), self._entity_type))
			self.setupUi()
			self._built = True
			self.parent().setCursor(Qt.ArrowCursor)


	def _add_spacer(self, parent, width=1, height=1, expanding=True):
		sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
		spacer = QtGui.QSpacerItem(width, height, sizePolicy, QtGui.QSizePolicy.Minimum)
		parent.addItem(spacer)
		return spacer

	def setupUi(self, *x):
		#self.mainLayout = QtGui.QVBoxLayout(self)
		#self.centralwidget = QtGui.QWidget(self)
		#self.mainLayout
		self.verticalLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.verticalLayout)

		self.toolBarLayout = QtGui.QHBoxLayout()
		self._add_spacer(self.toolBarLayout)
		if self._entity_type == 'Asset':
			fc_layout = self._build_ignore_combo(True)
			self.toolBarLayout.addLayout(fc_layout)

		fc_layout = self._build_ignore_combo()
		self.toolBarLayout.addLayout(fc_layout)
		self.refreshButton = QtGui.QPushButton('Reload')
		self.refreshButton.clicked.connect(lambda *x: self.refresh())
		self.toolBarLayout.addWidget(self.refreshButton)

		self.gridParent = QtGui.QVBoxLayout()
		#self.setCentralWidget(self.centralwidget)

		#self._data = self.get_data()

		self.grid = StatusGrid(self,
		                       self.data,
		                       self._entity_type,
		                       self._projectname,
		                       ('StatusWindget', '%s/%s' % (self._entity_type, self._projectname)))

		if GROUPING:
			self.grid.setGroupingNEW('step', caller='StatusWidget')
			#self.grid.updateView(self.data) #.setGrouping('Task')

		label_hbox = QtGui.QHBoxLayout()
		if self._entity_type=='Shot':
			fc_layout = self._build_assume_length(x)
			label_hbox.addLayout(fc_layout)

		self.label_shots = QtGui.QLabel()
		self.label_shots.setMinimumWidth(60)
		self.label_shots.setAlignment(QtCore.Qt.AlignRight)
		self.label_frames = QtGui.QLabel()

		label_hbox.addWidget(self.label_shots)
		label_hbox.addWidget(self.label_frames)
		self._add_spacer(label_hbox)

		self.total_count = QtGui.QLabel('pikken')
		label_hbox.addWidget(self.total_count)
		self._update_total_count()

		if SHOW_TEXT:
			button = QtGui.QPushButton('Show Text')
			label_hbox.addWidget(button)
			button.clicked[bool].connect(self.show_text)

		self.verticalLayout.addLayout(self.toolBarLayout)
		self.verticalLayout.addWidget(self.grid.views.gridView)
		self.verticalLayout.addWidget(self.grid.views.boxView)
		self.verticalLayout.addLayout(label_hbox)
		#self.verticalLayout.setContentsMargins(0,0,10,121)
		#self.resize(600, 600)

		self.initSlots()


	def _build_assume_length(self, x):
		tip = ('Assume project to be of given length when '
		       'calculating how many percent of work are done. '
		       'Use this when not all shots exist in Qshot yet.')
		fc_layout = QtGui.QHBoxLayout(self)
		self.assume_length_checkBox = QtGui.QCheckBox("Assume length:")
		self.assume_length_checkBox.setToolTip(tip)
		fc_layout.addWidget(self.assume_length_checkBox)

		self.assume_length_spinBox = \
		    qwidgets.SpinBox(self, value=75, suffix=' min',
		                     maximumWidth=100, disabled=True,
		                     toolTip = tip,
		                     parentLayout = fc_layout,
		                     onChanged = self.refresh)
		self.assume_length_checkBox.clicked[bool].connect(
		               lambda x: self.assume_length_spinBox.setEnabled(x))
		self.assume_length_checkBox.clicked[bool].connect(self.refresh)
		return fc_layout


	def _build_ignore_combo(self, ignore_asset_types=False):
		import qshot.gui.widgets.statusCombo as combo

		fc_layout = QtGui.QHBoxLayout(self)
		if ignore_asset_types:
			label = QtGui.QLabel("Ignore Types:")
		else:
			if self._entity_type == 'Shot':
				label = QtGui.QLabel("Ignore Seqs:")
			else:
				label = QtGui.QLabel("Ignore %ss:"%self._entity_type)
		#self.ignore_label.setToolTip(tip)
		fc_layout.addWidget(label)

		ENTITY_TYPE = self._entity_type
		class Bobby(object):
			silly_billy = True
			def __init__(self, name):
				self.name = name
				self.code = name
				self.icon = [qicons2.shotgun.Asset, qicons2.shotgun.Shot][ENTITY_TYPE=='Shot']
				self.checkable = False
			def __getitem__(self, key):
				return self.__dict__[key]

		if self._entity_type == 'Shot':
			seqs = execute_query(('SELECT code FROM Sequence where projectname="%s" '
			                      'AND retired=0 '
			                      'ORDER BY code') % self._projectname)
			seqs = [Bobby(q['code']) for q in seqs]
		else:
			if ignore_asset_types:
				seqs = execute_query(('SELECT type FROM Asset where projectname="%s" '
				                      'AND retired=0 GROUP BY type ORDER BY type') % self._projectname)
				seqs = [Bobby(q['type']) for q in seqs]
			else:
				seqs = execute_query(('SELECT code FROM Asset where projectname="%s" '
				                      'AND retired=0 ORDER BY code') % self._projectname)
				seqs = [Bobby(q['code']) for q in seqs]

		combo = combo.IconCheckBoxCombo(self, seqs)

		# Temp elias fix 2017
		# [u'q001.0', u'q002.0', u'q003.0', u'q006.0', u'q007.0', u'q008.0', u'q009.0', u'q010.0', u'q012.0', u'q012.5', u'q013.0', u'q014.0', u'q014.2', u'q014.4', u'q014.6', u'q014.8', u'q015.0', u'q016.0', u'q016.8', u'q021.0', u'q022.0', u'q023.0', u'q024.2', u'q024.4', u'q024.6', u'q024.8', u'q025.0', u'q026.0', u'q027.0', u'q028.0', u'q029.0', u'q029.5', u'q030.0', u'q031.0', u'q032.0', u'q033.0', u'q034.0', u'q036.0', u'q037.0', u'q038.0', u'q039.0', u'q040.0', u'q041.0', u'q042.0', u'q042.5', u'q047.0', u'q048.0', u'q048.2', u'q048.4', u'q050.0', u'q051.0', u'q060.0', u'q061.0', u'q062.0', u'q063.0', u'q064.0', u'q065.0', u'q066.0', u'q067.0', u'q068.0', u'q069.0', u'q070.0', u'q071.0', u'q072.0', u'q073.0', u'q074.0', u'q075.0', u'q076.0', u'q077.0', u'q080.2', u'q080.4', u'q081.0', u'q082.0', u'q083.0', u'q084.0', u'q085.0', u'q086.0', u'q087.0', u'q089.0', u'q090.0', u'q090.5', u'q091.0', u'q091.5', u'q092.0', u'q092.2', u'q092.4', u'q092.6', u'q092.8', u'q094.0', u'q095.0', u'q097.0']
		ignore = DEFAULT_IGNORE.get(self._projectname,{}).get(self._entity_type)
		if ignore:
			combo.setValues3(ignore, blockSignals=True, setCheckState=True)

		if ignore_asset_types:
			self.ignore_types_combo = combo
		else:
			self.ignore_combo = combo

		combo.view().setMinimumWidth([150,100][self._entity_type=='Shot'])
		fc_layout.addWidget(combo)
		return fc_layout


	def refresh(self, assume_length=None):
		self.setCursor(Qt.BusyCursor)
		ignore = [item.code for item in self.ignore_combo.getCheckedData()]
		if self._entity_type=='Shot':
			if assume_length is None and self._entity_type=='Shot':
				if self.assume_length_checkBox.isChecked():
					assume_length = self.assume_length_spinBox.value()*24*60
			self.data = shotcount(self._entity_type, self._projectname,
			                      assume_length, ignore)
		else:
			ignore_types = [item.code for item in self.ignore_types_combo.getCheckedData()]
			self.data = shotcount(self._entity_type, self._projectname,
			                      ignore=ignore, ignore_types=ignore_types)
		tm = time.time()

		self._update_total_count()
		self.grid.refresh(self.data)

		print 'grid refresh', round(time.time()-tm, 3)
		self.setCursor(Qt.ArrowCursor)


	def _update_total_count(self):
		if self.data['total_frames'] not in (None, ''):
			duration = time_pretty(self.data['total_frames'])
		else:
			duration = '(unknown)'
		self.data['duration'] = duration

		if self._entity_type=='Shot':
			self.total_count.setText(
			    'Total: %(total_shots)s shots/%(total_frames)s frames (%(duration)s)'\
			    % self.data)
		else:
			self.total_count.setText(
			    'Total: %(total_shots)s assets' % self.data)


	#def onShow(self):
	if SHOW_TEXT:
		def show_text(self):
			from qshot.qt.window import Dialog
			text = shotcount(self._entity_type, self._projectname)['text']

			win = Dialog(self, title='Updates', text='\n'.join(text),
			             buttons=False,
			             width=500, height=650, font='courier',
			             horizontalLayout=False)
			win.show()
			return win


	def initSlots(self):
		self.grid.VIEW.signal_selectionChanged_DATA.connect(self.selectionChanged)
		self.grid.VIEW.signal_afterSelectionChanged_DATA.connect(self._afterSelectionChanged)


	def selectionChanged(self, view, rows):
		shots, frames, percent = 0,0,0
		for sourcedata in [r.sourcedata for r in rows]:
			if not r.treeItemx.isGroupingRow:
				shots   += sourcedata['entities']
				if self._entity_type=='Shot':
					frames  += sourcedata['Frames']
				#percent += int(sourcedata['Percent'][:-2])

		same_step = all([x.sourcedata['step'] == rows[0].sourcedata['step'] \
		                 for x in rows])

		if same_step:
			if self._entity_type=='Shot':
				shots_str = ('%s shots' % str(shots)).rjust(12)
				frames_str = ('%s frames' % str(frames)).rjust(20)
				duration = time_pretty(frames)
				self.label_shots.setText(shots_str+' '+frames_str + '/' + duration)
			else:
				self.label_shots.setText(('%s assets' % str(shots)).rjust(12))
		else:
			self.label_shots.setText('')
##		self.label_shots.setText('%s shots, '% (str(shots).rjust(5)))
##		self.label_frames.setText('%s frames'% (str(frames).rjust(5)))

	def _afterSelectionChanged(self, view, rows): # @2qr2-1
		sourcedata = [x.sourcedata for x in rows]
		steps_statuses = {}
		for d in sourcedata:
			steps_statuses.setdefault(d['step'], [])
			steps_statuses[d['step']].append(d['status'])
		self.afterSelectionChanged.emit(self._entity_type, self._projectname, steps_statuses)

_TABWIDGET_STYLESHIT = """
        QTabWidget::pane { /* The tab widget frame */
            border-top: 1px solid rgb(KAKKA);
            margin: 0px,0px,0px,10px;
            border: 3px;
            border-top: 1px solid rgb(KAKKA);
         }
        QTabBar::tab {
            background: rgb(60,60,60);
            border: 1px solid transparent;
            border-bottom: 0px;
            border-top-left-radius: 5px;
            border-top-right-radius: 5px;
            min-width: 50px;
            font-size: 11px;

            padding: 2px;
            padding-left: 10px;
            padding-right: 10px;
            padding-top: 2px;
            margin-top: 1px;
         }
         QTabBar::tab:hover {background-color: rgb(40,40,40);}
         QTabBar::tab:!selected {color: rgb(TEXT_NOT_SELECTED);}
         QTabBar::tab:selected {
             /*font-weight: bold;*/
             color: orange;
             border-bottom: 2px solid grey;
        }
"""
TABWIDGET_STYLESHIT = _TABWIDGET_STYLESHIT.replace('KAKKA','55,55,55')\
    .replace('TAB_HOVER','155,55,55')\
    .replace('TEXT_NOT_SELECTED','222,222,222')\
    .replace('TEXT_SELECTED', '250,250,250')


class _LazyWidget(QtGui.QFrame):
	def __init__(self, parent, build_method, whatsThisShit='',
	             scrollable=False):#, widget_class_, **build_arguments):
		super(_LazyWidget, self).__init__(parent)
		self._built = False
		self._build_method = build_method
		self._whatsThisShit = whatsThisShit
		self._scrollable = scrollable

	def showEvent(self, event):
		super(_LazyWidget, self).showEvent(event)
		if not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()

	def resizeEvent(self, event):
		super(_LazyWidget, self).resizeEvent(event)
		if self.isVisible() \
		   and not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()

	def build(self):
		SPACE = 0
		tm = time.time()
		if not self._built:
			tm = time.time()
			self.child_widget = self._build_method()
			self._built = True
			layout = QtGui.QVBoxLayout(self)
			self.setLayout(layout)
			self.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			layout.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			layout.addWidget(self.child_widget)

			print '\n\nBUILT LAZY TAB', self.child_widget.__class__.__name__, round(time.time()-tm, 3)
		return self.child_widget



class StatusWindow(MainWindow):
	afterSelectionChanged = QtCore.pyqtSignal(str, str, dict) # @2qr2-1

	# separate signals emitted by SmScheduleBoard - clean up later
	signal_loadShot = QtCore.Signal(list)   # @2qr2-2
	signal_shotUpdated = QtCore.Signal(dict)# @2qr2-2

	def __init__(self, parent, defaultWidth=None, defaultHeight=None):
		self._app_id = qshot.__id__[0], qshot.__id__[1]+'-StatusWindow'
		super(StatusWindow, self).__init__(parent, app_id=self._app_id)
		self.DICT = self.__dict__

		self.setWindowTitle('Schedule/Status')
		self.setWindowIcon(qicons2.launcher.calendar.QIcon)
		if defaultWidth and defaultHeight:
			self.resize(defaultWidth, defaultHeight)
		self._app_id = ('qshot', 'statusWasdinasdow2')
		self._ignoreSavedTabIndex = False
		w = QtGui.QWidget(self)
		self.setCentralWidget(w)
		l = QtGui.QHBoxLayout(w)
		w.setContentsMargins(0,10,0,5) # ltrb
		w.setContentsMargins(0,0,0,0)

		self.tabWidget = QtGui.QTabWidget(self)
		self.tabWidget.setStyleSheet(_TABWIDGET_STYLESHIT)

		l.addWidget(self.tabWidget)
		self.tabs = []


	def addTab(self, entity_type, projectname, label):
		def callback(entity_type, projectname, label):
			widget = StatusWidget(self.tabWidget, entity_type, projectname)
			widget.afterSelectionChanged.connect(lambda *x: self.afterSelectionChanged.emit(*x))
			return widget

		build = lambda e=entity_type, p=projectname, l=label: callback(e, p, l)
		tab = _LazyWidget(self.tabWidget, build, label)
		self.tabs.append([label, entity_type, projectname, tab])
		self.tabWidget.addTab(tab, label)


	def addSolanWeeklyOutput(self):
		import qshot.apps.sm_schedule.weekly_output.weekly_output_gui as weekly_output
		self.solanWeekly = weekly_output.WeeklyOutputWidget(self.tabWidget)
		self.tabs.append([' Hakke Output ', 'Weekly', 'hakkebakke', self.solanWeekly])
		self.tabWidget.addTab(self.solanWeekly, 'Hakke Output')

	def addScheduleBoard(self):
		def callback():
			self.setCursor(Qt.BusyCursor)
			import qshot.apps.sm_schedule.schedule_board as schedule_board
			window = schedule_board.main(self.tabWidget)
			self.setCursor(Qt.ArrowCursor)
			window.signal_loadShot.connect(lambda *x: self.signal_loadShot.emit(*x))
			window.signal_shotUpdated.connect(lambda *x: self.signal_shotUpdated.emit(*x))
			return window

		lazyWidget = _LazyWidget(self.tabWidget, lambda: callback())
		self.tabs.append([' Solan ScheduleBoard ', 'ScheduleBoard',
		                  'hakkebakke', lazyWidget])
		self.tabWidget.addTab(lazyWidget, 'Solan TinyBoard')


	def selectTab(self, entity_type, projectname, force=False):
		for i, (l, e, prj, tab) in enumerate(self.tabs):
			if e==entity_type and prj==projectname:
				self.tabWidget.setCurrentIndex(i)
				if force:
					self._ignoreSavedTabIndex = True
				break

	def settingsWrite(self):
		settings = super(StatusWindow, self).settingsWrite()
		settings.setValue('selectedTab', self.tabWidget.currentIndex())
		return settings

	def showEvent(self, event):
		self.restoreSettings()
		if _splashscreen:
			_splashscreen.hide()
		super(StatusWindow, self).showEvent(event)

	def restoreSettings(self):
		settings = super(StatusWindow, self).restoreSettings()
		selectedTab = settings.value('selectedTab', None)
		if selectedTab and not self._ignoreSavedTabIndex:
			self.tabWidget.setCurrentIndex(selectedTab)

def main(parent=None, show=False):
	window = StatusWindow(parent,
	                      defaultWidth=600,
	                      defaultHeight=800)
	tabs = [['Asset', 'elias', 'Elias Assets'],
	        ['Shot',  'elias', 'Elias Shots'],
	        #['Shot',  'solan3','Solan3 Shots'],
	        #['Shot',  'knerten4','Knerten4 Shots'],
	        #['Asset', 'odd', 'Odd Assets'],
	        #['Shot',  'odd', 'Odd Shots'],
	        #['Shot',  'hakkebakke',  'Hakke Shots',
	        ]

	for i, (entity_type, projectname, label) in enumerate(tabs):
		window.addTab(entity_type, projectname, label)
	window.addSolanWeeklyOutput()
	window.addScheduleBoard()

	#window.resize(600,800)
	#window.selectTab('Shot', 'solan2')
	if show:
		window.show()
	return window

if __name__=='__main__':
	def on_selection_changed(*x):
		print 'SELECTION CHANGED', x
	window = main()
	import qshot.qt.darkscheme as scheme
	darkScheme = scheme.DarkScheme(style='plastique')
	darkScheme.applyStyle(window)
	if len(sys.argv)>1:
		window.tabWidget.setCurrentWidget(window.solanWeekly)
	window.show()
	qapp.exec_()
