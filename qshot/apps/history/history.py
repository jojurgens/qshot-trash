from __future__ import print_function
__all__ = ['TaskHistory', 'EditorialHistory',
		   'show_history', 'showEntityHistoryDialog']


# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import datetime as dt
import qshot
from qshot import qgrid
from qshot import api
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.lib.helpers

""" EVENTS

SELECT * FROM EventLog WHERE
	(	( attribute_name = 'retired' AND entity_type != 'Assetfile' )
	  OR	( event_type='create' AND entity_type NOT IN ('Task','Version','Assetfile') AND USER != 'jo'  )
	  OR	( entity_type = 'Assetfile' AND attribute_name IN ('asset_id','shot_id') AND USER != 'Jo')
	  OR 	( entity_type = 'Shot' AND attribute_name IN ('cut_in','cut_out','edit_in','edit_out', 'scene') AND old_value IS NOT NULL )
	  OR	( entity_type = 'Task' AND attribute_name IN ('status', 'usernames') )
	  OR	( entity_type = 'Version' AND attribute_name = 'newest' AND USER != 'Jo')
	)
	AND created_at>'2014-05-13' AND projectname = 'knutsen' ORDER BY created_at DESC


"""
class TaskHistory(QtGui.QWidget):
	def __init__(self, parent, APPX, what='Task', projectname=''):
		#assert parent is not None
		super(TaskHistory, self).__init__(parent)

		self.what = what
		self.TASK_ID = None
		self.projectname = projectname
		self.appx = APPX

		#widget = QtGui.QWidget(self)
		self._layout = QtGui.QVBoxLayout(self)
		self.setLayout(self._layout)
		self.build()


	def build(self):
		previous_monday = qshot.lib.helpers.days_in_week(offset=0)[0]
		yesterday = str(dt.date.today() - dt.timedelta(days=1))

		self.f_date = QtGui.QDateEdit(self)
		self.f_date.setMinimumSize(QtCore.QSize(88, 0))
		self.f_date.setMaximumSize(QtCore.QSize(88, 16777215))
		self.f_date.setDate(QtCore.QDate(previous_monday))
		self.f_date.setCalendarPopup(True)
		self.f_date.dateChanged.connect(lambda *x: self.load())

		self.f_skip_omni = QtGui.QCheckBox('Skip MsProject')
		self.f_skip_omni.setChecked(False)
		self.f_skip_omni.clicked.connect(self.load) # PySide OK

		self.f_text = QtGui.QLineEdit()
		self.b_search = QtGui.QPushButton('Search')
		self.b_search.clicked.connect(self.load) # PySide OK

		toolbar = QtGui.QHBoxLayout()
		self.enable_limit_dates = QtGui.QCheckBox(' Show Events after ')
		self.enable_limit_dates.clicked.connect(
		    lambda x: self.setDateLimit(x, False))
		toolbar.addWidget(self.enable_limit_dates)

		toolbar.addWidget(self.f_date)
		toolbar.addWidget(QtGui.QLabel('  '))
		toolbar.addWidget(self.f_skip_omni)
		toolbar.addWidget(QtGui.QLabel('  '))
		toolbar.addWidget(QtGui.QLabel(' Search Description: '))
		toolbar.addWidget(self.f_text)
		toolbar.addWidget(QtGui.QLabel('  '))
		toolbar.addWidget(self.b_search)
		self._layout.addLayout(toolbar)

		lay2 = QtGui.QHBoxLayout()
		lay2.addWidget(QtGui.QLabel('Sql Query:  '))
		self.f_sql = QtGui.QLineEdit()
		self.f_sql.setStyleSheet('color:grey')
		self.sql_button = QtGui.QPushButton('Execute')
		self.sql_button.clicked.connect(self.execute_query)
		lay2.addWidget(self.f_sql)
		lay2.addWidget(self.sql_button)

		self._add_grid()
		self._layout.addWidget(self.grid.gridView)
		self._layout.addLayout(lay2)


	def _add_grid(self):
		columns = []
		column_widths = {'attribute_name': 47,
	                     'created_at': 116,
	                     'time_ago': 75,
	                     'description': 493,
	                     'entity_name': [100,190][self.what=='Task'],
	                     'entity_type': 67,
	                     'event_type': 71,
	                     'id': 50,
	                     'new_value': 100,
	                     'old_value': 100,
	                     'projectname': 56,
	                     'user': 67}

		is_task = self.what=='Task'
		for code, typ, hid in [
	        #('id', 'int', True),
	        #('code', 'str', True),
	        ('user', 'str', False),
	        ('created_at', 'datetime', False),
	        ('time_ago', 'str', False),
	        #('event_type', 'str', True),
	        #('entity_type', 'str', True),
	        ('entity_name', 'str', False),
	        ('attribute_name', 'str', False),
	        ('old_value', 'str', False),
	        ('new_value', 'str', False),
	        #('projectname', 'str', True),
	        #('description', 'str', True)
	        ]:
			columns.append({
		        'code': code,
		        'nicename': ' '.join([x.capitalize() for x in code.split('_')]),
		        'name': ' '.join([x.capitalize() for x in code.split('_')]),
		        'datatype': typ,
		        'hidden': hid,
		        'width': column_widths.get(code, 50)
		    })

		from qshot.qgrid.controller import Controller # Must construct a QApplication before a QPaintDevice
		self.grid = Controller(self,
		                       lazy = False,
		                       APPX = self.appx,
		                       objectName2018 = 'qshot_eventlog-'+self.what,
		                       columnConfig = columns,
		                       classes = {
		                           c.QGRID_MENU: TaskHistoryContextMenu
		                           }
		                       )
		#data = data)

	def query(self, **kwargs):
		query = """
SELECT id, created_at, user, old_value, new_value, entity_name, attribute_name
FROM eventlog
WHERE entity_type = 'Task'
  AND attribute_name IN ('bid_days',
		                 'days_adjust',
		                 'status',
		                 'usernames')"""

		if kwargs.get('projectname'):
			query += "\n  AND projectname='%s'" % kwargs['projectname']
		if kwargs.get('entity_id'):
			query += "\n  AND entity_id=%i" % kwargs['entity_id']
		if kwargs.get('date'):
			query += "\n  AND created_at >= '%s 00:00:00'" % kwargs['date']
		query +='\nORDER BY id DESC'
		print(query)
		return query


	def load(self, link_type='', task_id=None, entity_id=None, projectname='',
	         skip_omni=None, text='', date=''):
		self.setCursor(Qt.BusyCursor)
		if task_id:
			self.TASK_ID = task_id
		else:
			task_id = self.TASK_ID

		if not date:
			if self.enable_limit_dates.isChecked():
				date = self.f_date.date().toPyDate()

		text = text or self.f_text.text().replace('*','%')
		if skip_omni is None:
			skip_omni = self.f_skip_omni.isChecked()
			skip_omni = ['', " AND USER != 'MsProject'"][skip_omni]
		projectname = projectname or self.projectname
		entity_id = task_id if task_id else ''

		if text:
			text = " AND description LIKE '%"+text+"%'"

		self._currentFilters = locals().copy()
		self._currentFilters.pop('self')
		query = self.query(**self._currentFilters)
##		    "SELECT * FROM eventlog WHERE entity_type = 'Task'"
##		    " AND attribute_name IN ('due_date','start_date', 'duration', 'status','users')"
##		    " AND created_at > '%s'%s%s%s%s"
##		    " ORDER BY id DESC") % (date, text, projectname, skip_omni, task_id)

		#AND USER NOT IN ('jo','joju') %s

		self.setQueryText(query)
		self.execute_query(query)


	def execute_query(self, query=''):
		query = query or self.f_sql.text()
		import qshot.lib.helpers as h
		data = api.execute_query(query)
		import datetime as dt
		for i, d in enumerate(data):
			if 'id' not in d:
				d['id'] = i
			d['time_ago'] = h.time_ago(d['created_at'])
			d['code'] = '%05d %s' % (i, d['created_at'])
		self.grid._loadGrid(data)
		self.setCursor(Qt.ArrowCursor)

		self.setWindowTitle('Showing %i tasks'%len(data))

	def setQueryText(self, querystr):
		querystr = querystr.replace('\n',' ').replace('\t',' ')
		while '  ' in querystr:
			querystr = querystr.replace('  ',' ')
		self.f_sql.setText(querystr)


	def setDateLimit(self, state, blockSignals):
		self.f_date.setEnabled(state)
		if not blockSignals:
			self.load(self._currentFilters['link_type'],
			          self._currentFilters['task_id'])

	def setEnableLimitDates(self, state, blockSignals=True):
		self.enable_limit_dates.setChecked(state)
		self.setDateLimit(state, blockSignals)

	def keyPressEvent(self, event):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == keyPress and event.key() in (Qt.Key_Enter, Qt.Key_Return):
			self.load()
		super(TaskHistory, self).keyPressEvent(event)


import qshot.qgrid.menus as qgrid_menus
class TaskHistoryContextMenu(qgrid_menus.ViewContextMenu):
	def setup_menu(self):
		self.makeAction2(self, 'Restore to Old Value',
		                 self.restore,
		                 qicons.actions.refresh)

	def restore(self):
		events = [x.sourcedata['id'] for x in self.selected]
		import qshot.api.util.restore as restore
		restore.eventlog_restore(events)


"""
SELECT Task.code AS "Task.code",  Version.code AS "Version.code",  Shot.code AS "Shot.code",
EventLog.user, EventLog.description, EventLog.event_type, EventLog.entity_type, EventLog.entity_name, EventLog.created_at
FROM EventLog
LEFT OUTER JOIN `Task` ON (EventLog.entity_type = 'Task' AND Task.id = Eventlog.entity_id)
LEFT OUTER JOIN `Version` ON (EventLog.entity_type = 'Version' AND Version.id = Eventlog.entity_id)
LEFT OUTER JOIN `Shot` ON (EventLog.entity_type = 'Shot' AND Shot.id = Eventlog.entity_id)
WHERE
 /*
	(	( EventLog.attribute_name = 'retired' AND entity_type != 'Assetfile' )
	  OR	( EventLog.event_type='create' AND entity_type NOT IN ('Task','Version','Assetfile') AND USER != 'jo'  )
	  OR	( EventLog.entity_type = 'Assetfile' AND attribute_name IN ('asset_id','shot_id') AND USER != 'Jo')
	  OR	( EventLog.entity_type = 'Shot' AND attribute_name IN ('cut_in','cut_out','edit_in','edit_out', 'audio', 'scene') AND old_value IS NOT NULL )
	  OR	( EventLog.entity_type = 'Task' AND attribute_name IN ('status', 'usernames') )
	  OR	( EventLog.entity_type = 'Version' AND attribute_name = 'newest' AND USER != 'Jo')
	)
	AND */
	EventLog.created_at >= '2014-05-15' AND EventLog.projectname = 'knutsen' ORDER BY EventLog.created_at DESC
"""


class EventLog(TaskHistory):
	def query(self, **kwargs):
		kwargs['user'] = "AND USER != 'jo'"
		if 'AND projectname' in kwargs['projectname']:
			kwargs['project'] = kwargs['projectname']
		else:
			kwargs['project'] = "AND projectname = '%s'" % kwargs['projectname']
		query = """SELECT * FROM EventLog WHERE
(	( attribute_name = 'retired' AND entity_type != 'Assetfile' )
  OR	( event_type='create' AND entity_type NOT IN ('Task','Version','Assetfile','AudioFile') {user}  )
  OR	( entity_type = 'Assetfile' AND attribute_name IN ('path_base') {user})
  OR	( entity_type = 'Shot' AND attribute_name IN ('cut_in','cut_out','edit_in','edit_out', 'scene') AND old_value IS NOT NULL )
  OR	( entity_type = 'Task' AND attribute_name IN ('status', 'usernames') )
  OR	( entity_type = 'Project' )
  OR	( entity_type = 'Version' AND attribute_name = 'newest' {user} )
	)
	AND created_at >= '{date}' {project} {text} {skip_omni}
	ORDER BY created_at DESC""".format(**kwargs)
		print(query)
		return query



class EditorialHistory(TaskHistory):
	def build(self):
		self.f_date = QtGui.QDateEdit(self)
		self.f_date.setMinimumSize(QtCore.QSize(88, 0))
		self.f_date.setMaximumSize(QtCore.QSize(88, 16777215))
		self.f_date.setDate(QtCore.QDate(2018, 01, 01))
		self.f_date.setCalendarPopup(True)
		self.f_date.dateChanged.connect(lambda *x: self.load())

		self.f_text = QtGui.QLineEdit()
		self.b_search = QtGui.QPushButton('Search')
		self.b_search.clicked.connect(self.load) # PySide OK

		self.f_cut = QtGui.QCheckBox('Cut In/Out')
		self.f_cut.setChecked(False)
		self.f_cut.clicked.connect(self.load) # PySide OK

		self.f_edit = QtGui.QCheckBox('Edit In/Out')
		self.f_edit.setChecked(False)
		self.f_edit.clicked.connect(self.load) # PySide OK

		self.f_length = QtGui.QCheckBox('Length')
		self.f_length.setChecked(False)
		self.f_length.clicked.connect(self.load) # PySide OK

		self.f_audio = QtGui.QCheckBox('Audio')
		self.f_audio.setChecked(False)
		self.f_audio.clicked.connect(self.load) # PySide OK

		self.f_text = QtGui.QLineEdit()
		self.b_search = QtGui.QPushButton('Search')
		self.b_search.clicked.connect(self.load) # PySide OK

		toolbar = QtGui.QHBoxLayout()
		self.enable_limit_dates = QtGui.QCheckBox(' Show Events after ')
		self.enable_limit_dates.clicked.connect(self.setDateLimit)
		toolbar.addWidget(self.enable_limit_dates)
		toolbar.addWidget(self.f_date)
		toolbar.addWidget(QtGui.QLabel('  '))
		toolbar.addWidget(self.f_length)
		toolbar.addWidget(self.f_cut)
		toolbar.addWidget(self.f_edit)
		toolbar.addWidget(self.f_audio)
		toolbar.addWidget(QtGui.QLabel('  '))
		toolbar.addWidget(QtGui.QLabel(' Search Description: '))
		toolbar.addWidget(self.f_text)
		toolbar.addWidget(QtGui.QLabel('  '))
		toolbar.addWidget(self.b_search)
		self._layout.addLayout(toolbar)

		lay2 = QtGui.QHBoxLayout()
		lay2.addWidget(QtGui.QLabel('Sql Query:  '))
		self.f_sql = QtGui.QLineEdit()
		self.f_sql.setStyleSheet('color:grey')
		self.sql_button = QtGui.QPushButton('Execute')
		self.sql_button.clicked.connect(self.execute_query)
		lay2.addWidget(self.f_sql)
		lay2.addWidget(self.sql_button)

		self._add_grid()
		self._layout.addWidget(self.grid.gridView)
		self._layout.addLayout(lay2)


	def load(self, task_id=None):
		self.setCursor(Qt.BusyCursor)

		date = self.f_date.date().toPyDate()
		text = self.f_text.text().replace('*','%')

		cut   = ['', "'cut_in','cut_out',"][self.f_cut.isChecked()]
		edit  = ['', "'edit_in','edit_out',"][self.f_edit.isChecked()]
		audio = ['', "'audio','audio_offset',"][self.f_audio.isChecked()]
		length= ['', "'cut_duration',"][self.f_audio.isChecked()]

		if not any([cut, edit, audio, length]):
			self.f_length.setChecked(True)
			length = "'cut_duration'"

		if text:
			text = " AND description LIKE '%"+text+"%'"
		projectname=''
		if self.projectname:
			projectname = " AND projectname = '"+self.projectname+"'"
		if length:
			lengthhh = ('\nAND NOT (old_value<-1 OR new_value<-1)'
			            ' AND NOT (old_value>9999 OR new_value>9999) ')
		else:
			lengthhh = ''
		query = (
		    "SELECT * FROM `eventlog` WHERE entity_type='Shot'"
		    "\nAND attribute_name IN ({cut}{edit}{audio}{length})"
		    "\nAND old_value IS NOT NULL"
		    "\n{text}{projectname}{lengthhh}"
		    "\nORDER BY id DESC").format(**locals())
		print(query)
		query = query.replace(',)', ')')
		self.setQueryText(query.replace('\n', ' '))
		self.execute_query(query)


def show_history(what, appi, standalone=True, projectname=''):
	if isinstance(appi, bool):
		raise TypeError('appi')

	if standalone and appi is None:
		import qshot.core
		appi = qshot.core.Application(id_2018=[qshot.__id2__,'History-%s' % what])

	if standalone:
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	window = QtGui.QMainWindow()
	window.setWindowIcon(qicons.icons.history.QIcon)
	appi.window = window

	if what.lower()=='task':
		gui = TaskHistory(window, appi, projectname=projectname)
		window.setWindowTitle('%s Task History' % projectname.capitalize())
	elif what.lower()=='eventlog':
		gui = EventLog(None, appi, projectname=projectname)
		window.setWindowTitle('%s EventLog' % projectname.capitalize())
	else:
		gui = EditorialHistory(window, appi, projectname=projectname)
		window.setWindowTitle('%s Editorial History' % projectname.capitalize())
	window.setCentralWidget(gui)

	window.resize(800, 1000)
	window.move(400, 100)

	if standalone:
		appi.gui.apply_dark_scheme()
	window.show()

	QtGui.QApplication.processEvents()
	gui.load()

	if standalone:
		sys.exit(qapp.exec_())
	else:
		return window, gui


def showEntityHistoryDialog(parent, entity_type, entity_id, standalone=False, column=''):
	"""Show history for specific entity or entity column when right clicking cell in QGrid"""
	import qshot.qgrid.controller as qgrid_controller

	app = qshot.core.get_app_from_parent(parent)
	if standalone:
		qapp = QtGui.QApplication([])

	columns = []
	column_widths = {'attribute_name': 106,
	                 'created_at': 130,
	                 'description': 493,
	                 'entity_name': 82,
	                 'entity_type': 67,
	                 'event_type': 71,
	                 'id': 50,
	                 'new_value': 100,
	                 'old_value': 100,
	                 'projectname': 56,
	                 'user': 50}
	for code, typ, hid in [
	    #('id', 'int', True),
	    ('id', 'int', True),
	    ('created_at', 'str', False),
	    ('description', 'str', False),
	    ('event_type', 'str', True),
	    ('user', 'str', False),
	    #('entity_type', 'str', True),
	    #('entity_name', 'str', True),
	    ('attribute_name', 'str', False),
	    ('old_value', 'str', False),
	    ('new_value', 'str', False),
	    ]:
		columns.append({
		    'code': code,
		    'nicename': ' '.join([x.capitalize() for x in code.split('_')]),
		    'name': ' '.join([x.capitalize() for x in code.split('_')]),
		    'datatype': typ,
		    'hidden': hid,
			'html': code=='description',
		    'width': column_widths.get(code, 50)
		})

# FixMe: Show history for custom columns
##	assert c.CUSTOM_COLUMNS # ide helper
##	if column and column in entity.get(qshot.constants.properties, {}):
##		from qshot.api import ColumnSchemaCache
##		custcols = schema_cache = ColumnSchemaCache.get(entity['entity_type'],
##		                                                entity['project'],
##		                                                return_dict=True)
##		custcols = dict((k.split('/')[-1], v) for k,v in custcols.items())
##	else:
##		custcols = None
	column_clause = (" AND attribute_name='%s'" % column) if column else ''
	query = ("SELECT id, user, created_at, event_type, entity_type, entity_name, "
	         "attribute_name, old_value, new_value FROM eventlog "
	         "\nWHERE entity_type='%s' AND entity_id=%s %s "
	         "\nAND attribute_name NOT IN ('_thumbnail','_thumbnail2', '_metadata') " # ok
	         "\nORDER BY ID desc") % (entity_type, entity_id, column_clause)
	data = api.execute_query(query)

	for d in data:
		d['created_at'] = str(d['created_at'])
		for k in ('old_value','new_value'):
			if d[k] in ("''", ''):
				d[k] = 'None'
			elif d[k]:
				if d[k][0] =="'":
					d[k] = d[k][1:]
				if d[k][-1] =="'":
					d[k] = d[k][:-1]
		if d['event_type'] == 'update':
			d['description'] = (u"{green}{user}{f} changed {green}{attribute_name}{f}"
								 " on {entity_type} {pink}'{entity_name}'{f}"
								 " from {yellow}{old_value}{f} to {yellow}{new_value}{f}"
								 ).format(yellow = '<font color=lightgreen>',
										  pink = '<font color=orange>',
										  green = '<font color=yellow>',
										  f = '</font>', **d)
		elif d['event_type'] == 'create':
			d['description'] =  (u"{username} created"
								  " {entity_type} '{entity_name}'") % locals()

	mainWindow = parent.topLevelWidget()

	class HistoryWindow(QtGui.QMainWindow):
		def event(self, event):
			if event.type() == QtCore.QEvent.KeyPress \
			   and event.key() == QtCore.Qt.Key_Escape:
				self.close()
				return False
			else:
				return super(HistoryWindow, self).event(event)
	histWindow = HistoryWindow(mainWindow)

	grid = qgrid.controller.Controller(histWindow,
	                                   APPX=app,
	                                   lazy = False,
	                                   objectName2018 = 'qshot_eventlog3',
	                                   #app_id = ['qshot', 'eventlog2'],
	                                   columnConfig = columns,
	                                   data = data)
	histWindow.setCentralWidget(grid.VIEW)

	import weakref
	ref = weakref.proxy(histWindow)
	if not hasattr(mainWindow, '_dialogs'):
		mainWindow._dialogs = {qshot.constants.DLG_TASKHISTORY:[]}
	mainWindow._dialogs[qshot.constants.DLG_TASKHISTORY].append(ref)

	histWindow.resize(1200, 400)
	histWindow.setWindowTitle('Task History')
	histWindow.show()

	if standalone:
		qapp.exec_()


##if __name__=='__main__':
##	#import qshot.core
##	qapp = QtGui.QApplication([])
##	#appi = qshot.core.Application(application_id=['qshot','EventLog'])
##	#appi.gui.apply_dark_scheme()
##	#gui = EventLog(None, appi, projectname='kutoppen')
##	#gui.show()
##	#qapp.exec_()
##
##	window, gui = show_history('Task', appi, standalone=False, projectname='kutoppen')
##	qapp.exec_()
##	window, gui = show_history('EventLog', appi, standalone=False, projectname='kutoppen')
##	qapp.exec_()
##	window, gui = show_history('Editorial', appi, standalone=True, projectname='kutoppen')

if __name__=='__main__':
	what, projectname = sys.argv[1:]
	show_history(what, None, True, projectname)