import os, sys
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.qt.qthelpers as qth
import qshot.gui.menus
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
from qshot import loggers

from .. import actions
from .. import lib
from .. import constants as c

MAYA = 'maya' in sys.executable or qshot.DEV

class _BaseMenu(object):
	# +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
	# The following serves no purpose apart from declaring attrs and methods that are then
	# decleared for real by the children. This is just to avoid annoying
	# type hint warnings.
	signal_command = QtCore.pyqtSignal(str, object)

	def __init__(self, *x):
		qshot.RAISE_HELL('This not meant to be called')
		self.selectedEntities_RETURN_LIST_FOR_CHRISTS_SAKE = None
		self._selectedEntities = None
		self.single = None
		self._menuApp = None

	def _menuSelectedEntities(self):
		qshot.gui.menus.ViewContextMenu._menuSelectedEntities(self)
	def getStuff(self):
		qshot.gui.menus.ViewContextMenu.getStuff(self)
	def _addThumbnailMenu(self):
		qshot.gui.menus.ViewContextMenu._addThumbnailMenu(self)
	def addSeparator(self):
		qshot.gui.menus.ViewContextMenu.addSeparator(self)
	# +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-

	# real methods:

	def _context(self):
		app = qshot.get_app(self)
		return app.context

	def createAction(self, name, enabled=True, label=''):
		emit = self.signal_command.emit
		try:
			entity_arg = {'entities': self.selectedEntities_RETURN_LIST_FOR_CHRISTS_SAKE()}
		except:
			entity_arg = {'entities': self._menuSelectedEntities()}
		if name=='filepath':
			config = {}
		else:
			config = actions._ACTIONS[name].copy()
			config.pop('shortcut', '')

		if label:
			config['label'] = label
		return  qth.makeAction(self,
                               callback = lambda: emit(name, entity_arg),
                               enabled = enabled,
                               **config)

	def add_items(self):
		conf, data = self.getStuff()
		try:
			entity_arg = {'entities': self.selectedEntities_RETURN_LIST_FOR_CHRISTS_SAKE()}
		except:
			entity_arg = {'entities': self._menuSelectedEntities()}

		enabled_actions = actions.enabled_actions(data, self._context())
		emit = self.signal_command.emit

		file_exists = Path(data['full_path']).exists()
		#is_current_file = lib.is_loaded_in_hostapp(data)

		if conf.code=='thumbnail':
			qth.makeAction(self, 'Update Thumbnail',
                           lambda: emit(c.CREATE_THUMBNAIL, entity_arg),
                           qicons.film.camera_negative,
                           enabled = self.single and c.CREATE_THUMBNAIL in enabled_actions)
			if qshot.DEBUGMODE:
				self._addThumbnailMenu()
			self.addSeparator()

		if not data['dev']['exists']:
			self.createAction(c.CREATE_FILE, self.single)

		self.createAction(c.REGISTER_EXISTING_FILE, self.single)
		self.addSeparator()

		if data['dev']['exists']:
			self.createAction(c.LAUNCH_FILE)

		open_reference_import = [
            [c.OPEN_FILE,          None, ''],
            ##[c.IMPORT_FILE,        None, ''],
            ['','',''],
            ##[c.REFERENCE_FILE,    not is_current_file],
            ##[c.REFERENCE_DEFAULT,  None,  'Reference rig.mb'],
            [c.REFERENCE_WORKFILE, None, ''],
            [c.REFERENCE_PUBFILE,  None, 'Reference Published File (mb)'],
            ['','',''],
            [c.SAVE_AS,  None, 'Save As...'],
			[c.CREATE_VARIATION, self.single, 'Create Variant'],
            ['','','']
		]
		if data['project']['code']=='fullgass' or os.getenv('USD_PIPE_VERSION')=='3':
			open_reference_import.insert(-4, [c.LOAD_USD,  True, 'Load USD'])

		for entry in open_reference_import:
			entry[1] = entry[0] in enabled_actions

		if lib.is_referenced_in_hostapp(data, caller='gui_display'):
			if lib.reference_is_loaded(data, caller='gui_display'):
				open_reference_import.append([c.UNLOAD_REFERENCE,
                                              True, 'Unload Reference'])
			else:
				open_reference_import.append([c.LOAD_REFERENCE,
                                              True, 'Load Reference'])
			open_reference_import.append([c.REMOVE_REFERENCE,
                                          True, 'Remove Reference'])

		open_reference_import.append(['','',''])

		for name, enabled, label in open_reference_import:
			if not name:
				self.addSeparator()
			else:
				self.createAction(name, enabled, label)
		self.addSeparator()

		qth.makeAction(self, 'Open Parent Folder',
                       lambda: self.signal_command.emit('open_parent', {}),
                       ima.icon2('folder-open'),
                       enabled = self.single)
		self.addSeparator()

		app = qshot.get_app(self)
		if app._gui_settings['show_snapshot_action']:
			self.createAction(c.SAVE_SNAPSHOT, self.single and file_exists)
			self.addSeparator()

		#self.addSeparator()
		#favorites = app.preferences2018.favorites(app.project.id)
		#if app.context.filepath in favorites:
		#	qth.makeAction(self, 'Remove from Favorites',
		#				   lambda: self.signal_command.emit('remove_favorite', {'context': app.context}),
		#				   ima.icon2('remove'))
		#else:
		#	qth.makeAction(self, 'Add to Favorites',
		#				   lambda: self.signal_command.emit('add_favorite', {'context': app.context}),
		#				   ima.icon2('heart'))
        #
		qth.makeAction(self, 'Copy Folder Path',
                       lambda: self.signal_command.emit('copy_path', {'what': 'parent'}),
                       ima.icon2('paste'))
		qth.makeAction(self, 'Copy File Path',
                       lambda: self.signal_command.emit('copy_path', {'what': 'file'}),
                       ima.icon2('paste'))


		qth.makeAction(self, 'Show All Data', self._show_spyder_form)
		if 'dev' in __file__.lower():
			self.addSeparator()
			qth.makeAction(self, 'Set as current file', self._set_current_file)
			#qth.makeAction(self, 'Remove from database', self._delete_db_record)
			#qth.makeAction(self, 'Show Spyder Form', self._show_spyder_form)
			self.addSeparator()
			relPath = (
				data['dev_path']
				.parent.fslash.replace(data['project']['path_root'] +'/', '')
			)
			qth.makeAction(self, str(relPath))

	def _set_current_file(self):
		"""Hack used while debugging - pretend that selected file is loaded in Maya"""
		import __main__
		try:
			__main__.CURRENT_FILE = self.first.sourcedata['full_path']
		except:
			__main__.CURRENT_FILE = self.selectedEntities_RETURN_LIST_FOR_CHRISTS_SAKE()[0]['full_path']
		# Infinite recursion on reloadAfterSettingCurrentFile signal
		#self.signal_command.emit('reloadAfterSettingCurrentFile', {})

	def _delete_db_record(self):
		if self._menuApp.window._showWindowQuestion(
			'Are you really sure you want to do this?'
			' This can not be undone!'
			):
			from qshot.sql.model import ProjectFile
			pfile = ProjectFile.find_one(ProjectFile.id==self.first.sourcedata['id'])
			for pub in pfile.publish_events:
				pub.session.delete(pub)
			pfile.session.delete(pfile)
			pfile.commit()
			self.signal_command.emit('reload', {'what':'filelist'})

	def _show_spyder_form(self):
		from . import projectfile_form
		self._formWidget = projectfile_form.create_form(self, self._selectedEntities[0])


class ViewContextMenu(_BaseMenu, qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)
	def __init__(self, parent):
		qshot.gui.menus.ViewContextMenu.__init__(self, parent)
		self.selectedEntities_RETURN_LIST_FOR_CHRISTS_SAKE = None
		self._selectedEntities = None
		self.single = None

	def getStuff(self):
		conf = self.first.kolumnConfig
		data = self.first.sourcedata
		return conf, data

	def add_items_first(self):
		pass

	def add_items_last(self):
		pass

	def _addCopyMenu(self):
		pass

	def _addSelectionMenu(self):
		pass


class GroupedViewMenu(QtGui.QMenu, _BaseMenu):
	signal_command = QtCore.pyqtSignal(str, object)

	def __init__(self, parent, allEntities, selectedEntities):
		super(GroupedViewMenu, self).__init__(parent)
		self.single = len(selectedEntities)==1
		self._allEntities = allEntities
		self._selectedEntities = selectedEntities
		self.add_items()

	def getStuff(self):
		conf = self._selectedEntities[0]
		data = self._selectedEntities[0]
		return conf, data

	def selectedEntities(self):
		qshot.RAISE_HELL('selectedEntities')
		return self._selectedEntities[0]

	def selectedEntities_RETURN_LIST_FOR_CHRISTS_SAKE(self):
		return self._selectedEntities
