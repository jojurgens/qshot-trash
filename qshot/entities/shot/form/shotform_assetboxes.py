# -*- coding: utf-8-*-
"""This is still in use, but it's old shitcode that should be completely rewritten"""

import time, warnings
import qshot
from qshot import api
from qshot.qt import Qt, QtGui as qg, QtCore as qc
from qshot.qt import Qt, QtGui, QtCore
import qshot.sql.model as m
import qshot.qt.projexui.xmultitagedit as xmultitagedit
from qshot.config._stupid_gui_config import COLORS
import qshot.qt.qthelpers as qth
import qshot.gui.pages.entity_page

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

class AssetTab(QtGui.QWidget):
	""" The asset ab is still part of the main gui, but we're gradually spliting
	it out to it's own class, rather than havingg everything under the Form
	class"""
	pass

class AssetBox(QtGui.QWidget):
	def __init__(self, parent):
		QtGui.QWidget.__init__(self, parent)
		self.setMouseTracking(True)
		self._inited = False
		#self.assetType = self.whatsThis()
		#if not self.whatsThis():
		#	raise Exception('Asset type not set')

	def setup(self, assets):
		self.headerLabel = self.getWidget('headerLabel')
		self.selectCombo = self.getWidget('selectCombo')
		self.pasteAssets = self.getWidget('pasteAsset')
		self.clearAssets = self.getWidget('clearAssetBox')
		self._inited = True

		combo = self.selectCombo
		combo.view().setMinimumWidth(200)
		combo.blockSignals(True)
		combo.clear()
		combo.addItem('')
		##comboModel=self.combo.model()
		##for i in range(3):
		##	item = QtGui.QStandardItem(str(i))
		##	comboModel.appendRow(item)
		##	self.combo.setItemData(i,'MY DATA' + str(i))

		for ass in assets:
			combo.addItem(ass['code'])
		self.setInactive()

	_setupAssetBox = setup

	def getWidget(self, prefix):
		widget = [w for w in self.children() if w.objectName().startswith(prefix)]
		if not widget:
			raise KeyError(prefix)
		return widget[0]

	def setActive(self, state=True):
		self.selectCombo.setVisible(state)
		self.pasteAssets.setVisible(state)
		self.clearAssets.setVisible(state)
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


def loadAssetBoxes(self, assets):
	LOG.debug(','.join([x['code'] for x in assets]))
	from shotform import NEW_SABEL_UI, _ASSET_TYPES
	app = getattr(self, 'app18', getattr(self, 'APP', None))

	if app.page().project['code'] in NEW_SABEL_UI:
		assets_by_type = dict((x,[]) for x in _ASSET_TYPES)
		for ass in assets:
			asstype = ass['type'].lower()
			if asstype in assets_by_type:
				assets_by_type[ass['type'].lower()].append(ass['code'])

		for asstype in _ASSET_TYPES:
			widget = getattr(self.gui, 'f_asset_'+asstype, None)
			if not widget is None:
				assets = assets_by_type.get(asstype)
				if assets:
					widget = getattr(self.gui, 'f_asset_'+asstype)
					widget.setValue(assets_by_type[asstype])
					widget._defaultValue = qshot.constants.TAG_SEPARATOR.join(assets_by_type[asstype])
				else:
					widget.clear()
					widget._defaultValue = ''
	else:
		# Old shit gui
		assets_by_type = {'char':[], 'prop': [], 'set':[], 'other': []}
		for x in assets:
			asstype = x['type'].lower()
			# goddamn monkey cant name things right
			if 'prop' in asstype:
				asstype = 'prop'
			elif asstype in ('sets','set'):
				asstype = 'set'
			elif asstype == 'char':
				asstype = 'char'
			elif asstype in ('delete', 'removed'):
				continue
			else:
				asstype = 'other'
			assets_by_type[asstype].append(x['code'])

		if hasattr(self.gui, 'f_sm_puppet'):
			self.gui.f_sm_puppet.setValue(assets_by_type.get('char'))
			self.gui.f_sm_prop_anim.setValue(assets_by_type['prop'])
			if hasattr(self.gui, 'f_assets_set'):
				self.gui.f_assets_set.setValue(assets_by_type['set'])
			if hasattr(self.gui, 'f_sets'):
				self.gui.f_sets.setValue(assets_by_type['set'])
			else:
				if assets_by_type['set']:
					qth.setValue2(self.gui.f_location, assets_by_type['set'][0])
				else:
					qth.setValue2(self.gui.f_location, '')
			if hasattr(self.gui, 'f_asset_other'):
				self.gui.f_asset_other.setValue(assets_by_type['other'])


# Nice idea: but not gonna use it now - different asset boxes per asset type,
# using obujectName tag


"""
def setValue_assetBoxes_ODD(self, assets):
	asset_types = set([x['type'].lower() for x in assets])
	asset_types = dict((x,[]) for x in asset_types)
	asset_widgets = {}
	for widget in [x for x in self.form.widgets().values()
	                if x.whatsThis().startswith('asset:')]:
		asstype = widget.whatsThis().lower().split(':')[1]
		asset_widgets[asstype] = widget

	for x in assets:
		asset_types[x['type'].lower()].append(x)

	if asset_types:
		for asstype, widget in asset_widgets.items():
			if asstype in asset_types:
				ass_strings = [x['code'] for x in asset_types[asstype]]
				widget.setValue(ass_strings)
			else:
				widget.clear()
	else:
		for widget in asset_widgets.values():
			widget.clear()




"""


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
		parent.reloadPanels()#injectColumn = {'assets', refreshData}, highlight=True)

	return True


def save(parent, project_id, shot_id, assets, asset_type='', auto_create=True,
         refreshGui=True, **swallow):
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
		parent.reloadPanels()


##def afterSave(widget, controller):
##	if hasattr(widget, 'current_entity'):
##		# Clear Details.current_entity, so that when set_entity() is called, it will
##		# reload the gui for current entity
##		widget.current_entity = None
##
##	# Make the grid emit selectionChanged, which will force reloading entity in gui everywhere
##	controller.viewManager.currentView._emit_ALL_sele ctionChanged()


##def menu_copy_assets(menu):
##	assetcodes = [x['code'] for x in menu.first.sourcedata['assets']]
##	qg.QApplication.clipboard().setText(','.join(assetcodes))
##
##def copy_assets(slected):
##	assetcodes = [x['code'] for x in menu.first.sourcedata['assets']]
##	qg.QApplication.clipboard().setText(','.join(assetcodes))
##
##
##def menu_paste_assets(menu):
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
##		    commit = False)
##	from qshot.sql.model import Asset
##	Asset.commit()
##
##def menu_clear_assets(menu):
##	reply = qg.QMessageBox.question(menu, "Remove assets from shot",
##	                                'Do you want to remove puppets, set and prop from the selected shots?',
##	                                qg.QMessageBox.Ok | qg.QMessageBox.Cancel,
##	                                qg.QMessageBox.Ok)
##	if reply==qg.QMessageBox.Ok:
##		shot_ids = [x['id'] for x in menu.selectedEntities()]
##		shots = m.Shot.find(m.Shot.id.in_(shot_ids))
##		for s in shots:
##			s.assets = []
##		m.Shot.commit()
##		menu.parent().topLevelWidget().currentPage().pageGrid.reload()
##
##
##
##
def shotPanel_copy_assets(shotPanel):
	qshot.RAISE_HELL('This IS used')
	assetcodes = [x['code'] for x in menu.first.sourcedata['assets']]
	qg.QApplication.clipboard().setText(','.join(assetcodes))


def __shotPanel_paste_assets(shotPanel):
	qshot.RAISE_HELL('This IS used')
	assets = qg.QApplication.clipboard().text().split(',')
	for shot in menu.selectedEntities():
		assets_on_shot = [x['code'] for x in shot.get('assets', [])]
		assets_on_shot.extend(assets)
		assets_on_shot = list(sorted(assets_on_shot))
		save(menu.parent().topLevelWidget().currentPage(),
			project_id = shot['project_id'],
			shot_id = shot['id'],
			assets = assets_on_shot,
			auto_create = False,
		    commit = False)
	from qshot.sql.model import Asset
	Asset.commit()

def shotPanel_clear_assets(shotPanel):
	qshot.RAISE_HELL('This IS used')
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



def afterDelegateSetValue(view, tags):
	qshot.RAISE_HELL('This IS used')
	return
	boxes = view.topLevelWidget().currentPage().sidebar.boxes
	if 'tags' not in boxes:
		return
	box = boxes['tags']
	currentTags = box.listWidget.values
	currentTagsLen = len(currentTags)
	#if any([t not in currentTags for t in tags]):
	for t in tags:
		currentTags.append(t)
	currentTags = sorted(set(currentTags))
	if len(currentTags) != currentTagsLen:
		# this won't remove tags
		view.topLevelWidget().currentPage().sidebar.boxes['tags'].load(currentTags)