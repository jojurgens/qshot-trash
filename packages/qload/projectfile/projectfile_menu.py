import sys
from qshot.qt import QtGui, QtCore, Qt
from qpath import Path
import qshot.qt.qthelpers as qth
import qshot.gui.menus
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima

from qload import actions
import qload.lib as lib
from qload.constants import HOOKS

MAYA = 'maya' in sys.executable or qshot.DEV

class _BaseMenu(object):
	def createAction(self, name, enabled=True, label=''):
		emit = self.signal_command.emit
		try:
			entity_arg = {'entities': self.selectedEntities_RETURN_LIST_FOR_CHRISTS_SAKE()}
		except:
			entity_arg = {'entities': self.selectedEntities()}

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
			entity_arg = {'entities': self.selectedEntities()}

		enabled_actions = actions.enabled_actions(data, self._context())
		emit = self.signal_command.emit

		file_exists = Path(data['full_path']).exists()
		#is_current_file = lib.is_loaded_in_hostapp(data)

		if conf.code=='thumbnail':
			qth.makeAction(self, 'Update Thumbnail',
                           lambda: emit(HOOKS.create_thumbnail, entity_arg),
                           qicons.film.camera_negative,
                           enabled = self.single and HOOKS.create_thumbnail in enabled_actions)
			if qshot.USERNAME in ('jo','joju'):
				self._addThumbnailMenu()
			self.addSeparator()

		if not data['dev']['exists']:
			self.createAction(HOOKS.create_file, self.single)

		if 1:#data['id'] is None:
			self.createAction(HOOKS.register_existing_file, self.single)
			self.addSeparator()

		if data['dev']['exists']:
			self.createAction(HOOKS.launch_file)

		##if MAYA:
		##dev_exists = data['dev']['exists']
		##pub_exists = data['pub']['exists']
		##open_reference_import = [
		##    [HOOKS.open_file,          dev_exists, ''],
		##    [HOOKS.import_file,        not is_current_file and pub_exists, ''],
		##    #[HOOKS.reference_file,    not is_current_file],
		##    [HOOKS.reference_default,  not is_current_file and pub_exists,  'Reference rig.mb'],
		##    [HOOKS.reference_workfile, not is_current_file and dev_exists, ''],
		##    [HOOKS.reference_pubfile,  not is_current_file and pub_exists, 'Reference Published File (mb)'],
		##    ['','','']]
		open_reference_import = [
            [HOOKS.open_file,          None, ''],
            ##[HOOKS.import_file,        None, ''],
            ['','',''],
            ##[HOOKS.reference_file,    not is_current_file],
            ##[HOOKS.reference_default,  None,  'Reference rig.mb'],
            [HOOKS.reference_workfile, None, ''],
            [HOOKS.reference_pubfile,  None, 'Reference Published File (mb)'],
            ['','',''],
            [HOOKS.save_as,  None, 'Save As...'],
            ['','','']]
		for entry in open_reference_import:
			entry[1] = entry[0] in enabled_actions

		if lib.is_referenced_in_hostapp(data, caller='gui_display'):
			if lib.reference_is_loaded(data, caller='gui_display'):
				open_reference_import.append([HOOKS.unload_reference,
                                              True, 'Unload Reference'])
			else:
				open_reference_import.append([HOOKS.load_reference,
                                              True, 'Load Reference'])
			open_reference_import.append([HOOKS.remove_reference,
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

		if self.APP_HACK._gui_settings['show_snapshot_action']:
			self.createAction(HOOKS.save_snapshot, self.single and file_exists)
##		if MAYA:
##			self.createAction(HOOKS.save_as, self.single and not is_current_file)
			self.addSeparator()

		qth.makeAction(self, 'Copy Folder Path',
                       lambda: self.signal_command.emit('copy_path', {'what': 'parent'}),
                       ima.icon2('paste'))
		qth.makeAction(self, 'Copy File Path',
                       lambda: self.signal_command.emit('copy_path', {'what': 'file'}),
                       ima.icon2('paste'))

		if qshot.DEBUGMODE:
			self.addSeparator()
			qth.makeAction(self, 'Set as current file', self._set_current_file)
			qth.makeAction(self, 'Remove from database', self._delete_db_record)
			qth.makeAction(self, 'Show Spyder Form', self._show_spyder_form)
			self.addSeparator()
			qth.makeAction(self, str(self.APP_HACK.context.dirpath_relative))

	def _set_current_file(self):
		"""Hack used while debugging - pretend that selected file is loaded in Maya"""
		import __main__
		try:
			__main__.CURRENT_FILE = self.first.sourcedata['full_path']
		except:
			__main__.CURRENT_FILE = self.selectedEntities_RETURN_LIST_FOR_CHRISTS_SAKE()[0]['full_path']
		self.signal_command.emit('reloadAfterSettingCurrentFile', {})

	def _delete_db_record(self):
		if self.APP_HACK.gui.show_question('Are you really sure you want to do this? This can not be undone!'):
			from qshot.sql.model import ProjectFile
			pfile = ProjectFile.find_one(ProjectFile.id==self.first.sourcedata['id'])
			for pub in pfile.publish_events:
				pub.session.delete(pub)
			pfile.session.delete(pfile)
			pfile.commit()
			self.signal_command.emit('reload', {'what':'filelist'})

	def _show_spyder_form(self):
		import projectfile_form
		self._formWidget = projectfile_form.create_form(self, self._selectedEntities[0])


class ViewContextMenu(_BaseMenu, qshot.gui.menus.ViewContextMenu):
	__logname = 'qgui.menus.ViewContextMenu'
	_debug = qshot.loggers2.getLogger(__logname).debug

	def getStuff(self):
		conf = self.first.kolumnConfig
		data = self.first.sourcedata
		return conf, data

	def _context(self):
		return self.APP_HACK.context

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
		self.APP_HACK = qshot.core.get_app_from_parent(self)
		self.add_items()

	def getStuff(self):
		conf = self._selectedEntities[0]
		data = self._selectedEntities[0]
		return conf, data

	def selectedEntities(self):
		return self._selectedEntities[0]

	def selectedEntities_RETURN_LIST_FOR_CHRISTS_SAKE(self):
		return self._selectedEntities

	def _context(self):
		return self.APP_HACK.context