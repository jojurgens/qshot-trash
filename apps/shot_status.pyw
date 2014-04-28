import os
import sys
import MySQLdb
import MySQLdb.cursors
import sys
if os.name=='posix':
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/')
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/packages/')
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/packages/qpath/')
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/packages/qshot/qshot_1_6_4/')
else:
	sys.path.insert(0, r'S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_2')


import qscripts_config as qsconfig
from qshot.edl.timecode import time_pretty

from qshot.qgrid.controller import Controller
import qshot.qt.icons as qicons
import qshot.config as CONFIG
from qshot.qgrid._dependencies.window3 import MainWindow


from qshot.qt import QtGui, QtCore, Qt
'''
SELECT COUNT(t_anim_status), t_anim_status FROM shot WHERE projectname='big_buck_bunny'
AND t_anim_status NOT IN ('wtg', 'rdy', 'ip', 'rev', 'apr', 'rej', 'fin', 'hld', 'omt') GROUP BY t_anim_status

SELECT id, `code`, t_anim_status FROM shot WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_anim_status IS NULL OR t_anim_status='')

UPDATE shot SET t_anim_status = 'wtg'  WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_anim_status IS NULL OR t_anim_status='')


SELECT COUNT(t_light_status), t_light_status FROM shot WHERE projectname='big_buck_bunny'
AND t_light_status NOT IN ('wtg', 'rdy', 'ip', 'rev', 'apr', 'rej', 'fin', 'hld', 'omt') GROUP BY t_light_status

SELECT id, `code`, t_light_status FROM shot WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_light_status IS NULL OR t_light_status='')

UPDATE shot SET t_light_status = 'wtg'  WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_light_status IS NULL OR t_light_status='')



SELECT COUNT(t_render_status), t_render_status FROM shot WHERE projectname='big_buck_bunny'
AND t_render_status NOT IN ('wtg', 'rdy', 'ip', 'rev', 'apr', 'rej', 'fin', 'hld', 'omt') GROUP BY t_render_status

SELECT id, `code`, t_render_status FROM shot WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_render_status IS NULL OR t_render_status='')

UPDATE shot SET t_render_status = 'wtg'  WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_render_status IS NULL OR t_render_status='')



SELECT COUNT(t_vfx_status), t_vfx_status FROM shot WHERE projectname='big_buck_bunny'
AND t_vfx_status NOT IN ('wtg', 'rdy', 'ip', 'rev', 'apr', 'rej', 'fin', 'hld', 'omt') GROUP BY t_vfx_status

SELECT id, `code`, t_vfx_status FROM shot WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_vfx_status IS NULL OR t_vfx_status='')

UPDATE shot SET t_vfx_status = 'wtg'  WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_vfx_status IS NULL OR t_vfx_status='')



SELECT COUNT(t_comp_status), t_comp_status FROM shot WHERE projectname='big_buck_bunny'
AND t_comp_status NOT IN ('wtg', 'rdy', 'ip', 'rev', 'apr', 'rej', 'fin', 'hld', 'omt') GROUP BY t_comp_status

SELECT id, `code`, t_comp_status FROM shot WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_comp_status IS NULL OR t_comp_status='')

UPDATE shot SET t_comp_status = 'wtg'  WHERE projectname='big_buck_bunny' AND seqname!= 'q801.0' AND (t_comp_status IS NULL OR t_comp_status='')

'''

def shotcount(projectname):

	db = MySQLdb.connect(host = qsconfig.mysql_hostname,
	                     port = qsconfig.mysql_port,
	                     user = qsconfig.mysql_user,
	                     passwd = qsconfig.mysql_password,
	                     db='qshot2',
	                     cursorclass=MySQLdb.cursors.DictCursor)
	cursor = db.cursor()

	SHIT = {}

	cursor.execute(("SELECT COUNT(id) AS count, SUM(cut_duration) as frames "
	                "FROM shot WHERE projectname='big_buck_bunny' and seqname!='q801.0'"))
	result = cursor.fetchone()
	total_shots = result['count']
	total_frames = result['frames']

	text = ['PELLE SHOTS STATUS']
	data = []
	#text.append('\n%s\nPELLE SHOTS STATUS' % ('-'*100))

	statuses = ['wtg', 'rdy', 'ip', 'rev', 'apr', 'rej', 'fin', 'hld', 'omt']
	for step in ('anim','light','render','vfx','comp'):
		text.append('')
		if step=='comp':
			statuses.insert(3, 'slap')
		if step=='render':
			statuses.insert(2, 'prw')

		select = 'SELECT COUNT(id) AS count, SUM(cut_duration) AS frames, seqname '
		from_where = "FROM shot WHERE (%s t_%s_status = '%s') AND projectname='%s' AND seqname != 'q801.0'"

		for status in statuses:
			where = from_where % ('', step, status, projectname)

			if status == 'wtg':
				where = from_where % ('t_%s_status IS NULL OR'%step, step, status, projectname)

##				status_query = (select + where)
##				seqs_query = "SELECT seqname %s GROUP BY seqname" % where)
##			else:
##				where = from_where % ('', step, status, projectname)
##				status_query = (select + from_where % ('', step, status, projectname))
			#prinxt status_query

			status_query = 'SELECT COUNT(id) AS count, SUM(cut_duration) AS frames, seqname ' + where
			seq_query = 'SELECT seqname %s GROUP BY seqname ORDER BY seqname' % where

			cursor.execute(status_query)
			status_result = cursor.fetchone()

			cursor.execute(seq_query)
			seqs_result = cursor.fetchall()
			seqs_result = [q['seqname'] for q in seqs_result]

			count = str(status_result['count'] or 0)
			frames = str(status_result['frames'] or 0)
			percent = str(int(100 * float(frames)/float(total_frames)))

			data.append((step, status, count, frames, percent, seqs_result))

			text.append('%s%s %s shots%s frames   %s' \
			            % (step.ljust(8), (status+':').ljust(5), count.rjust(3),
			               frames.rjust(6), (percent+'%').rjust(6)))

	text.append('\nCurrent total shots: %i' % total_shots)
	text.append('Current total frames: %i' % total_frames)

	return {
	    'data': data,
	    'text': text,
	    'total_shots': total_shots,
	    'total_frames': total_frames
	}

##def get_duration(frames):
##	dur = duration / 24
##	if dur


class StatusGrid(MainWindow):
	__version__ = 1.0
	_app_id = ('StatusGrid', str(__version__))
	columns = [
	    {'name': 'Task',   'datatype': 'str', 'width': 100},
	    {'name': 'Step',   'datatype': 'str', 'width': 120},
	    {'name': 'Percent','datatype': 'int', 'width': 80, 'delegate': 'ProgressBar'},
	    {'name': 'Shots',  'datatype': 'int', 'width': 40},
	    {'name': 'Frames', 'datatype': 'int', 'width': 46},
	    {'name': 'Duration', 'datatype': 'str', 'width': 60, 'align': 'right'},
	    {'name': 'Sequences','datatype': 'str', 'width': 80},
	    #{'name': 'Sequences','datatype': 'str', 'width': 80}
	]
	for c in columns:
		c['code'] = c['name']
		c['nicename'] = c['name']

	def __init__(self, parent=None):
		super(StatusGrid, self).__init__(parent)
		self.DICT = self.__dict__


	def _add_spacer(self, parent, width=1, height=1, expanding=True):
		sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
		spacer = QtGui.QSpacerItem(width, height, sizePolicy, QtGui.QSizePolicy.Minimum)
		parent.addItem(spacer)
		return spacer

	def setupUi(self, *x):
		self.centralwidget = QtGui.QWidget(self)
		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.gridParent = QtGui.QVBoxLayout()
		self.setCentralWidget(self.centralwidget)

		self._data = self.get_data()

		self.grid = Controller(
		    parent = self,
		    name = 'Pelle Shots Status',
			app_id = ['pelle_status', '1'],
			data = self._data,
##		    globalGridConfig = {
##		        'showGridLines': True,
##		        'hoverCells': False
##		    },
			columnConfig = self.columns
		)
		self.grid.VIEW.setGrouping('Task')
		#self.grid.updateView(self._data),#.setGrouping('Task')
		try:
			self.grid.VIEW.setFocusPolicy(Qt.NoFocus)
		except:
			pass
		self.label_shots = QtGui.QLabel()
		self.label_shots.setMinimumWidth(60)
		self.label_shots.setAlignment(QtCore.Qt.AlignRight)
		self.label_frames = QtGui.QLabel()

		label_hbox = QtGui.QHBoxLayout()
		label_hbox.addWidget(self.label_shots)
		label_hbox.addWidget(self.label_frames)
		self._add_spacer(label_hbox)

		self._source_data['duration'] = time_pretty(self._source_data['total_frames'])
		label_hbox.addWidget(QtGui.QLabel(
		    'Total: %(total_shots)s shots/%(total_frames)i frames (%(duration)s)'\
		    % self._source_data))

		button = QtGui.QPushButton('Show Text')
		label_hbox.addWidget(button)
		button.clicked[bool].connect(self.show_text)


		self.verticalLayout.addWidget(self.grid.views.gridView)
		self.verticalLayout.addWidget(self.grid.views.boxView)
		#self.grid.views.gridView.hide()
		self.verticalLayout.addLayout(label_hbox)
		#self.verticalLayout.setContentsMargins(0,0,10,121)

##		# single time message
##		self.verticalLayout.addWidget(QtGui.QLabel(
##		    ('\nThese numbers only reflect shots in sequences that have been handed out; '
##		     '\nnot the entire movie. Percentages are based on 100 000 frames')))
		self.resize(500, 600)

	#def onShow(self):

	def show_text(self):
		from qshot.qgrid._dependencies.window2 import Dialog
		text = shotcount('big_buck_bunny')['text']

		win = Dialog(self, title='Updates', text='\n'.join(text),
			         buttons=False,
			         width=500, height=650, font='courier',
			         horizontalLayout=False)
		win.show()
		return win


	def initSlots(self):
		self.grid.VIEW.signal_selectionChanged.connect(self.selectionChanged)


	def selectionChanged(self, rows):
		shots, frames, percent = 0,0,0
		for sourcedata in [r.sourcedata for r in rows]:
			if not r.item.isGroupingRow:
				shots   += sourcedata['Shots']
				frames  += sourcedata['Frames']
				#percent += int(sourcedata['Percent'][:-2])
		shots_str = ('%s shots' % str(shots)).rjust(12)
		frames_str = ('%s frames' % str(frames)).rjust(20)
		duration = time_pretty(frames)
		self.label_shots.setText(shots_str+' '+frames_str + '/' + duration)
##		self.label_shots.setText('%s shots, '% (str(shots).rjust(5)))
##		self.label_frames.setText('%s frames'% (str(frames).rjust(5)))

	def get_data(self):
		#import projects.big_buck_bunny.shot_status as shot_status
		status = shotcount('big_buck_bunny')
		self._source_data = status

		import random
		grid_data = []

##		step_icons = {
##				'headerIcon':qicons.tasks.layout_12.getQPixmap(), 'hidden':True}),
##	    ('task:block',     'Block',     'task2',   False,  {'width':66, 'step':'block',  'headerIcon':qicons.tasks.block_12.getQPixmap(),  'hidden':True}),
##	    ('task:anim',      'Anim',      'task2',   False,  {'width':66, 'step':'anim',   'headerIcon':qicons.tasks.anim_12.getQPixmap()}),
##	    ('task:light',     'Light',     'task2',   False,  {'width':75, 'step':'light',  'headerIcon':qicons.tasks.light_12.getQPixmap()}),
##	    ('task:render',    'Render',    'task2',   False,  {'width':50, 'step':'render', 'headerIcon':qicons.tasks.render_12.getQPixmap()}),
##	    ('task:vfx',       'Vfx',       'task2',   False,  {'width':66, 'step':'vfx',    'headerIcon':qicons.tasks.fx_12.getQPixmap()}),
##	    ('task:comp',      'Comp',      'task2',   False,  {'width':66, 'step':'comp',   'headerIcon':qicons.tasks.comp_12.getQPixmap()}),

		status_icons = qicons.StatusIcons()

		for (task, step, shots, frames, percent, seqs) in self._source_data['data']:
			if task=='anim' and step=='rej':
				continue

			row_data = {}
			#for i, k in enumerate([c['name'] for c in self.columns]):
			#	row_data[k] = entry[i]
			def seqnum(seq):
				if seq=='08_a-team':
					return '8'
				if seq=='09_tree_trunk':
					return '9'
				if not seq.endswith('.0'):
					seq = float(seq[1:])
				else:
					seq = int(q[1:4])
				return str(seq)

			# border self.palette.setBrush(QPalette.WindowText, QBrush(BLUE))
			# border left top  self.palette.setBrush(QPalette.Button, QBrush(GREEN))
			row_data.update({
			    'Task': task.capitalize(),
			    #{
			    #    'iconXXX': qicons.tasks.get(task+'_12'),
			    #    'value': task.capitalize()},
			    'Step': step,
			    #{
			    #    'iconXXX':    status_icons.get(step),
			    #    'value':      step,#CONFIG._pelle2_task_statuses.get(step, step),
			    #    'value_sort': step,#str(CONFIG.status_by_name.get(step)[0]),
			    #    },
			    'Shots': int(shots),
			    'Frames': int(frames),
			    'Duration': time_pretty(int(frames)),
			    'Percent': int(percent),
			    'Sequences': ', '.join([seqnum(q) for q in seqs]),
			    #{
			    #    'value': ', '.join([seqnum(q) for q in seqs]),
			    #   'tooltip': '\n'.join(seqs)
			    #},
			    #'Percent': str(random.randint(0,100))+'% ',
			    'type': 'whatever'
			})
			grid_data.append(row_data)
		return grid_data

if __name__=='__main__':
	#MailWindow.launch(dark=True)
	app = QtGui.QApplication([])
	StatusGrid.launch(dark=1, sysexit=False)
	#ui = StatusGrid()
	#ui.show()
	#ui = show_pelle_status()
	app.exec_()