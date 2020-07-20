import qshot
from qshot.qt import QtGui
#from qshot.entities.shot.page.shot_actions import *
import qshot.entities.shot.form.shotform_assetboxes as assetboxes

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

COPY_SHOTDATA  = 'copy_shotdata'
COPY_ASSETS    = 'copy_assets'
PASTE_SHOTDATA = 'paste_shotdata'
PASTE_ASSETS   = 'paste_assets'
PASTE_VFXDATA  = 'paste_vfxdata'
PASTE_TAGS     = 'paste_tags'
CLEAR_SHOTDATA = 'clear_shotdata'
CLEAR_VFXDATA  = 'clear_vfxdata'
CLEAR_ASSETS   = 'clear_assets'
CLEAR_ALL_SHOTDATA = 'clear_all_shotdata'
COPY_SHOTDATA_HACK = 'PASTE SHOT'

"""
PASTE_BUFFER = {}

def copyPasteAssets(operation, shots, widget):
	LOG.info('')
	#import qshot.gui.pages.entity_page_gui as entity_page_gui
	#isinstance(panelManager, entity_page_gui.PanelManager)
	what = operation

	#page = panelManager._currentPage()
	#mainWindow = panelManager._mainWindow()
	#detailsTab = panelManager._detailsTab()

	projectname = shots[0]['projectname']
	#pasteBuffer = mainWindow.pasteBuffer
	#if pasteBuffer is None:
	#	LOG.warn('MainWindow.pasteBuffer is None')
	#	pasteBuffer = mainWindow.pasteBuffer = {}

	### Incompatible with silliness
	##if not PASTE_BUFFER:
	##	# Incompatibility with Copy Shot Data command
	##	text = QtGui.QApplication.clipboard().text()
	##	if text.startswith(COPY_SHOTDATA_HACK):
	##		import qshot.api._base as api
	##		source_shot_id = int(text.split(' ')[-1])
	##		shot = api.resolve('Shot', source_shot_id, joinedload=['assets'])
	##		PASTE_BUFFER[projectname] = {'shot_assets': shot.assets}

	PASTE_BUFFER.setdefault(projectname, {})
	PASTE_BUFFER[projectname].setdefault('Shot', {})
	#pasteBuffer = pasteBuffer[projectname]['Shot']
"""

def copyPasteAssets(panelManager, controller, what):
	LOG.info('')
	import qshot.gui.pages.entity_page_gui as entity_page_gui
	isinstance(panelManager, entity_page_gui.PanelManager)

	page = panelManager._currentPage()
	mainWindow = panelManager._mainWindow()
	detailsTab = panelManager._detailsTab()

	projectname = page.projectname
	pasteBuffer = mainWindow.pasteBuffer
	if pasteBuffer is None:
		LOG.warn('MainWindow.pasteBuffer is None')
		pasteBuffer = mainWindow.pasteBuffer = {}

	pasteBuffer.setdefault(projectname, {})
	pasteBuffer[projectname].setdefault('Shot', {})
	pasteBuffer = pasteBuffer[projectname]['Shot']

	if not pasteBuffer:
		# Incompatibility with Copy Shot Data command
		text = QtGui.QApplication.clipboard().text()
		if text.startswith(COPY_SHOTDATA_HACK):
			import qshot.api._base as api
			source_shot_id = int(text.split(' ')[-1])
			shot = api.resolve('Shot', source_shot_id, joinedload=['assets'])
			pasteBuffer = {'shot_assets': shot.assets}

	slected = page.pageGrid.selectedData()
	if what=='copy_assets':
		shot_assets = []
		if qshot.RELX+'assets' not in slected[0]:
			QtGui.QMessageBox.information(mainWindow, 'Error',
		                                  'No assets have been assigned to selected shot',
		                                  QtGui.QMessageBox.Ok)
			return
		for shot in slected:
			for ass in shot[qshot.RELX+'assets']:
				entry = {'code': ass['code'], 'type': ass['type'], 'id': ass['id']}
				if entry not in shot_assets:
					shot_assets.append(entry)
		pasteBuffer['shot_assets'] = shot_assets

	elif what.startswith('paste'):
		if what==PASTE_ASSETS:
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('shot_assets'))
		##elif what=='paste_other':
		##	paste_assets = dict((x['id'],x)
		##                        for x in pasteBuffer.get('shot_assets')
		##                        if x['type'].lower() not in ('char','prop','set'))
		else:
			typ = what.split('_')[1]
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('shot_assets')
		                        if x['type'].lower()==typ)

		if not paste_assets:
			QtGui.QMessageBox.warning(mainWindow, 'Error', 'Nothing to paste',
		                              QtGui.QMessageBox.Ok)
			return

		for slectedShot in slected:
			# Get assets that are already assigned to shot
			shot_assets = [x for x in slectedShot.get(qshot._RELX+'assets', [])
			               if x['id'] not in paste_assets]

			# Add paste assets to existing assets
			assign_assets = shot_assets + paste_assets.values()

			assetboxes.save_asset_mainfunction(page,
											   project_id = slectedShot['project_id'],
											   shot_id = slectedShot['id'],
											   assets = assign_assets,
											   auto_create = False,
											   commit = False,
											   refreshGui = False)

		#from qshot.sql.model import Asset
		#Asset.commit()


def pasteShotData(widget, source_shot, target_shot, vfx=False, tags_only=False):
	LOG.info('')
	import qshot.api.shot as api_shot
	api_shot.copy_shotdata(source_shot, target_shot, vfx, tags_only,
	                       copy_tasks=None,
	                       copy_notes=True,
	                       copy_asset_assignments=True,
	                       copy_versions=True,
	                       columns=None)


class ClearShotData(object):#(QtGui.Dialog):
	"""
	Remove breakdown data from shot - meaning all stuff we edit in the
	ShotForm panel - not editorial, tasks, etc.
	"""
	_debugMode = 'dev' in __file__
	_dry_run = False

	def __init__(self, operation, shots, widget, callback=None):
		self._operation = operation
		self._shots = shots
		self._shots_resolved = None
		self._undo = {}
		self._widget = widget
		self._running = False
		self._callback = callback

	def _resolve(self):
		self._shots_resolved = api.resolve('Shot', self._shots)

	def execute(self):
		LOG.info('')
		self._running = True

		if not self._shots_resolved:
			self._resolve()
		operation, shots = self._operation, self._shots_resolved

		for shot in shots:
			undo = self._undo.setdefault(shot.id, {})

			if operation==CLEAR_ASSETS:
				self.setattr(shot, 'assets', [])
				#undo['assets'] = shot.assets
				#if not self._dry_run:
				#	shot.assets = []
			else:
				if operation==CLEAR_ALL_SHOTDATA:
					self.setattr(shot, 'assets', [])
					#undo['assets'] = shot.assets
					#shot.assets = []

			if operation in (CLEAR_SHOTDATA, CLEAR_ALL_SHOTDATA, CLEAR_VFXDATA):
				for typ, key, default in [
					('main', 'sm_anim',         ''),
					('main', 'sm_camera',       ''),
					('main', 'sm_moco',         ''),
					('main', 'sm_notes',        ''),
					('main', 'sm_passes',       ''),
					('main', 'sm_rig',          ''),
					('main', 'sm_set',          ''),
					('main', 'time_of_day',     ''),
					('main', 'shotgroup_id',    None),

					('vfx', 'vfx_5k',            False),
					('vfx', 'vfx_backdrop',      False),
					('vfx', 'vfx_cg',            False),
					('vfx', 'vfx_chromakey',     False),
					('vfx', 'vfx_comp',          False),
					('vfx', 'vfx_deflicker',     False),
					('vfx', 'vfx_mattepainting', False),
					('vfx', 'vfx_prep',          False),
					('vfx', 'vfx_rigremoval',    False),
					('vfx', 'vfx_roto',          False),
					('vfx', 'vfx_setextension',  False),
					('vfx', 'vfx_tracking',      False),
					('vfx', 'sm_vfx',            ''),
					('vfx', 'sm_mattepaint'      '')]:
					if (CLEAR_ALL_SHOTDATA
						or (typ=='main' and CLEAR_SHOTDATA)
						or (typ=='vfx' and CLEAR_VFXDATA)):
						self.setattr(shot, k, default)
					#if shot[k] != default:
					#	undo[k] = shot[k]
					#	shot[k] = default
		if not self._dry_run:
			shots[0].commit()
		if self._callback:
			self._callback(self)

	def setattr(self, shot, column, default):
		undo = self._undo.setdefault(shot.id, {})
		current_value = shot[column]
		if current_value != default:
			if isinstance(current_value, list):
				undo[column] = (current_value[0].entity_type, [x.id for x in current_value])
			else:
				try:
					# Brute force attempt to store entity
					undo[column] = (current_value['entity_type'], current_value['id'])
				except:
					# nah, never mind
					undo[column] = current_value
			if not self._dry_run:
				shot[column] = default

	def undo(self):
		#self._resolve() # do it over again in case sessions has expired
		if not self._undo:
			return
		for shot_id, entries in self._undo.items():
			shot = api.resolve_one('Shot', shot_id)
			for colname, entry in entries.items():
				if isinstance(entry, list):
					#if isinstance(entry[1], (int, long)):
					entity = api.resolve_one(*entry)
					shot[colname] = entity
				else:
					#entities = m.TABLES[entry[0], m.TABLES.id.in_
					entities = api.resolve(*entry)
					shot[colname] = entities
		m.Shot.commit()
		if self._callback:
			self._callback(self)


	def report(self):
		op = self._operation
		msg = ['Cleared']
		if self._operation == CLEAR_ALL_SHOTDATA:
			msg.append('assets, breakdown and vfx data')
		elif op==CLEAR_ASSETS:
			msg.append('assets')
		elif op==CLEAR_SHOTDATA:
			msg.append('breakdown data')
		elif op==CLEAR_VFXDATA:
			msg.append('vfx data')
		else:
			raise KeyError(op)
		msg.append('from %i shot%s' % (len(self._shots), '' if len(self._shots)==1 else 's'))
		return ' '.join(msg)

	def show_popup(self, text='', timeout=None, closable=True):
		from qshot.qt.gpl.message import PopupMessageWidget
		text = self.report() + ' <a href="undo">Undo</a> <a href="close"><img src=":/icons/transparent.png"><img src=":/icons/close.png"><img src=":/icons/transparent.png"></a>'

		popup = self._popup = PopupMessageWidget(self._widget)
		popup.linkClicked.connect(lambda x: self._popup_link_clicked(x))
		popup.showMessage(text, timeout=timeout)

		wdg = self._widget#.gui.mainSplitter
		from qshot.qt import QtCore
		popup.updatePosition(QtCore.QPoint((wdg.x()+wdg.width()/2)-50, 0))

		# goddamnit, this was hard:
		#pos_x = (self._widget.width()/2)-(popup.width()/2)
		#globalPoint = self._widget.mapToGlobal(QtCore.QPoint(pos_x, 30))
		#windowPoint = self.window().mapFromGlobal(globalPoint)
		#popup.updatePosition(windowPoint)
		popup.show()

	def _popup_link_clicked(self, link):
		#self._log.debug(link)
		if link=='undo':
			self.undo()
		self._close()

	def _close(self):
		if hasattr(self, '_popup'):
			self._popup.close()
			self._popup.hide()
		self._running = False

def _refresh_gui_callback(cmd):
	if cmd._operation.startswith('paste') or cmd._operation.startswith('clear'):
		#assetboxes.clear(widget, [x['id'] for x in slected], refreshGui=True)
		#grid.gridUpdater.injectColumn2017(**updateArgs)
		cmd._widget.reloadPanels(reloadGrid=True)
		cmd._widget.repaint()

def _run_command(class_, *args, **kwargs):
	widget = kwargs.get('widget')
	if widget:
		import weakref
		widget.__dict__.setdefault('_commands2020', [])
		for cmd in widget._commands2020:
			if cmd._running:
				cmd._close()

	cmd = class_(callback=_refresh_gui_callback, *args, **kwargs)
	cmd.execute()
	txt = cmd.report()
	cmd.show_popup()

	if widget:
		widget._commands2020.append(weakref.proxy(cmd))
	return cmd

def clear_shotdata(operation, shots, widget):
	_run_command(ClearShotData, operation, shots, widget=widget)