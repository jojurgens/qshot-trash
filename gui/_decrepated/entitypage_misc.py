import time, datetime

from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

from qshot.lib.qpath import Path
import qshot.qt.qthelpers as hlp
import qshot.config as CONFIG
import qshot.loggers as loggers
if CONFIG.reload_scripts: reload(hlp)

import qshot.qt.icons as qicons
import qshot.qgrid.controller

import qshot.shotlist
import qshot.gui.threads as threads
import qshot.config as CONFIG
import qshot.gui.columnconfig as columnconfig
import qshot.gui.toolbar as toolbar
import qshot.qgrid.data as data

THUMBNAIL_THREAD = True
IMSEQ_THREAD = True
THUMBNAIL_REFRESH_THREAD = False
THREAD_TEST = False
SHOTGUN_THREAD = True

from qshot.gui.pages.entity_page import EntityPage

# ------------------------------------------------------------------------------


class RenderPage(EntityPage):
	type = 'Render'
	icon = ''#qicons.shotgun.Sequence

	__logname = 'qgui.entitypage_misc.RenderPage'
	__debug = loggers.register_logger(__logname).debug
	__critical = loggers.register_logger(__logname).critical

	_column_config = columnconfig.RenderColumns()
	_defaults = {
	    'datasource': 'qube'
	}

	def __init__(self, parent, app_id, datasource='', *args, **kwargs):
		self.__critical('%s.__init__()' % self.__class__.__name__)

		super(RenderPage, self).__init__(parent, app_id=app_id, columnConfig=self._column_config.columns, **kwargs)
		#self._after_build
		#self.build()
		#self.load('__init__')

	def build(self):
		self.__critical('BUILD %sPage' % self.type)

		self._add_view()
		self.filter_gui = RenderFilters(self.widget)

		self.layout = QtGui.QHBoxLayout(self.widget)
		self.layout.setMargin(CONFIG.gui.view_margin)

		self.gui = self.CONTROLLER.views.setupLayout(self.widget)
		label = QtGui.QLabel('This is just a test with no functionality. Sorry')
		label.setStyleSheet("font: 12pt \"MS Shell Dlg 2\";")
		self.layout.addWidget(self.filter_gui)

		layout = QtGui.QVBoxLayout(self.widget)
		layout.addWidget(label)
		layout.addLayout(self.gui)
		self.layout.addLayout(layout)

		QtGui.QApplication.processEvents()

		#self.widget.setCursor(Qt.BusyCursor)
		self.load('_after_build')


	def load(self, _caller, clear=False, maintain_selection=True):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))

		self._before_load(clear=clear, maintain_selection=maintain_selection)

		import datetime as dt
		import apps.qube.query
		import qshot.lib.helpers as h
		from apps.qube.utils import time2datetime, get_projectname, get_rendertype, get_shotname, get_versionname, get_seqname

		#import query
		days = 1
		qube_jobs = apps.qube.query.jobinfo(submittedAfter = dt.date.today() - dt.timedelta(days=days))
		for job in qube_jobs:
			times = time2datetime(job)
			job.update(times)
			job.update(job['cpustally'])
			job.update({
			    'timetotal': h.time_pretty(job['timetotal'], shortnames=True),
			    'project': get_projectname(job),
			    'type': get_rendertype(job),
			    'shot': get_shotname(job),
			    'seq': get_seqname(job),
			    'version': get_versionname(job)
			})
		qube_jobs = sorted(qube_jobs, key=lambda x: x['id'])
		qube_jobs.reverse()
		ids = [j['id'] for j in qube_jobs]
		self.widget.data_loaded.emit([qube_jobs])


class MiscPage(EntityPage):
	SQL = True
	order_by = 'code'

	__logname = 'qgui.entitypage_misc.MiscPage'
	__debug = loggers.register_logger(__logname).debug
	__critical = loggers.register_logger(__logname).debug

	def _after_build(self): # signal? no, class pref
		self.__debug('')
		self.load('_after_build')
		#self.widget.set_window_title.emit(self.get_info())

		def piss(*x):
			self.shotgun_sync()
		if hasattr(self.toolBar, 'shotgun_sync'):
			self.toolBar.shotgun_sync.connect(self.shotgun_sync)
		if hasattr(self.toolBar, 'refresh_page'):
			self.toolBar.refresh_page.connect(
				lambda x: self.load('self.toolBar.refresh_page'))

	#def _after_page_selected(self):
	#	self.widget.set_window_title.emit(self.get_info))

	def _set_toolbar(self):
		self.__debug('')
		tb = self.toolBar = toolbar.MiscToolbar(None, self.type)
		tb.button_create_entity.hide()

		tb.field_show_active.blockSignals(True)
		tb.field_show_active.setChecked(True)
		tb.field_show_active.blockSignals(False)

		return tb

	def show_create_entity_dialog(self, *x):
		self.__debug('')
		import qshot.gui.create_entities as cr
		reload(cr)
		dialog = cr.show_dialog(self.widget, self.type)

		dialog.after_save.connect(self._on_saved)
		dialog.shotgun_submit_done.connect(
		    lambda: self.load('shotgun_submit_done', clear=False))

	def _on_saved(self, entities):
		self.__debug('')
		# todo: better sql error handling

		try:
			self.load('on_save', clear=False,
			          select_rows = [e['id'] for e in entities_data])
		except:
			try:
				entities_data = self.sql_extract(entities,
					                          show_error=False, raise_hell=True)

				self.load('on_save', clear=False,
					      select_rows = [e['id'] for e in entities_data])
			except:
				self.widget.database_error.emit([err])


	def sql_extract(self, entities, show_error=True, raise_hell=False):
		self.__debug('')
		# todo: better sql error handling

		#if 'dictionary changed size during iteration' in str(err)

		# sqlalchemy.exc.InvalidRequestError: This Session's transaction has been
		# rolled back by a nested rollback() call. To begin a new transaction,
		# issue Session.rollback() first.

		try:
			data = [ent.extract() for ent in entities]
		except Exception as err:
			print 'sql_extract():', err
			time.sleep(1)
			try:
				data = [ent.extract() for ent in entities]
			except Exception as err:
				if show_error:
					self.widget.database_error.emit([err])
				if raise_hell:
					raise err
		return data


	def load(self, _caller='', clear=True, maintain_selection=True, select_rows=None):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))

		# This method does not call super
		self._before_load(clear=clear,
		                  maintain_selection=maintain_selection,
		                  select_rows=select_rows)

		from qshot.sql2.model import CLASSES
		sql_class = CLASSES[self.type]

		#self.session.commit()
		query = sql_class.query()

		if self.toolBar.field_show_active.isChecked():
			if self.type=='User':
				query = query.filter(sql_class.working == True)
			else:
				query = query.filter(sql_class.status == 'active')

		entities = self._do_query(query)

		data = [ent.extract() for ent in entities]

		self._on_data_loaded(data)


	def _do_query(self, query):
		self.__debug('')
		try:
			result = query.all()
		except Exception as err:
			# File "C:\Python26\Lib\site-packages\sqlalchemy\orm\session.py", line 217, in _assert_is_active
			# sqlalchemy.exc.InvalidRequestError: This Session's transaction has been
			# rolled back by a nested rollback() call. To begin a new transaction,
			# issue Session.rollback() first.

			#StatementError('This Connection is closed (original cause: ResourceClosedError: This Connection is closed)',)

			#AttributeError("'Connection' object has no attribute '_Connection__connection'",)

			# InvalidRequestError('This transaction is inactive',)

			# has gone away -- rollback

			if 'issue Session.rollback()' in str(err):
				if 'jj' in __file__:
					self.widget.database_error.emit(err)
				query.session.rollback()
				try:
					result = query.all()
				except Exception as err:
					self.widget.database_error.emit(err)
			else:
				self.widget.database_error.emit([err])

		return result


	def sql_query(self, sql_class):
		self.__debug('')
		return self.session.query(sql_class).order_by(sql_class.code)


	def shotgun_sync(self, *x):
		self.__debug('')
		self.widget.setCursor(Qt.BusyCursor)
		import qshot.sql2.util.sg_sync as sg_sync
		reload(sg_sync)
		if self.type=='User':
			result = sg_sync.sync_users()
		else:
			result = sg_sync.sync_projects()

		if result:
			self.load('shotgun_sync', select_rows=[e.id for e in result])

		QtGui.QMessageBox.information(self.widget, 'Shotgun Sync',
		                              'Updated %i users.' % len(result),
		                              QtGui.QMessageBox.Ok)

		self.widget.setCursor(Qt.ArrowCursor)



class UserPage(MiscPage):
	type = 'User'
	_column_config = columnconfig.UserColumns()

	__logname = 'qgui.entitypage_misc.UserPage'
	__debug = loggers.register_logger(__logname).debug
	__critical = loggers.register_logger(__logname).debug

	def _set_toolbar(self):
		self.__debug('')
		#tb = self.toolBar = toolbar.MiscToolbar(None, 'User')
		tb = super(UserPage, self)._set_toolbar()
		tb.button_create_entity.setVisible(True)
		tb.show_create_entity_dialog.connect(self.show_create_entity_dialog)
		return tb

	def _on_data_loaded(self, data):
		self.__critical('%s._on_data_loaded() - %s entities' % (self.__class__.__name__, len(data)))
		for d in data:
			d['projects'] = ', '.join([p['name'] for p in d['projects']])
		super(UserPage, self)._on_data_loaded(data)


	#def query(self, sql_class):
	#	self.session.query(sql_class).order_by(sql_class.first_name, sql_class.last_name)


class ProjectPage(MiscPage):
	type = 'Project'
	_column_config = columnconfig.ProjectColumns()

	def load(self, *args, **kwargs):
		# this has no view, man
		pass


class RenderFilters(QtGui.QFrame):
	filters_changed = QtCore.pyqtSignal(dict)

	def __init__(self, parent):
		super(RenderFilters, self).__init__(parent)
		from qshot.gui.ui.filters_render_ui import Ui_Frame
		self.gui = Ui_Frame()
		self.gui.setupUi(self)
		self._init_slots()
		self.get_filters()

	def _init_slots(self):
		for widget in self.get_fields().values():
			if isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged.connect(self.on_filters_changed)
			elif isinstance(widget, QtGui.QSpinBox):
				widget.valueChanged.connect(self.on_filters_changed)
			else:
				widget.clicked[bool].connect(self.on_filters_changed)

	def on_filters_changed(self, *x):
		filters = self.get_filters()
		self.filters_changed.emit(filters)

	def get_fields(self):
		fields = {}
		for fieldname in [k for k in dir(self.gui) if k.startswith('field')]:
			fields[fieldname] = getattr(self.gui, fieldname)
		return fields

	def get_filters(self):
		filters = {}
		fields = self.get_fields()
		from qshot.qt.qthelpers import getValue
		for name, widget in fields.items():
			filters[name.replace('field_', '')] = getValue(widget)

		filters['type_all']    = all([    v for k, v in filters.items() if k.startswith('type')])
		filters['type_none']   = all([not v for k, v in filters.items() if k.startswith('type')])
		filters['status_all']  = all([    v for k, v in filters.items() if k.startswith('status')])
		filters['status_none'] = all([not v for k, v in filters.items() if k.startswith('status')])

		import pprint
		print pprint.pformat(filters)
		return filters