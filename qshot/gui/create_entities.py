# -*- coding: utf-8-*-
import os, sys, time
import datetime as dt
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
import qconfig.naming as qname
from qshot.config import default_projects
from qshot import api

from qshot.qt import QtCore, QtGui
from qshot.qt.QtCore import Qt
import qshot.qt.qthelpers as qth
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.icons2 as qicons
import qshot.sql.model as m

import qshot.lib.helpers as h
import qshot.loggers as logger
import qshot.ui.create.create_user_ui  as create_user_ui
import qshot.ui.create.create_task_ui  as create_task_ui
import qshot.ui.create.create_asset_ui as create_asset_ui
import qshot.ui.create.create_thing_ui as create_thing_ui
import qshot.ui.create.create_shots_ui as create_shots_ui
import qshot.ui.create.create_columnschema_ui as create_columnschema_ui
#import qshot.gui.pages._stuff as stuff
import qshot.qt.window as qtwindow
import qshot.config as CONFIG
from qshot.config import drives
from qshot.lib.qpath import FILETYPES_IMAGE, FILETYPES_3D


##class CreateEntity(stuff.CreateEntity):
##	entity_type = None
##
##	# The Qt Designer file to use
##	ui_file = None
##
##	# The following has been moved to qshot.gui.pages._stuff, to avoid errors
##	# with qshot.lib.refresh:
##	"""
##	before_save = QtCore.pyqtSignal()
##	after_save = QtCore.pyqtSignal(list)
##	shotgun_submit_done = QtCore.pyqtSignal()
##
##	def __new__(cls, parent, project=None, sequence=None, standalone=False, **whatever):
##		# dont remember why we're using __new__
##
##		windowIcon = [qicons.qshot, qicons.maya_logo]['maya' in sys.executable]
##
##		logname = 'qgui.create_entities.Create' + cls.entity_type
##		cls.__debug = qshot.loggers.register_logger(logname).debug
##
##		return qtwindow.MainWindow.__new__(cls)
##	"""

_LOGNAME = qshot.loggers.get_logname(__file__)
class CreateEntity(qtwindow.MainWindow):
	# Avoid qshot.lib.refresh errors
	before_save = QtCore.pyqtSignal()
	after_save = QtCore.pyqtSignal(list)
	shotgun_submit_done = QtCore.pyqtSignal()
	__debug = qshot.loggers.register_logger(_LOGNAME+'.CreateEntity').debug

	def __init__(self, parent, APPX, project=None, standalone=False,
	             entityData=None, closeWhenDone=False):
		if APPX:
			self.appx = qshot.core.connect_to_app2(self, APPX, self.__class__.__name__)
		else:
			# Not sure if we do need app here - buyt leave it as is for the time being
			self.appx = None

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
		self.__debug('execute ui file')
		self.DICT = self.__dict__
		self.gui = self.ui_file.Ui_MainWindow()
		self.gui.setupUi(self)
		if hasattr(self.gui, 'testButton'):
			self.gui.testButton.hide()

	def insertProjectMenu(self, project, layout, index):
		w = self.gui.f_project = qshot.gui.widgets.projectmenu.ProjectMenuButton(self)
		layout.insertWidget(index, w)
		if project:
			w.setProject(project['code'])
			w.setText(project.get('name', project['code']))

	def initSlots(self):
		if hasattr(self.gui, 'saveButton'):
			self.gui.saveButton.clicked[bool].connect(self.save)
		else:
			self.gui.buttonBox.accepted.connect(self.save)

		if hasattr(self.gui, 'clearButton'):
			self.gui.clearButton.clicked[bool].connect(self.clear)
		if hasattr(self.gui, 'testButton'):
			self.gui.testButton.clicked[bool].connect(self.test)

		hotkey_actions = [
		    ('Ctrl+S', lambda x: self.save()),
		    ('Ctrl+Backspace', lambda x: self.clear()),
		    ('Escape', lambda x: self.close()),
		]

		# hotkey actions
		for hotkey, callback in hotkey_actions:
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			self.addAction(action)

	def get_fields(self):
		fields = {}
		for k, v in vars(self.gui).items():
			if k.startswith('field'):
				fields[k.replace('field_','')] = v
			elif k.startswith('f_'):
				fields[k.replace('f_','')] = v
		return fields


	def get_values(self):
		values = {}
		for k, widget in self.get_fields().items():
			if hasattr(widget, 'getValue'):
				values[k] = widget.getValue()
			else:
				values[k] = self.getValue(widget) # qt.MainWindow method
		values['project'] = self.project
		return values


	def clear(self, *x):
		for lineEdit in self.findChildren(QtGui.QLineEdit):
			self.setValue(lineEdit, '')


	def test(self):
		from random import randint
		for lineEdit in self.findChildren(QtGui.QLineEdit):
				self.setValue(lineEdit, h.str_random())
		self.setValue(self.gui.field_firstname, 'TEST')
		self.setValue(self.gui.field_email, h.str_random(4,8,True, '', '@qvisten.no'))
		self.setValue(self.gui.field_email_private, h.str_random(5,8,True, '', '@gmail.com'))
		self.setValue(self.gui.field_phone, randint(90000000, 99999999))
		self.save()


	def _test_sql_connection(self):
		class SqlTestThread(QtCore.QThread):
			sql_connection_error = QtCore.pyqtSignal(str)

			def run(self):
				from qshot.sql.helpers import execute
				try:
					execute('SHOW PROCESSLIST')
				except Exception as err:
					err = '%s: %s' % (err.__class__.__name__, err)
					self.sql_connection_error.emit(
							        ('Could not connect to the database.\n'
					                 'Cannot create new entities.\n\n'
							         'The error message was:\n' + err))

		def on_sql_fail(message):
			self.show_error('Database error', message)
			self.show()
			self.gui.centralwidget.setDisabled(True)

		thread = SqlTestThread()
		thread.sql_connection_error.connect(on_sql_fail)
		thread.run()


	def show_message(self, title, message):
		self.__debug('')
		QtGui.QMessageBox.information(self.gui.centralwidget,
		                              unicode(title),  unicode(message),
		                              QtGui.QMessageBox.Ok)


	def show_error(self, title, message):
		#self.__debug('')
		QtGui.QMessageBox.critical(self.gui.centralwidget,
		                           title,  message,
		                           QtGui.QMessageBox.Ok)


	def show_question(self, title, message):
		reply = QtGui.QMessageBox.question(self.gui.centralwidget,
		                                   unicode(title),  unicode(message),
		                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                   QtGui.QMessageBox.No)

		return reply==QtGui.QMessageBox.Yes


	def save(self):
		self.setCursor(Qt.BusyCursor)
		self.gui.saveButton.setDisabled(True)
		self.before_save.emit()

		values = self.get_values()
		entities = self.save(**values)

		if entities:
			if hasattr(self.gui, 'db_id'):
				self.gui.db_id.setText(
					'Database id: '+', '.join([str(e.id) for e in entities]))

		self.setCursor(Qt.ArrowCursor)
		self.gui.saveButton.setDisabled(False)
		if entities:
			self.after_save.emit(entities)
		if self._closeWhenDone:
			self.close()

	def save(self, **kwargs):
		raise Exception("The 'save' method must be implemented in the entity subclass")

	def show_info_popup(self, message, timeout=1000):
		if timeout<100:
			print 'timeout is in microseconds, you monkey'
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		if not self.popup:
			self.popup = PopupMessageWidget(self)
		self.popup.showMessage(message, timeout=timeout)

		#left_pos = (self.sendButton.width()/2) - (self.popup.width()/2)
		#self.popup.updatePosition(QtCore.QPoint(left_pos, self.sendButton.y()+self.sendButton.height()+10))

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
		print self.width(), self.height()

	def get_values(self):
		values = super(CreateTask, self).get_values()
		values['project'] = self.gui.f_project.currentText()
		if not self.gui.enable_due_date.isChecked():
			del(values['due_date'])
		else:
			values['due_date'] = values['due_date'].toPyDate()
		if values['bid_days'] == 0.0:
			del(values['bid_days'])
		values['step'] = values['step'].lower()
		return values


	def save(self):
		values = self.get_values()
		note = values.pop('note')
		if not values['code']:
			QtGui.QMessageBox.warning(self, 'Error',
			                          'Task Name is empty',
			                          QtGui.QMessageBox.Ok)
			self._restoreAfterSave()
			return
		try:
			entity = api.task.create_task(entity          = None,
			                              #step            = '',
			                              status          = 'wtg',
			                              pipeline_task   = False,
			                              custom_task     = True,
			                              allow_no_artist = True,
			                              link_type       = 'stupid_tasknote_hack',
			                              **values)
			if note:
				note = api.note.create(subject = entity.code,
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
			raise type(err), err, sys.exc_info()[2]

		self.gui.f_code.setPlainText('')
		self.gui.f_note.setPlainText('')
		self.gui.f_code.setFocus()

		self.after_save.emit([new_task])


class CreateConfig(CreateEntity):
	entity_type = 'Config'
	import qshot.ui.create.create_config_ui as ui_file

	def save(self, **kwargs):
		import qshot.api.config as api_config
		conf = api_config.Config2().add(**kwargs)
		return [conf]


class CreateColumnSchema(CreateEntity):
	entity_type = 'ColumnSchema'
	ui_file = create_columnschema_ui

	def __init__(self, parent, APPX, project=None, standalone=False,
	             entityData=None, closeWhenDone=False, showRestartMessage=False):
		super(CreateColumnSchema, self).__init__(parent, APPX, project,
		                                         standalone, entityData, closeWhenDone)
		self._showRestartMessage = showRestartMessage

	def setupUi(self, parent=None):
		super(CreateColumnSchema, self).setupUi(parent)
		self.gui.f_name.textChanged.connect(self._nameEdited)
		self.gui.f_code.textEdited.connect(
		    lambda *x: setattr(self.gui.f_code, 'EDITED', True))
		self.gui.f_code.EDITED = False

		self.gui.f_project.setProject(self.project)
		qth.setValue(self.gui.f_link_type,
		             self._entityData.get('link_type', 'Shot'))

	def _nameEdited(self, text):
		code = h.str_safe(text).lower()
		if code==self.gui.f_code.text():
			self.gui.f_code.EDITED = False
		if not self.gui.f_code.EDITED:
			self.gui.f_code.setText(code)

	def save(self):#, project, code, name, datatype, link_type, **kwargs):
		import qshot.api.properties as custcol

		values = self.get_values()
		project = api.resolve_one('Project', values['project'])
		code = custcol.get_column_name(values['link_type'], project, values['code'])
		datatype = ('assetlist' if values['datatype']=='Asset List'
		            else values['datatype'].split('(')[-1].split(')')[0])
		#kwargs.update(locals().copy())
		#del kwargs['self'], kwargs['custcol'], kwargs['kwargs']

		column = custcol.ColumnSchemaCache.get(values['link_type'], project,
		                                       column_name=code,
		                                       refresh=True)
		if column:
			QtGui.QMessageBox.warning(self, 'Column Exists',
			                          "A column named '%s' already exists on this project" % code,
			                          QtGui.QMessageBox.Ok)
			return

		args = {
		    'code': code,
		    'project': project,
		    'name': values['name'],
		    'category': values['category'],
		    'datatype': datatype,
		    'default_visible': values['default_visible'] and not values['gui_hidden'],
		    'description': values['description'],
		    'gui_visible': not values.pop('gui_hidden'),
		    'link_type': values['link_type']
		}
		column = custcol.get_custom_column_schema(create_missing=True,
		                                          commit=True, **args)
		if self._showRestartMessage:
			QtGui.QMessageBox.information(self, 'Created Column',
		                              ("Created %s\n\nPlease restart Qshot, then go to the\n"
		                               "columns menu to make your new column visible") % column,
		                              QtGui.QMessageBox.Ok)
		self.after_save.emit([column])


class CreateUsers(CreateEntity):
	entity_type = 'User'
	ui_file = create_user_ui

	def save(self, firstname, lastname, **kwargs):
		try:
			create = api.user.create_user(firstname, lastname, **kwargs)
		except api.user.UniqueNameError as err:
			self.show_error('Duplicate name error', unicode(err))
			return False
		except Exception as err:
			self.show_error('Database error', repr(err))
		return [create]




"""
THUMBNAIL

{'callback':        None,
 'entity':          None,
 'entity_id':       5180,
 'entity_type':     'Asset',
 'error_callback':   None,
 'fit':             'square',
 'format':           '',
 'rotate':           0,
 'save_to_database': True,
 'source':           'S:/pipeline/resources/MayaRigs/AcmeRigV2.5/AcmeRigV2.5_qshot_preview.0.png',
 'source_height':    None,
 'source_width':     None,
 'target': '',
 'target_height':    320,
 'target_width':     320,
 'thumbnail_data':   None}
"""

class CreateAsset(CreateEntity):
	entity_type = 'Asset'
	ui_file = create_asset_ui

	##def __init__(self, parent,  APPX, project, standalone=False):
	##	super(CreateAsset, self).__init__(parent, APPX, project)

	def __init__(self, parent, APPX, project, standalone=False, app=None,
	             entityData=None, closeWhenDone=False):
		super(CreateAsset, self).__init__(parent, APPX, project,
		                                  entityData=entityData,
		                                  closeWhenDone=closeWhenDone)
		self.setAcceptDrops(True)

		# dont try to do anything smart if user has dropped a folder or file;
		# it may be none-default
		self.something_dropped = False

		# dont try to do anything smart if user has dropped a folder or file;
		# it may be none-default
		self.something_dropped = False

	def setupUi(self, parent=None):
		super(CreateAsset, self).setupUi(parent)
		if hasattr(self.gui, 'f_project') and self.project:
			self.gui.f_project.setProject(self.project)
			self.gui.f_project.setDisabled(True)
			def _setProject(project):
				self.project = project
			self.gui.f_project.changed.connect(_setProject)
		if hasattr(self.gui, 'f_thumbnail'):
			self.gui.f_thumbnail.setImageOnDrop = False
			self.gui.f_thumbnail.signal_receivedDrop.connect(self.handleDrop)
		self._fillTypeMenu()

		if self._entityData:
			for k, v in self._entityData.items():
				widget = getattr(self.gui, 'f_'+k)
				qth.setValue2(widget, v)

	def _fillTypeMenu(self):
		getdata = api.requests._asset_sidebar__get_stuff
		types = api.requests._asset_sidebar__get_stuff('type', self.project['code'])
		types = [x['value'].capitalize() for x in types]
		self.gui.f_type.clear()

		ass_defaults = self.get_config('asset_types')
		for default in ass_defaults:
			if default.lower() not in [x.lower() for x in types]:
				types.append(default)
		types.sort()
		for typ in types:
			self.gui.f_type.addItem(typ)

	def initSlots(self):
		super(CreateAsset, self).initSlots()
		self.gui.f_code.textChanged.connect(self.updatePaths)
		self.gui.f_type.lineEdit().textChanged.connect(self.updatePaths)

	def updatePaths(self, *x):
		if self.project.code == 'hakkebakke':
			return
		import qshot.projectpaths.assetpath as asspath
		values = self.get_values()
		if ',' in values['code']:
			self.gui.f_path_root.setText('')
			self.gui.f_path_ref.setText('')
			return
		if values['code'] and values['code'][0].isdigit():
			self.show_error('Error', 'Asset names cannot start with numbers')
			return
		code = values['code']
		"""
		if self.project['technique'] != 'Stop Motion':
			for k, v in (values.items()):
				try:
					str(v) #"Æ-Ø-Å!"
				except UnicodeEncodeError:
					reply = QtGui.QMessageBox.question(self,
						            u'ÆÆÆÆÆÆÆÆH!',
						            (u'Asset names should not use Æ, Ø, Å and other '
					                 u"none-standard letters.<br>"
					                 u"Try to use only "
					                 "{t1}A-Z{t2}, {t1}_underscore_{t2}</font> and {t1}0-9{t2}.<br>"
					                 u"A lot of Qshot's functionality may not work correctly if you use this name.<br><br>"
					                 u'Are you sure you want to continue?').format(t1='<b><font color=yellow>',
					                                                               t2='</b></font>'),
						            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
						            QtGui.QMessageBox.Yes)

					if reply==QtGui.QMessageBox.No:
						return
					code = h.str_safe(code, scandinavian=True)
		"""

		if 1:
			resolved_path = asspath.AssetPath(projectdir = self.project.path_root,
			                                  code = code,
			                                  projectname = self.project['code'],
			                                  project_type = self.project['project_type'],
			                                  asset_type = values['type'] or '[ASSET_TYPE]')
			root, name = resolved_path.parent, resolved_path.name
			path_root = root / h.str_safe(name)

			if self.something_dropped not in ('dir','file'):
				self.gui.f_path_root.setText(path_root)

			if self.something_dropped != 'file':
				self.gui.f_path_ref.setText('rig/%s_rig.mb' % name)

	def save(self, **kwargs):
		if not kwargs:
			kwargs = self.get_values()
		if not kwargs['type']:
			self.show_error('Error', 'Type not set')
			return

		thumbnail = kwargs.pop('thumbnail')
		code = kwargs.pop('code')
		codes = [x.strip() for x in code.split(',')]

		existing = m.Asset.find(m.Asset.code.in_(codes), m.Asset.project==self.project)
		if len(existing)==1: # [x['code'] for x in existing]
			self.show_error('Duplicate name error', "An asset named '%s' already exists"\
			                % existing[0].code)
			return False
		elif existing:
			err1 = ', '.join(["'%s'"%e.code for e in existing[:-1]])
			self.show_error('Duplicate name error',
			                "Assets named %s and '%s' already exist"\
			                % (err1, existing[-1].code))
			return

		entities = []
		for c in codes:
			entities.append(
			    api.asset.create_asset(code=c, **kwargs))

		if thumbnail and len(entities)==1:
			thumbArgs = {'callback': None,
			             'entity': entities[0],
			             'entity_id': entities[0].id,
			             'entity_type': 'Asset',
			             'error_callback': None,
			             'fit': 'square',
			             'format': '',
			             'rotate': 0,
			             'save_to_database': True,
			             'source': thumbnail,
			             'source_height': None,
			             'source_width': None,
			             'target': '',
			             'target_height': 320,
			             'target_width': 320,
			             'thumbnail_data': None}
			import qshot.thumbnail_party as thumbnail_party
			thumbnail_party.create_asset_thumbnail(**thumbArgs)

		self.clear()
		if len(entities) > 1:
			text = 'Created assets:\n %s' % ('\n'.join([x.code for x in entities]))
		else:
			text = 'Created asset %s' % entities[0].code
		self.appx.gui.show_info(text, 'Done')
		return entities

	def clear(self):
		self.gui.f_code.setText('')
		self.gui.f_path_root.setText('')
		self.gui.f_path_ref.setText('')
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage/placeholders/square_163.png"))
		self.gui.f_thumbnail.setIcon(icon)
		self.something_dropped = False

	def test(self):
		from random import randint
		def rand_text(join=' ', max=10):
			return join.join([r() for i in range(1, randint(3,max))])

		r = h.str_random
		for lineEdit in self.findChildren(QtGui.QLineEdit):
			self.setValue(lineEdit, h.str_random())
		if hasattr(self.gui, 'f_description'):
			self.setValue(self.gui.f_description, rand_text())
		self.setValue(self.gui.f_path_root, drives.feature + rand_text('/',5))
		self.setValue(self.gui.f_path_ref,  drives.feature + rand_text('/',5)+'.mb')
		self.setValue(self.gui.f_type, randint(1,6))
		self.setValue(self.gui.f_subtype, randint(1,len(self.gui.f_subtype.children())))

		self.save()

	def dragEnterEvent(self, event):
		if event.mimeData().hasUrls:
			event.accept()
		else:
			event.ignore()

	def dragMoveEvent(self, event):
		if event.mimeData().hasUrls:
			#event.setDropAction(QtCore.Qt.CopyAction)
			event.accept()
		else:
			event.ignore()

	def dropEvent(self, event):
		if event.mimeData().hasUrls:
			event.setDropAction(QtCore.Qt.CopyAction)
			event.accept()
			urls = map(Path, [url.toLocalFile()
			                  for url in event.mimeData().urls()])
			self.handleDrop(urls)
			event.accept()
		else:
			event.ignore()

	def handleDrop(self, urls):
		urls = map(Path, urls)
		if len(urls) > 1:
			if len(urls)==2 \
		       and urls[0].ext.lower()[1:] in FILETYPES_IMAGE\
		       and urls[1].ext.lower()[1:] in ('ma','mb'):
				self.gui.f_thumbnail.setImage(urls[0])
				self._onDroppedSomething(urls[1])
			elif len(urls)==2 \
		         and urls[1].ext.lower()[1:] in FILETYPES_IMAGE\
		         and urls[0].ext.lower()[1:] in ('ma','mb'):
				self.gui.f_thumbnail.setImage(urls[1])
				self._onDroppedSomething(urls[0])
			else:
				QtGui.QMessageBox.critical(self, 'Error',
			                               'Please drop a single file or folder',
			                               QtGui.QMessageBox.Ok)
		else:
			self._onDroppedSomething(urls[0])

	def _onDroppedSomething(self, path):
		path = Path(path)
		if path.ext.lower()[1:] in FILETYPES_IMAGE:
			self.gui.f_thumbnail.setImage(path)
			return
		assetname, category, assetdir_path, filename = resolve_asset_from_path(path)

		self.gui.f_code.setText(assetname)
		import qshot.qt.qthelpers as qth
		qth.setValue(self.gui.f_type, category)
		self.gui.f_path_root.setText(assetdir_path)
		self.gui.f_path_ref.setText(filename)
		self.something_dropped = ['dir', 'file'][filename!='']


from qshot import Path
def resolve_asset_from_path(path):
	path = Path(path)
	import qshot.projectpaths.assetpath as asspath
	import qshot.projectpaths.resolve_path2 as res
	asstype = res.asset_type(path)
	step = res.asset_step(path, errors='warn')
	assetname = res.asset(path)

	if asstype and step and assetname:
		dirpath = path.split(step)[0]
		return assetname, asstype, dirpath, path.name
	else:
		# brute force - result will probably be wrong
		if path.isfile():
			dirpath, filename = path.splitpath()
		else:
			dirpath, filename = path, ''
		dirpath = str(dirpath).replace('\\','/')

		if 'asset' not in path.lower():
			if 'MayaRigs' in dirpath:
				category = 'Char'
			else:
				category = ''
			return path.stem, category, dirpath, path.name
		base = dirpath.split('/asset/')[1]
		category = base.split('/')[0]
		assetname = path.split('/')[-1]

		if category == 'setdress':
			category = 'SetDress'
		else:
			category = category.capitalize()

		if path.ext.lower()[1:] in FILETYPES_3D:
			for x in ('_model', '_rig'):
				if path.stem.endswith(x):
					assetname = path.stem[:-len(x)]

		return assetname, category, Path(path), filename



class CreateSequence(CreateEntity):
	entity_type = 'Sequence'
	ui_file = create_thing_ui

	def setupUi(self, parent=None):
		super(CreateSequence, self).setupUi(parent)
		self.gui.label_title.setText('Sequence')

	def save(self, **kwargs):
		code = kwargs.pop('code')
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
			self.show_error('Duplicate name error', "A sequence named '%s' already exists"%existing[0].code)
			return False
		elif existing:
			err1 = ', '.join(["'%s'"%e.code for e in existing[:-1]])
			self.show_error('Duplicate name error',
			                "Sequences named %s and '%s' already exist"\
			                % (err1, existing[-1].code))
			return

		entities = []
		kwargs.pop('project',None)
		for c in codes:
			entities.append(
			    api.sequence.create_sequence(project = self.project,
			                                 code = c,
			                                 assert_unique = False,
			                                 commit = False, **kwargs))

		m.commit()
		return entities


class CreateShots(CreateEntity):
	entity_type = 'Shot'
	ui_file = create_shots_ui
	def __init__(self, parent, APPX, project, sequence):
		super(CreateShots, self).__init__(parent, APPX, project)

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
		for i in range(next_num, next_num+add):
			new_names.append(self.shotname(i))

		setText('\n'.join(new_names))

	def get_next_shotnumber(self, insert_after=None):
		return api.shot.get_next_shotnumber(self.shots)

	def shotname(self, num):
		return '%s_s%03d.0' % (self.sequence.code, num)


	def save(self):
		shotnames = self.gui.f_preview.toPlainText().split('\n')

		exist, wrong_names = [], []
		for s in shotnames:
			if not qname.is_shotname(s):
				wrong_names.append(s)
			if s in self.shots_by_name:
				exist.append(s)

		if len(wrong_names)>1:
			message = "%i shots have names that don't follow Qvisten's naming conventions:<br><b>%s</b>"\
			    % (len(wrong_names), ', '.join(wrong_names))
		elif wrong_names:
			message = 'The name <b>%s</b> does not follow Qvisten naming conventions' % wrong_names[0]
		if wrong_names:
			QtGui.QMessageBox.critical(self, 'Error', message,
			                           QtGui.QMessageBox.Ok)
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
		print new_shots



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
	    'Asset': CreateAsset,
	    'ColumnSchema': CreateColumnSchema
	    }
	def __init__(self, parent, app, entity_type='Asset', project='', **kwargs):
		super(DialogWrapper, self).__init__(parent)

		if entity_type in self._widgetClasses:
			cls = self._widgetClasses[entity_type]
		else:
			raise NotImplementedError('no boogie')

		self._window = cls(self, app, project, closeWhenDone=False, **kwargs)
		if kwargs.get('closeWhenDone'):
			self._window.after_save.connect(lambda *x: self.close())
		lay = QtGui.QVBoxLayout(self)
		lay.addWidget(self._window.centralWidget())
		self.setLayout(lay)

##	def close(self):
##		self


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = DialogWrapper(None, None, 'ColumnSchema',
	                       project='sabeltann', entityData={'link_type': 'Shot'})
	widget.show()
	app.exec_()
##if __name__=='__main__':
##	CreateAsset.launch(dark=True, project='sabeltann', standalone=True, sysexit=False,
##	                   entityData = {'code': 'fiskepenis', 'type': 'DingBat'}, closeWhenDone=True)
##	#CreateTask.launch(dark=True, project='elias', standalone=True, sysexit=False)
######	CreateShots.launch(dark=True, project='knutsen', sequence='q001.0', sysexit=False)
######	CreateUsers.launch(dark=True, sysexit=False)
######	CreateSequence.launch(dark=True, project='knutsen', sysexit=False)
######	CreateConfig.launch(dark=True, project='knutsen', sysexit=False)