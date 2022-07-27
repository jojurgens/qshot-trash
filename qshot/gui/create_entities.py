from __future__ import print_function
from __future__ import absolute_import
import six

import os, sys, time
import datetime as dt
from qshot.qsix import unicode
from qshot.qsix import range2
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot import loggers
import qshot.config.naming as qname
from qshot.config import default_projects
from qshot import api

from qshot.qt import QtCore, QtGui
from qshot.qt.QtCore import Qt
import qshot.qt.qthelpers as qth
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.icons2 as qicons
import qshot.sql.model as m

import qshot.lib.helpers as h
import qshot.ui.create.create_user_ui  as create_user_ui
import qshot.ui.create.create_task_ui  as create_task_ui
import qshot.ui.create.create_thing_ui as create_thing_ui
import qshot.ui.create.create_shots_ui as create_shots_ui
import qshot.ui.create.create_columnschema_ui as create_columnschema_ui
import qshot.qt.window as qtwindow


class CreateEntity(qtwindow.MainWindow):
	before_save = QtCore.pyqtSignal()
	after_save = QtCore.pyqtSignal(list)
	_log = loggers.getLogger(__name__+'.CreateEntity')

	def __init__(self, parent, APPX, project=None, standalone=False,
	             entityData=None, closeWhenDone=False):
		if APPX:
			self.appx = qshot.core.connect_to_app2(self, APPX, self.__class__.__name__)
		else:
			# Not sure if we do need app here - but leave it as is for the time being
			self.appx = None

		# FixMe: Don't store SqlA record here, as the session may be replaced so
		# that the instance becomes invalid. Only fixing this on CreateAssset
		# untilk there's time for testing it properly
		self.project = api.resolve('Project', project) if project else None
		self._entityData = entityData
		self._closeWhenDone = closeWhenDone
		self._app_id = ('qScripts','Create%s_%s' \
		                % (self.entity_type, qshot.__version__))
		self.popup = None
		super(CreateEntity, self).__init__(parent)

	def get_config(self, code):
		import qshot.api.config as config
		self._dbconfig = config.Config2()
		return self._dbconfig.get(code)

	def setupUi(self, parent=None):
		self._log.debug('execute ui file')
		self.DICT = self.__dict__
		self.gui = self.ui_file.Ui_MainWindow()
		self.gui.setupUi(self)
		if hasattr(self.gui, 'testButton'):
			self.gui.testButton.setVisible(qshot.DEBUGMODE)

	def insertProjectMenu(self, project, layout, index):
		w = self.gui.f_project = qshot.gui.widgets.projectmenu.ProjectMenuButton(self)
		layout.insertWidget(index, w)
		if project:
			w.setProject(project['code'])
			w.setText(project.get('name', project['code']))

	def _setupSignals(self):
		if hasattr(self.gui, 'saveButton'):
			self.gui.saveButton.clicked.connect(lambda *x: self.saveEntities())
		else:
			self.gui.buttonBox.accepted.connect(self.saveEntities)

		if hasattr(self.gui, 'clearButton'):
			self.gui.clearButton.clicked[bool].connect(self.clear)
		if hasattr(self.gui, 'testButton'):
			self.gui.testButton.clicked[bool].connect(self.test)

		hotkey_actions = [
		    ('Ctrl+S', lambda *x: self.saveEntities()),
		    ('Ctrl+Backspace', lambda *x: self.clear()),
		    ('Escape', lambda *x: self.close()),
		]

		# hotkey actions
		for hotkey, callback in hotkey_actions:
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			self.addAction(action)

	def getFields(self):
		fields = {}
		for k, v in vars(self.gui).items():
			if k.startswith('field'):
				fields[k.replace('field_','')] = v
			elif k.startswith('f_'):
				fields[k.replace('f_','')] = v
		return fields

	def getValues(self):
		values = {}
		for k, widget in self.getFields().items():
			if hasattr(widget, 'getValue'):
				values[k] = widget.getValue()
			else:
				values[k] = qth.getValue(widget)
		return values

	def validate(self, showWarning=True):
		ok = True
		values = self.getValues()
		for k in self.required:
			label = self.gui.__dict__.get('label_'+k, self.gui.__dict__.get('l_'+k))
			if not values[k]:
				label.setStyleSheet('color:red')
				ok = False
			else:
				label.setStyleSheet('')
		if not ok and showWarning:
			QtGui.QMessageBox.warning(self, 'Incomplete Data', 'Missing required values')
		return ok

	def clear(self, *x):
		for name, widget in self.gui.__dict__.items():
			if isinstance(widget, QtGui.QLineEdit):
				qth.setValue2(widget, '')
			if isinstance(widget, QtGui.QComboBox):
				qth.setComboValue(widget, 0, True)
			if isinstance(widget, projectmenu.ProjectMenuButton2):
				widget.clearProject()

	def test(self):
		from random import randint
		for lineEdit in self.findChildren(QtGui.QLineEdit):
				self.setValue(lineEdit, h.str_random())
		self.setValue(self.gui.field_firstname, 'TEST')
		self.setValue(self.gui.field_email, h.str_random(4,8,True, '', '@qvisten.no'))
		self.setValue(self.gui.field_email_private, h.str_random(5,8,True, '', '@gmail.com'))
		self.setValue(self.gui.field_phone, randint(90000000, 99999999))
		self.saveEntities()

	def _test_sql_connection(self):
		class SqlTestThread(QtCore.QThread):
			sql_connection_error = QtCore.pyqtSignal(str)

			def run(self):
				try:
					api.execute_query('SHOW PROCESSLIST')
				except Exception as err:
					err = '%s: %s' % (err.__class__.__name__, err)
					self.sql_connection_error.emit(
							        ('Could not connect to the database.\n'
					                 'Cannot create new entities.\n\n'
							         'The error message was:\n' + err))

		def on_sql_fail(message):
			self.showError('Database error', message)
			self.show()
			self.gui.centralwidget.setDisabled(True)

		thread = SqlTestThread()
		thread.sql_connection_error.connect(on_sql_fail)
		thread.run()

	def showMessage(self, title, message):
		self._log.debug('')
		QtGui.QMessageBox.information(self.gui.centralwidget,
		                              unicode(title),  unicode(message),
		                              QtGui.QMessageBox.Ok)

	def showError(self, title, message):
		#self._log.debug('')
		QtGui.QMessageBox.critical(self.gui.centralwidget,
		                           title,  message,
		                           QtGui.QMessageBox.Ok)

	def showQuestion(self, title, message):
		reply = QtGui.QMessageBox.question(self.gui.centralwidget,
		                                   unicode(title),  unicode(message),
		                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                   QtGui.QMessageBox.No)

		return reply==QtGui.QMessageBox.Yes

	def _beforeSave(self):
		self.setCursor(Qt.BusyCursor)
		self.gui.saveButton.setDisabled(True)
		self.before_save.emit()
		return self.getValues()

	def _afterSave(self, entities, showMessage=True):
		if not isinstance(entities, (list,tuple)):
			entities = [entities]
		if entities:
			if hasattr(self.gui, 'db_id'):
				self.gui.db_id.setText(
					'Database id: '+', '.join([str(e.id) for e in entities]))

			self.after_save.emit(entities)

			typ = self.entity_type + 's' if len(entities) > 1 else self.entity_type
			typ = self.entity_type + 's'
			text = u'Created {0}: {1}'.format(
				typ, ', '.join([x['code'] for x in entities]))

		if self._closeWhenDone:
			self.close()
		else:
			if showMessage:
				self.showMessage('Created '+typ, text)
			self._restoreAfterSave()

	def _restoreAfterSave(self):
		self.setCursor(Qt.ArrowCursor)
		self.gui.saveButton.setDisabled(False)

	def saveEntities(self, **kwargs):
		raise Exception("The 'saveEntities' method must be implemented in the entity subclass")

	def showInfoPopup(self, message, timeout=1000):
		if timeout<100:
			print('timeout is in microseconds')
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		if not self.popup:
			self.popup = PopupMessageWidget(self)
		self.popup.showMessage(message, timeout=timeout)
		self.popup.show()
		QtGui.QApplication.processEvents() # ok
		return self.popup


class CreateTask(CreateEntity):
	entity_type = 'Task'
	ui_file = create_task_ui

	def __init__(self, parent, APPX, project=None, standalone=False):
		super(CreateTask, self).__init__(parent, APPX, project, standalone)
		self.resize(247, 287)

		self.gui.f_due_date.setDate(QtCore.QDate(dt.datetime.now()))
		self.gui.f_code.setFocus()
		self.gui.f_artist.setup()
		self.gui.f_artist.setStyleSheet ("text-align: left");

	def resizeEvent(self, event):
		super(CreateTask, self).resizeEvent(event)
		print(self.width(), self.height())

	def getValues(self):
		values = super(CreateTask, self).getValues()
		values['project'] = self.gui.f_project.currentText()
		if not self.gui.enable_due_date.isChecked():
			del(values['due_date'])
		else:
			values['due_date'] = values['due_date'].toPyDate()
		if values['bid_days'] == 0.0:
			del(values['bid_days'])
		values['step'] = values['step'].lower()
		return values

	def saveEntities(self):
		values = self._beforeSave()

		note = values.pop('note')
		if not values['code']:
			QtGui.QMessageBox.warning(self, 'Error',
			                          'Task Name is empty',
			                          QtGui.QMessageBox.Ok)
			self._restoreAfterSave()
			return
		try:
			entity = api._create_task(entity          = None,
									  #step            = '',
									  status          = 'wtg',
									  pipeline_task   = False,
									  custom_task     = True,
									  link_type       = 'stupid_tasknote_hack',
									  **values)
			if note:
				note = api._create_note(subject = entity.code,
										content = note,
										tasks   = [entity],
										author  = qshot.LoggedInUser.user['shortname'],
										type    = 'sticky',
										step    = values['step'])
				self.showInfoPopup('Task and Note saved')
			else:
				self.showInfoPopup('Task saved')
		except Exception as err:
			self.showError(err.__class__.__name__, err.message)
			self._restoreAfterSave()
			six.reraise(*sys.exc_info())

		self.gui.f_code.setPlainText('')
		self.gui.f_note.setPlainText('')
		self.gui.f_code.setFocus()
		self._afterSave(entity)


class CreateConfig(CreateEntity):
	entity_type = 'Config'

	def saveEntities(self, **kwargs):
		import qshot.api.config as api_config
		entity = api_config.Config2().add(**kwargs)
		return [entity]


class CreateColumnSchema(CreateEntity):
	entity_type = 'ColumnSchema'
	ui_file = create_columnschema_ui
	required = ['code', 'datatype', 'link_type', 'name', 'project']

	def __init__(self, parent, APPX, project=None, standalone=False,
	             entityData=None, closeWhenDone=False, showRestartMessage=True):
		super(CreateColumnSchema, self).__init__(parent, APPX, project,
		                                         standalone, entityData, closeWhenDone)
		self._showRestartMessage = showRestartMessage

	def setupUi(self, parent=None):
		super(CreateColumnSchema, self).setupUi(parent)
		self.gui.f_name.textChanged.connect(self._nameEdited)
		self.gui.f_code.textEdited.connect(
		    lambda *x: setattr(self.gui.f_code, 'EDITED', True))
		self.gui.f_code.EDITED = False

		self.gui.f_link_type.addItem('')
		for typ in qshot.sql.model._HAS_CUSTOM_COLUMNS:
			self.gui.f_link_type.addItem(typ)

		self.gui.f_project.setProject(self.project)
		qth.setValue(self.gui.f_link_type,
		             self._entityData.get('link_type', 'Shot'))
		self.refreshGui()
		if qshot.DEBUGMODE:
			from qshot.lib.qdebug.widgets import build_reload_button
			build_reload_button(self, parentLayout=self.gui.horizontalLayout_5)

	def _setupSignals(self):
		super(CreateColumnSchema, self)._setupSignals()
		self.gui.f_datatype.currentIndexChanged.connect(self.refreshGui)
		self.gui.f_link_type.currentIndexChanged.connect(self.refreshGui)
		self.gui.editListValuesButton.clicked.connect(self._showListEditor)

	def refreshGui(self):
		dataType = self.dataType()
		for dt in ('str', 'bool', 'int', 'float'):
			label = getattr(self.gui, 'l_default_'+dt)
			widget = getattr(self.gui, 'default_'+dt)
			label.setVisible(dt==dataType)
			widget.setVisible(dt==dataType)

		self.gui.editListValuesButton.setVisible(dataType=='list')
		self.gui.default_list.setVisible(dataType=='list')
		self.gui.f_project.setEnabled(self.gui.f_link_type.currentText()!='Project')

	def _nameEdited(self, text):
		code = h.str_safe(text).lower()
		while code and code[0].isdigit():
			code = code[1:]
		if code==self.gui.f_code.text():
			self.gui.f_code.EDITED = False
		if not self.gui.f_code.EDITED:
			self.gui.f_code.setText(code)

	def dataType(self):
		typ = qth.getComboValue(self.gui.f_datatype)
		if typ=='Asset List':
			return assetlist
		else:
			return typ.split('(')[-1].split(')')[0].lower()

	def _showListEditor(self):
		words = [x.strip()
				 for x in self.gui.default_list.toPlainText().split(',')
				 if x.strip()]
		from qshot.qt.widgets.editDataTable import DataTableDialog
		self.listEdit = DataTableDialog(self, words)
		self.listEdit.show()
		def finshedEditing(x):
			self.gui.default_list.setPlainText(u','.join(x))
			self.listEdit.close()
		self.listEdit.finished.connect(finshedEditing)

	def getValues(self):
		values = super(CreateColumnSchema, self).getValues()
		values['code'] = h.str_safe(values['code'].strip())
		if values['link_type']=='Project':
			assert 'Project' not in values
		values['datatype'] = self.dataType()
		for typ in ('str', 'int', 'float', 'bool', 'list'):
			if self.dataType()==typ:
				values['default_value'] = qth.getValue(getattr(self.gui, 'default_' + typ))
		return values

	def saveEntities(self):
		if not self.validate():
			return
		import qshot.api.custom_columns as custcol
		values = self._beforeSave()
		project = api.resolve_one('Project', values['project'])

		entity = custcol.ColumnSchemaCache.get(values['link_type'], project,
		                                       column_name=values['code'], refresh=True)
		if entity:
			QtGui.QMessageBox.warning(self, 'Column Exists',
			                          "A column named '%s' already exists on this project" % code,
			                          QtGui.QMessageBox.Ok)
			self._restoreAfterSave()
			return

		args = {k: values[k] for k in ('code', 'project', 'name', 'category',
									   'link_type', 'default_value', 'description')}
		args.update({
		    'datatype':        self.dataType(),
		    'default_visible': values['default_visible'] and not values['gui_hidden'],
		    'gui_visible':     not values.pop('gui_hidden'),
		})
		try:
			entity = custcol.get_schema(create_missing=True,
										commit=True, **args)
		except Exception as err:
			QtGui.QMessageBox.critical(self, 'Create Column Error', str(err))
			qshot.lib.qdebug.raise_exception(err)
			self._restoreAfterSave()
			return

		if self._showRestartMessage:
			QtGui.QMessageBox.information(self, 'Created Column',
		                              ("Created %s\n\n"
									   "You might need to restart Qshot in order to make the new column visible") % entity,
		                              QtGui.QMessageBox.Ok)
		self._afterSave(entity, showMessage=not self._showRestartMessage)

	def test(self):
		from random import randint
		for name in ('f_category', 'f_code', 'f_name', 'default_str'):
			getattr(self.gui, name).setText(h.str_random())
		self.gui.f_project.setProject('qshot_test_project')
		if self.gui.f_datatype.currentText()=="List":
			text =','.join([h.str_random() for i in range2(randint(1, 10))])
			self.gui.default_list.setPlainText(text)
		else:
			self.gui.f_link_type.setCurrentIndex(1)
			self.gui.f_datatype.setCurrentIndex(1)
		import pprint
		values = self.getValues()
		values['project'] = values['project'].code
		valuesText = pprint.pformat(values).replace(" u'", " '")
		QtGui.QMessageBox.information(self, 'Data', '<pre>%s</pre>' % valuesText)


class CreateUsers(CreateEntity):
	entity_type = 'User'
	ui_file = create_user_ui
	required = ['firstname', 'lastname', 'shortname', 'email', 'login']

	def saveEntities(self):
		if not self.validate():
			return
		values = self.getValues()
		values.pop('project', None)
		try:
			entity = api.user.create_user(**values)
		except api.user.UniqueNameError as err:
			self.showError('Duplicate name error', unicode(err))
			self._restoreAfterSave()
			return
		except Exception as err:
			self.showError('Database error', repr(err))
			self._restoreAfterSave()
			return
		self._afterSave(entity)


class CreateSequence(CreateEntity):
	entity_type = 'Sequence'
	ui_file = create_thing_ui

	def setupUi(self, parent=None):
		super(CreateSequence, self).setupUi(parent)
		self.gui.label_title.setText('Sequence')

	def saveEntities(self):
		values = self.getValues()
		code = values.pop('code')
		codes = [x.strip() for x in code.split(',')]

		for c in codes:
			if not qname.is_seqname(c):
				reply = QtGui.QMessageBox.question(self,
		                        'Wrong name',
				                ("'%s' does not follow the Qvisten naming conventions.\n"
				                 "Sequences should be named q001.0, q002.0 etc.\n"
				                "Do you want to create it anyway?") % c,
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.No)

				if reply==QtGui.QMessageBox.No:
					return

		existing = m.Sequence.find(m.Sequence.code.in_(codes),
		                           m.Sequence.project==self.project)
		if len(existing)==1:
			self.showError('Duplicate name error', "A sequence named '%s' already exists"%existing[0].code)
			return False
		elif existing:
			err1 = ', '.join(["'%s'"%e.code for e in existing[:-1]])
			self.showError('Duplicate name error',
			               "Sequences named %s and '%s' already exist"\
			               % (err1, existing[-1].code))
			return

		entities = []
		values.pop('project', None)
		for c in codes:
			entities.append(
			    api.sequence.create_sequence(project = self.project,
			                                 code = c,
			                                 assert_unique = False,
			                                 return_type = 'entity',
			                                 commit = True,
			                                 **values))

		self._afterSave(entities)


class CreateShots(CreateEntity):
	entity_type = 'Shot'
	ui_file = create_shots_ui
	def __init__(self, parent, APPX, project, sequence, closeWhenDone=False):
		super(CreateShots, self).__init__(parent, APPX, project, closeWhenDone=closeWhenDone)

		self.sequence = api.resolve('Sequence', sequence, self.project,
		                            joinedload=['shots'])
		self.shots = self.sequence.shots
		self.shots_by_name = dict((s.code,s) for s in self.sequence.shots)
		self._fill_shot_combo()
		#self.resize(370,250)

		self.gui.f_add_num_shots.valueChanged.connect(self.update)
		self.gui.f_insert_after.currentIndexChanged.connect(self.update)
		self.gui.l_insert_after.hide()
		self.gui.f_insert_after.hide()
		self.gui.l_warning.hide()

	def _fill_shot_combo(self):
		combo = self.gui.f_insert_after
		combo.clear()
		combo.addItem('')
		for s in sorted(self.shots_by_name.keys()):
			combo.addItem(s)

	def update(self, *x):
		self.get_next_shotnumber()
		add    = self.gui.f_add_num_shots.value()
		insert_after = self.gui.f_insert_after.currentText()
		#insert = self.gui.f_insert_num_shots.value()
		setText = self.gui.f_preview.setPlainText

		if not add:
			setText('')

		self.gui.l_info.setVisible(insert_after=='')
		self.gui.l_warning.setVisible(insert_after!='')

		new_names = []

		next_num = self.get_next_shotnumber()
		for i in range2(next_num, next_num+add):
			new_names.append(self.shotname(i))

		setText('\n'.join(new_names))

	def get_next_shotnumber(self, insert_after=None):
		return api.shot.get_next_shotnumber(self.shots)

	def shotname(self, num):
		return '%s_s%03d.0' % (self.sequence.code, num)

	def saveEntities(self):
		shotnames = self.gui.f_preview.toPlainText().split('\n')

		exist, wrong_names = [], []
		for s in shotnames:
			if not qname.is_shotname(s):
				wrong_names.append(s)
			if s in self.shots_by_name:
				exist.append(s)


			#reply = QtGui.QMessageBox.question(self,
			#                'Wrong name',
			#                ("'%s' does not follow the Qvisten naming conventions.\n"
			#                 "Sequences should be named q001.0, q002.0 etc.\n"
			#                "Do you want to create it anyway?") % c,
			#                QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			#                QtGui.QMessageBox.No)
			#
			#if reply==QtGui.QMessageBox.No:
			#	return


		if len(wrong_names)>1:
			message = "%i shots have names that don't follow Qvisten's naming conventions:<br><b>%s</b>"\
			    % (len(wrong_names), ', '.join(wrong_names))
		elif wrong_names:
			message = 'The name <b>%s</b> does not follow Qvisten naming conventions' % wrong_names[0]
		if wrong_names:
			#QtGui.QMessageBox.critical(self, 'Error', message,
			#                           QtGui.QMessageBox.Ok)
			message += '\nDo you want to create them anyway?'
			reply = QtGui.QMessageBox.question(self, 'Wrong name', message,
							QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
							QtGui.QMessageBox.Yes)

			if reply==QtGui.QMessageBox.No:
				return

		if len(exist)>1:
			message = "%i shots already exist:<br><b>%s</b>"\
			    % (len(exist), ', '.join(exist))
		elif exist:
			message = 'The shot <b>%s</b> already exists' % exist[0]
		if exist:
			QtGui.QMessageBox.critical(self, 'Error', message,
			                           QtGui.QMessageBox.Ok)
			return

		self._do_save(shotnames)
		if self._closeWhenDone:
			self.close()

	def _do_save(self, shotnames):
		self.setCursor(Qt.BusyCursor)
		self.gui.saveButton.setDisabled(True)
		self.before_save.emit()

		new_shots = []
		for s in shotnames:
			s = m.Shot(s, project=self.project, sequence=self.sequence)
			s.add_to_session()
			new_shots.append(s)
		m.Shot.commit()

		if new_shots:
			self.after_save.emit(new_shots)

		self.setCursor(Qt.ArrowCursor)
		self.gui.saveButton.setDisabled(False)

		if len(new_shots)>1:
			message = 'Created %i shots' % len(new_shots)
		else:
			message = 'Created shot'

		QtGui.QMessageBox.information(self, 'Happy', message,
		                              QtGui.QMessageBox.Ok)
		print(new_shots)


def show_dialog(parent, APPX, entity_type, project=None, sequence=None,
                entityData=None):
	if project==default_projects['NO_PROJECT']['code']:
		project = None
	if entity_type == 'User':
		dialog = CreateUsers(parent, APPX)
		dialog.show()
	if entity_type == 'Task':
		dialog = CreateTask(parent, APPX, project)
		dialog.show()
	if entity_type == 'Asset':
		from qshot.gui.create_asset import CreateAsset
		dialog = CreateAsset(parent, APPX, project)
		dialog.show()
	if entity_type == 'ColumnSchema':
		dialog = CreateColumnSchema(parent, APPX, project, entityData=entityData,
		                            closeWhenDone=True, showRestartMessage=True)
		dialog.show()
	if entity_type == 'Sequence':
		dialog = CreateSequence(parent, APPX, project)
		dialog.show()
	if entity_type == 'Shot':
		dialog = CreateShots(parent, APPX, project, sequence)
		dialog.show()
	if entity_type == 'Config':
		dialog = CreateConfig(parent, APPX)
		dialog.show()
	return dialog


class DialogWrapper(QtGui.QDialog):
	_widgetClasses = {
	    'Asset': 'create_asset.CreateAsset',
	    'Shot': CreateShots,
	    'ColumnSchema': CreateColumnSchema,
	    'User': CreateUsers,
	    }
	def __init__(self, parent, app, entity_type='', project='', closeWhenDone=False, **kwargs):
		super(DialogWrapper, self).__init__(parent)
		if entity_type=='Asset':
			from qshot.gui import create_asset
			cls = create_asset.CreateAsset
		elif entity_type in self._widgetClasses:
			cls = self._widgetClasses[entity_type]
		else:
			raise NotImplementedError('no boogie')

		self._window = cls(self, app, project, closeWhenDone=False, **kwargs)
		if closeWhenDone:
			self._window.after_save.connect(lambda *x: self.close())
		lay = QtGui.QVBoxLayout(self)
		lay.addWidget(self._window.centralWidget())
		self.setLayout(lay)


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = DialogWrapper(None, None, 'ColumnSchema',
	                       project='solan2',
						   entityData={'link_type': 'Shot'})
	widget.show()
	app.exec_()

	widget2 = DialogWrapper(None, None, 'User', project='kutoppen2')
	widget2.show()
	app.exec_()