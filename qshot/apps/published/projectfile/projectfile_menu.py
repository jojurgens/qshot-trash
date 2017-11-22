import sys
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.qt.qthelpers as qth
import qshot.gui.menus
import qshot.icons2 as qicons
import qshot.lib.spyder.icon_manager as ima
from qshot.apps.published.actions import _ACTIONS
import qshot.apps.published.lib as lib
MAYA = 'maya' in sys.executable or 'qshot-dev' in __file__

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug

	def createAction(self, name, enabled=True, label=''):
		emit = self.signal_command.emit
		entity_arg = {'entities': self.selectedEntities()}
		config = _ACTIONS[name].copy()
		config.pop('shortcut', '')
		if label:
			config['label'] = label
		return  qth.makeAction(self,
                               callback = lambda: emit(name, entity_arg),
                               enabled = enabled,
                               **config)

	def add_items(self):
		from qshot.apps.published import actions
		conf = self.first.kolumnConfig
		data = self.first.sourcedata
		entity_arg = {'entities': self.selectedEntities()}
		enabled_actions = actions.enabled_actions(data, self.APP_HACK.context)
		emit = self.signal_command.emit

		file_exists = Path(data['full_path']).exists()
		#is_current_file = lib.is_loaded_in_hostapp(data)

		if conf.code=='thumbnail':
			qth.makeAction(self, 'Update Thumbnail',
                           lambda: emit('integrator_create_thumbnail', entity_arg),
                           qicons.film.camera_negative,
                           enabled = self.single and data['id'] is not None)
			if qshot.USERNAME in ('jo','joju'):
				self._addThumbnailMenu()
			self.addSeparator()

		if not data['dev']['exists']:
			self.createAction('integrator_create_file', self.single)

		if 1:#data['id'] is None:
			self.createAction('register_existing_file', self.single)
			self.addSeparator()

		if data['dev']['exists']:
			self.createAction('integrator_launch_file')

		##if MAYA:
		##dev_exists = data['dev']['exists']
		##pub_exists = data['pub']['exists']
		##open_reference_import = [
		##    ['integrator_open_file',          dev_exists, ''],
		##    ['integrator_import_file',        not is_current_file and pub_exists, ''],
		##    #['integrator_reference_file',    not is_current_file],
		##    ['integrator_reference_default',  not is_current_file and pub_exists,  'Reference rig.mb'],
		##    ['integrator_reference_workfile', not is_current_file and dev_exists, ''],
		##    ['integrator_reference_pubfile',  not is_current_file and pub_exists, 'Reference Published File (mb)'],
		##    ['','','']]
		open_reference_import = [
            ['integrator_open_file',          None, ''],
            ['integrator_import_file',        None, ''],
            ['','',''],
            ##['integrator_reference_file',    not is_current_file],
            ##['integrator_reference_default',  None,  'Reference rig.mb'],
            ['integrator_reference_workfile', None, ''],
            ['integrator_reference_pubfile',  None, 'Reference Published File (mb)'],
            ['','',''],
            ['integrator_save_as',  None, 'Save As...'],
            ['','','']]
		for entry in open_reference_import:
			entry[1] = entry[0] in enabled_actions

		if lib.is_referenced_in_hostapp(data):
			if lib.reference_is_loaded(data):
				open_reference_import.append(['integrator_unload_reference',
                                              True, 'Unload Reference'])
			else:
				open_reference_import.append(['integrator_load_reference',
                                              True, 'Load Reference'])
			open_reference_import.append(['integrator_remove_reference',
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
                       ima.icon('fileopen'),
                       enabled = self.single)
		self.addSeparator()

		if self.APP_HACK._gui_settings['show_snapshot_action']:
			self.createAction('integrator_save_snapshot', self.single and file_exists)
##		if MAYA:
##			self.createAction('integrator_save_as', self.single and not is_current_file)
			self.addSeparator()

		qth.makeAction(self, 'Copy Folder Path',
                       lambda: self.signal_command.emit('copy_path', {'what': 'parent'}),
                       ima.icon('editpaste'))
		qth.makeAction(self, 'Copy File Path',
                       lambda: self.signal_command.emit('copy_path', {'what': 'file'}),
                       ima.icon('editpaste'))

		if qshot.USERNAME in ('jo','joju'):
			self.addSeparator()
			qth.makeAction(self, 'Set as current file', self._set_current_file)
			qth.makeAction(self, 'Remove from database', self._delete_db_record)
			qth.makeAction(self, 'Show Spyder Form', self._show_spyder_form)
##				qth.makeAction(self, 'ScreenGrab',
##					           lambda: self.signal_command.emit('integrator_create_thumbnail'),
##					           qicons.gui.thumbnail_refresh)


		#conf.code=='thumbnail':
		#	self._addThumbnailMenu()



	def add_items_first(self):
		pass
	def add_items_last(self):
		pass
##		conf = self.first.columnConfig
##		if conf.code!='summary':
##			super(ViewContextMenu, self).add_items_first()

	def _addCopyMenu(self):
		pass

	def _addSelectionMenu(self):
		pass

	def _set_current_file(self):
		"""Hack used while debugging - pretend that selected file is loaded in Maya"""
		import __main__
		__main__.CURRENT_FILE = self.first.sourcedata['full_path']
		self.signal_command.emit('reload', {'what':'filelist'})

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
		self._formWidget = projectfile_form.create_form(self, self.first.treeItemx)
