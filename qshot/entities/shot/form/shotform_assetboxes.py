# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import

"""This is still in use, but it's old shitcode that should be completely rewritten"""

import time, warnings
import qshot
from qshot import api
from qshot.qt import Qt, QtGui as qg, QtCore as qc
from qshot.qt import Qt, QtGui, QtCore
import qshot.sql.model as m
import qshot.qt.projexui.xmultitagedit as xmultitagedit
import qshot.gui.widgets.tagEditor
from qshot.config._stupid_gui_config import COLORS
import qshot.qt.qthelpers as qth
import qshot.gui.pages.entity_page


from qshot import loggers
LOG = loggers.getLogger(__name__)

class AssetTab(QtGui.QWidget):
	""" The asset tab is still part of the main gui, but we're gradually spliting
	it out to it's own class, rather than having everything under the Form
	class"""
	assetBoxChanged = QtCore.Signal(QtGui.QWidget, unicode, list)
	copyPasteClear = QtCore.Signal(str, dict)

	def __init__(self, parent=None):
		QtGui.QWidget.__init__(self, parent)
		self._blockSignals = False

	_setupAssetBox = lambda slf, *x: slf.setup(*x)
	def setup(self, form):
		self.DADDY = form.daddy
		self.boxes = {}
		for w in form.gui.__dict__.values():
			if isinstance(w, AssetBox):
				assetType = w.whatsThis()
				if not assetType:
					raise Exception('Asset type has not been set on box %s' % w.objectName())
				self.boxes[assetType] = w

		assets = form.pconfig.get_assets(form.daddy.projectname) # hack

		self.assets_by_code = dict((ass['code'], ass) for ass in assets)
		assets_by_type = self._assets_by_type = {}
		for ass in assets:
			k = ass['type'].lower()
			if not k.lower().startswith('z') and 'test' not in k.lower():
				assets_by_type.setdefault(k, [])
				assets_by_type[k].append(ass)


		import qshot.entities.shot.form.shotform_actions as ac
		form.gui.copyAssetButton.clicked.connect(lambda:  self.copyPasteClear.emit(ac.COPY_ASSETS, {}))
		form.gui.pasteAssetButton.clicked.connect(lambda: self.copyPasteClear.emit(ac.PASTE_ASSETS, {}))
		form.gui.clearAssetButton.clicked.connect(lambda: self.copyPasteClear.emit(ac.CLEAR_ASSETS, {}))

		for typ, box in self.boxes.items():
			if not box._inited:
				assets = assets_by_type.get(typ, [])
				box._setupAssetBox(typ, assets)
				box.assetBoxChanged.connect(self.boxChanged)
				box.assetBoxClear.connect(
				    lambda assetType: self.copyPasteClear.emit(ac.CLEAR_ASSETS, {'asset_type': assetType}))
				box.assetBoxPaste.connect(
				    lambda assetType: self.copyPasteClear.emit(ac.PASTE_ASSETS, {'asset_type': assetType}))


	def boxChanged(self, box, assetType, *x):
		assets = [ass['code'] for ass in self.getAssets()]
		self.assetBoxChanged.emit(box, assetType, assets)

	def getAssets(self):
		assets = []
		for box in self.boxes.values():
			isinstance(box, AssetBox)
			tags = box._getBoxAssets()
			assetEntries = []
			for ass in tags:
				if ass in self.assets_by_code:
					assetEntries.append(self.assets_by_code[ass])
				else:
					# We'll ask user whether she wants to create this as a new asset
					assetEntries.append({'code': ass, 'id': None, 'type': box.assetType})
			assets.extend(assetEntries)
		return assets

	def setAssets(self, assets):
		LOG.debug(','.join([x['code'] for x in assets]))

		assets_by_type = dict((ass['type'].lower(),[]) for ass in assets)
		[assets_by_type[ass['type'].lower()].append(ass) for ass in assets]

		for typ, box in self.boxes.items():
			isinstance(box, AssetBox)
			if assets_by_type.get(typ):
				box.tagEditor.setTags([ass['code'] for ass in assets_by_type[typ]])
				#box.tagEditor.setTags([ass for ass in assets_by_type[typ]])
			else:
				box.tagEditor.clear()

	#def pasteAllAssets(self):
	#	byType = dict((ass['type'], ass) for ass in self._copiedAssets)
	#	for ass in self._copiedAssets:
	#		byType[ass['type']].append(ass['code'])
	#	for assType, assets in byType.items():
	#		box[assType].tagEditor.setTags(assets)

	##def ____connect_copyPasteButtons(self):
	##	return
	##	contr = self.daddy.controller()
	##	if hasattr(self.gui, 'puppet_copy'):
	##		self.gui.puppet_copy.clicked.connect(
	##			lambda *x: shotform_actions.copyPasteAssets(self.daddy.PANELS, contr, 'copy_assets'))
	##		self.gui.puppet_paste.clicked.connect(
	##			lambda *x: shotform_actions.copyPasteAssets(self.daddy.PANELS, contr, 'paste_char'))
    ##
	##	for typ in _ASSET_TYPES:
	##		if hasattr(self.gui, typ+'_copy'):
	##			copy, paste = getattr(self.gui, typ+'_copy'), getattr(self.gui, typ+'_paste')
	##			copy.clicked.connect(
	##			    lambda *x: shotform_actions.copyPasteAssets(self.daddy.PANELS, contr, 'copy_assets'))
	##			paste.clicked.connect(
	##			    partial(shotform_actions.copyPasteAssets, self.daddy.PANELS, contr, 'paste_' + typ))
	##			if qshot.DEV:
	##				copy.setToolTip(copy.toolTip()+'\ncopy_assets/paste_'+typ)


	##def ____pasteAllAssets(shotPanel):
	##	qshot.RAISE_HELL('This IS used')
	##	assets = qg.QApplication.clipboard().text().split(',')
	##	for shot in menu.selectedEntities():
	##		assets_on_shot = [x['code'] for x in shot.get('assets', [])]
	##		assets_on_shot.extend(assets)
	##		assets_on_shot = list(sorted(assets_on_shot))
	##		save(menu.parent().topLevelWidget().currentPage(),
	##			project_id = shot['project_id'],
	##			shot_id = shot['id'],
	##			assets = assets_on_shot,
	##			auto_create = False,
	##			commit = False)
	##	from qshot.sql.model import Asset
	##	Asset.commit()

	def ____clearAllAssets(shotPanel):
		reply = qg.QMessageBox.question(menu, "Remove assets from shot",
										'Do you want to remove puppets, set and prop from the selected shots?',
										qg.QMessageBox.Ok | qg.QMessageBox.Cancel,
										qg.QMessageBox.Ok)
		if reply==qg.QMessageBox.Ok:
			shot_ids = [x['id'] for x in menu.selectedEntities()]
			shots = m.Shot.find(m.Shot.id.in_(shot_ids))
			for s in shots:
				s.assets = []
			m.Shot.commit()
			menu.parent().topLevelWidget().currentPage().pageGrid.reload()

	def clear(self):
		if not hasattr(self, 'boxes'):
			# gui not completely built yet
			return
		for box in self.boxes.values():
			box._clearAssetBox()
	_clearAssetTab = clear


class AssetBox(QtGui.QWidget):
	assetBoxChanged = QtCore.Signal(QtGui.QWidget, unicode, list)
	assetBoxClear = QtCore.Signal(str)
	assetBoxPaste = QtCore.Signal(str)

	def __init__(self, parent):
		QtGui.QWidget.__init__(self, parent)
		self.setMouseTracking(True)
		self._inited = False

	def _comboAddAsset(self, *x):
		comboValue = self.selectCombo.currentText()
		if comboValue:
			self.tagEditor.addTag(comboValue)

	def assets(self):
		tags = self.tagEditor.tags()
		return tags
	_getBoxAssets = assets

	def setup(self, assetType, assets):
		if self._inited:
			return
		if not self.whatsThis():
			raise Exception('Asset type not set')

		self.assetType = assetType
		self._inited = True

		self.headerLabel = self.getWidget('headerLabel')
		self.selectCombo = self.getWidget('selectCombo')
		self.pasteButton = self.getWidget('pasteAsset')
		self.clearButton = self.getWidget('clearAssetBox')
		self.tagEditor   = self.getWidget('tagEditor')

		isinstance(self.headerLabel, QtGui.QLabel)
		isinstance(self.selectCombo, QtGui.QComboBox)
		isinstance(self.pasteButton, QtGui.QPushButton)
		isinstance(self.clearButton, QtGui.QPushButton)
		isinstance(self.tagEditor,   tagEditor.TagEditor1)
		# .......................................................................

		# setup tag editor (the main bunny)
		self.tagEditor = self.getWidget('tagEditor')
		isinstance(self.tagEditor, qshot.gui.widgets.tagEditor.TagEditor1)

		if qshot.gui.widgets.tagEditor.BETA1 and not qshot.gui.widgets.tagEditor.KENNETHCRASH:
			def callback(widget, tags): # compatibility hack
				taglist = tags.split(tagEditor.SEPARATOR)
				self.assetBoxChanged.emit(self, assetType, taglist)

			self.tagEditor.valueChanged.connect(callback)

			assetNames = [x['code'] for x in assets
			              if x['type'].lower()==assetType.lower()]
			self.tagEditor.setCompleter(words=assetNames)
		else:
			self.tagEditor.tagListChanged.connect(
				lambda tags: self.assetBoxChanged.emit(self, assetType, tags))

			self.tagEditor.setCompleterClass(AssetCompleter,
				                             assetType=assetType,
				                             assets=assets)
		# .......................................................................

		# Setup combo
		combo = self.selectCombo
		combo.view().setMinimumWidth(200)
		combo.clear()
		combo.addItem('')

		def swallow(*x):
			pass
		#combo.wheelEvent = swallow # otherwise we risk adding everything just by scrolling!
		##	item = QtGui.QStandardItem(str(i))
		##	self.combo.model().appendRow(item)
		##	self.combo.setItemData(i,'MY DATA' + str(i))

		for ass in assets:
			combo.addItem(ass['code'])
		combo.currentIndexChanged.connect(self._comboAddAsset)
		# .......................................................................

		# Paste/Clear button
		self.clearButton.clicked.connect(lambda: self.assetBoxClear.emit(self.assetType))
		self.pasteButton.clicked.connect(lambda: self.assetBoxPaste.emit(self.assetType))

		self.setInactive()

	_setupAssetBox = setup

	def clear(self):
		self.tagEditor.clear(blockSignals=True)
	_clearAssetBox = clear

	def getWidget(self, prefix):
		widget = [w for w in self.children() if w.objectName().startswith(prefix)]
		if not widget:
			raise KeyError(prefix)
		return widget[0]

	def setActive(self, state=True):
		self.selectCombo.setVisible(state)
		self.pasteButton.setVisible(state)
		self.clearButton.setVisible(state)
		if state:
			self.headerLabel.setStyleSheet('color: rgb(0, 170, 255)')
		else:
			self.headerLabel.setStyleSheet('color: rgb(200, 200, 200)')

	def setInactive(self):
		self.setActive(False)

	def enterEvent(self, event):
		self.setActive()
		QtGui.QWidget.enterEvent(self, event)

	def leaveEvent(self, event):
		#pos = QtGui.QCursor.pos()
		#self.visibleRegion()
		#if not self.underMouse():
		#	self.setActive(False)
		pos = QtGui.QCursor.pos()
		pos = self.mapFromGlobal(pos)
		if not self.rect().contains(pos):
			self.setActive(False)
		QtGui.QWidget.leaveEvent(self, event)


import qshot.gui.widgets.tagEditor as tagEditor
if not tagEditor.BETA1 or tagEditor.KENNETHCRASH:
	##class AssetCompleter(tagEditor.TagCompleter4):
	##	def __init__(self, assetType, assets, parent):
	##		words = [x['code'] for x in assets if x['type'].lower()==assetType.lower()]
	##		tagEditor.TagCompleter4.__init__(self, words, parent) # super
	##else:
	class AssetCompleter(tagEditor.Completer):
		def __init__(self, words, parent, APP, assetType, assets):
			words = [x['code'] for x in assets if x['type'].lower()==assetType.lower()]
			tagEditor.Completer.__init__(self, words, parent, APP) # super


def clear(parent, shot_ids, commit=True, refreshGui=True):
	LOG.info('')
	reply = qg.QMessageBox.question(parent,
	                                "Remove assets from shot",
	                                'Do you want to remove the puppets, set and props from the selected shots?',
	                                qg.QMessageBox.Ok | qg.QMessageBox.Cancel,
	                                qg.QMessageBox.Ok)
	if reply==qg.QMessageBox.Cancel:
		return

	shots = m.Shot.find(m.Shot.id.in_(shot_ids))
	refreshData = {}
	for s in shots:
		s.assets = []
		refreshData[s.id] = []
	if commit:
		m.Shot.commit()

	self.grid.gridUpdater.injectColumn2017('assets', refreshData, 'shotform_assetboxes.clear', highlight=True)
	if refreshGui:
		parent.reloadPanels(reloadGrid=False)#injectColumn = {'assets', refreshData}, highlight=True)

	return True


def save_asset_mainfunction(parent, project_id, shot_id, assets, asset_type='', auto_create=True,
							refreshGui=True, **swallow):
	# ToDo. This stuff should be moved to assetBox itself maybe?
	# With signals to main gui for showing dialogs and refreshing list?
	# This receives complete list of all assets, but also asset_type for the box that was changed.
	#  Tis is so we can create a new asset of the correct type. It's pretty clumsy - will figure out a better way later

	"""
	TagEditor1.tagListChanged.emit > AssetBox.assetBoxChanged.emit > AssetTab.assetBoxChanged.emit...
		Details.saveAssets > scratch.save_assets_scratch > assetboxes.save_asset_mainfunction()
	"""
	LOG.info('')
	tm = time.time()
	from qshot.sql.helpers import execute

	if not assets:
		SHOT = m.Shot.find_one(m.Shot.id==shot_id)
		SHOT.assets = []
		SHOT.commit()
		_refrshGuiAfterSave(SHOT, shot_id, parent, refreshGui)
		return True, None

	if not isinstance(assets[0], basestring):
		assets = [x['code'] for x in assets]
	asset_str = "'%s'" % ("','".join(assets))

	query = ("SELECT id,code FROM Asset WHERE project_id=%s AND code IN (%s)" \
	         % (project_id, asset_str))
	db_assets = [x['code'].lower() for x in api.execute_query(query)]
	missing = [x for x in assets if x.lower() not in db_assets]
	exists  = [x for x in assets if x.lower() in db_assets]

	created_assets = False
	if missing:
		misssing_strs = ["'%s'" % x for x in missing]
		if not auto_create:
			if parent:
				qg.QMessageBox.critical(getattr(parent, 'widget', parent), 'Error',
				                        "No asset named %s exists." % " or ".join(misssing_strs),
				                        qg.QMessageBox.Ok)
				return
			raise qshot.exc.DatabaseError('Unknown asset(s): %s'+missing)

		if parent:
			message = ("No asset named %s exists. Do you want to create %s now?"
			           % (" or ".join(misssing_strs), ['it','them'][len(missing)>1]))
			reply = qg.QMessageBox.question(parent, "Unknown Asset", message,
			                            qg.QMessageBox.Ok | qg.QMessageBox.Cancel,
			                            qg.QMessageBox.Ok)
			if reply == qg.QMessageBox.Cancel:
				return None, False

		#from qshot.gui.create_entities import CreateAsset
		from qshot.sql.model import Asset, Project
		project = Project.find_one(Project.id==project_id)
		asset_type = asset_type.lower().replace('asset_','').capitalize()
		import qshot.gui.create_entities as cr

		for code in missing:
			createDialog = cr.DialogWrapper(parent, parent.app18, 'Asset',
			                                project=project_id,
			                                closeWhenDone=True,
			                                entityData = {'code': code,
			                                              'type': asset_type})
			createDialog.exec_()
			##			#ass = Asset(code=code, project=project, type=asset_type)
			##			#ass.add_to_session()
			##		#if commit:
			##		#	Asset.commit()
		created_assets = True

	# Assign assets to shot. If we created a new one AND renamed it in CreateAsset
	# dialog, it won't show up here. But fix that another time.
	SHOT = m.Shot.find_one(m.Shot.id==shot_id)
	ASSETS = m.Asset.find(m.Asset.project_id==project_id,
	                      m.Asset.code.in_(assets))
	SHOT.assets = ASSETS
	m.Shot.commit()

	_refrshGuiAfterSave(SHOT, shot_id, parent, refreshGui)
	return True, created_assets

def _refrshGuiAfterSave(SHOT, shot_id, parent, refreshGui):
	LOG.debug('')
	updateArgs = dict(key = 'assets',
	                  new_data = {shot_id: [x.extract() for x in SHOT.assets]},
	                  caller = 'shotform_assetboxes.save',
	                  highlight = True)
	isinstance(parent, qshot.gui.pages.entity_page.EntityPage) # ide helper

	try:
		grid = parent.PANELS._detailsGrid()
	except AttributeError:
		grid = parent.mainPage.PANELS._detailsGrid()

	grid.gridUpdater.injectColumn2017(**updateArgs)
	grid.VIEW.repaint()
	if refreshGui:
		parent.reloadPanels(reloadGrid=False)


##def afterSave(widget, controller):
##	if hasattr(widget, 'current_entity'):
##		# Clear Details.current_entity, so that when set_entity() is called, it will
##		# reload the gui for current entity
##		widget.current_entity = None
##
##	# Make the grid emit selectionChanged, which will force reloading entity in gui everywhere
##	controller.viewManager.currentView._emit_ALL_sele ctionChanged()