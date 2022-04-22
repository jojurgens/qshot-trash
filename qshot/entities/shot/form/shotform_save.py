# -*- coding: utf-8-*-
"""This is still in use, but it's old shitcode that should be completely rewritten"""
from __future__ import print_function

import sys, time
import qshot
import qshot.config as CONFIG
import qshot.icons2 as qicons2
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.gpl.message  as message
from qshot import Path
import qshot.sql.model as m
import qshot.entities.shot.form.shotform_widgets as details_widgets
import qshot.gui.widgets.tagEditor as tagEditor2
import qshot.entities.shot.form.shotform_assetboxes as shotform_assetboxes
import pprint

from qshot import loggers
LOG = loggers.getLogger(__name__).debug

import qshot.config as CONFIG
RELOAD = CONFIG.debug['reload_details_scratch']

import qshot.ui.icons_gui.gui_qrc

class SaveError(Exception):
	pass

def save_assets_scratch(self, widget, asset_type, value):
	#TagEditor.tagListChanged.emit > AssetBox.assetBoxChanged.emit > AssetTab.assetBoxChanged.emit...
	#	Details.saveAssets > scratch.save_assets_scratch > assetboxes.save_asset_mainfunction()
	LOG('')
	if not self.gui.f_id.text():
		QtGui.QMessageBox.warning(widget, 'Has hecho algo mal',
		                          '-     No shot selected     -',
		                          QtGui.QMessageBox.Ok)
		return

	import qshot.entities.shot.form.shotform_assetboxes as assetboxes
	saved, created_new = assetboxes.save_asset_mainfunction(self,
	                                     project_id = self.config_page['project']['id'],
	                                     shot_id = int(self.gui.f_id.text()),
	                                     assets = value,
	                                     asset_type=asset_type)
	if not saved:
		#self.reloadPanels(reloadGrid=True)
		#self._loadShotForm(self.current_entity, force=True)
		self.setCursor(Qt.ArrowCursor)
		#self.gui.f_sm_puppet.takeTag(value)
		if self.current_entity.get('assets'):
			assetboxes.loadAssetBoxes(self, self.current_entity['assets'])
		_tagEditor_setFocus(widget)
		return

	if created_new:
		# Add assets that were created to completers
		self.form._setupCompleters(refresh=True)
	_tagEditor_setFocus(widget)


def save(self, widget, colname, value):
	LOG('')
	if not self.current_entity: # Bugfix #3484
		self.app18.show_error('No shot selected')
		return
	if 1:
		if self.setting_initial_values:
			return
		LOG(colname)
		self.setCursor(Qt.BusyCursor)
		if colname in ('sm_puppet', 'sm_prop_anim', 'location', 'assets_set',
		                   'sm_sets', 'sets', 'asset_other'):
			raise DeprecationWarning('old asset shitboxes')
		if colname.startswith('asset_'):
			asstype = colname.replace('asset_','').capitalize()
			save_assets(self, widget, asstype, value)
			self.setCursor(Qt.ArrowCursor)
			LOG('save done')
			return

		# Call grid._onDataChanged()
		if not self.gui.f_id.text():
			self.app18.gui.show_error('No shot selected')
			return

		if int(self.gui.f_id.text()) != self.current_entity['id']:
			raise Exception('id widget doesnt match current_entity')

		if not self.current_entity:
			self.app18.gui.show_warning('No shot loaded')

		# Do the actual saving and injects the updated data in the grid
		#def _onDataChanged(self, column, rows, value, caller='', highlight=False, hello=''):
		self.formGrid._onDataChanged(column = colname,
		                             rows = [{'entity_type': 'Shot',
		                                      'id': int(self.gui.f_id.text())}],
		                             value = value,
		                             highlight = True,
		                             hello = '30ied03',
		                             caller = 'details_scratch.save')
		name = ''
		cnf = self.pconfig
		config = cnf.CONFIG.get('f_'+colname, cnf.CONFIG.get('vfx_'+colname))
		if config:
			name = config.get('name')
		if not name:
			name = colname.split('sm_')[-1].split('_vfx_')[-1]
			name = name.capitalize().replace('_',' ')

		self.form.show_message(['Saved '+name])

		if hasattr(widget, 'afterSave'):
			widget.afterSave(value)

		try:
			print('Saved '+name, value)
		except:
			print('unicode error')
		self.setCursor(Qt.ArrowCursor)

		if colname=='time_of_day' and value not in cnf.TIME_OF_DAY:
			cnf.TIME_OF_DAY.append(value)

		if colname=='sm_mattepaint' and value not in cnf.MATTEPAINT:
			cnf.MATTEPAINT.append(value)

		# update sidebar filters tag combo
		if colname=='tagstr':
			# 2020-07-05 @tags-refactor/cleanup
			import qshot.gui.widgets.tagEditor as tageditor
			tageditor.application_refreshTagWidgets(self.app18, colname, self.current_entity,
													value.split(qshot.constants.TAG_SEPARATOR))


def _restorePreviousSelection(self):
	self.formGrid.reload(select_rows=[self.current_entity['id']])
	self.reloadPanels(reloadGrid=False)


def save_MULTI_SHITBANG(self, colname, ids, value):
	LOG('')
	data = []
	for id in ids:
		data.append({'entity_type': 'Shot', 'id': id})

	self.formGrid._onDataChanged(column = colname,
	                             rowdata = data,
	                             value = value,
	                             caller = 'details_scratch.save_MULTI_SHITBANG')
	name = self.formGrid.COLUMNS[colname]['nicename']
	try:
		if len(ids)==1:
			self.form.show_message(['Saved %s on 1 shot' % name])
		else:
			self.form.show_message(['Saved %s on %i shots' % (name, len(ids))])
	except Exception as err:
		print(err)

def wheelEvent(self, event):
	LOG('')
	# Cheap hack to ensure that anything currently being edited is saved
	self.gui.gridCombo.combo.setFocus()
	if event.modifiers() == Qt.ControlModifier:
		mouseDirection = ('down','up')[event.delta()>0]
		if mouseDirection=='down':
			self.formGrid.selectNext()
		else:
			self.formGrid.selectPrevious()

def _on_hotkey_pressed(self, hotkey):
	LOG('')
	qshot.RAISE_HELL('_on_hotkey_pressed')
	# Cheap hack to ensure that anything currently being edited is saved
	self.gui.gridCombo.combo.setFocus(True)
	if hotkey=='Ctrl+Left':
		self.formGrid.selectPrevious()
	else:
		self.formGrid.selectNext()

def copyPasteClear(self, operation, args=None):
	import shotform_actions as ac
	# should move this up up up
	slectedShots = self.formGrid.selectedData()

	if not slectedShots:
		self.app18.gui.show_warning('No shot loaded')
		return

	elif operation in (ac.PASTE_SHOTDATA,
					   ac.PASTE_BREAKDOWN,
					   ac.PASTE_VFXDATA,
					   ac.PASTE_TAGS):
		ac.copy_paste(operation, slectedShots, self, args)

	elif operation in (ac.CLEAR_ALL_SHOTDATA,
					   ac.CLEAR_BREAKDOWN,
					   ac.CLEAR_VFXDATA,
					   ac.CLEAR_ASSETS):
		ac.clear_shotdata(operation, slectedShots, self, args)

	elif operation in (ac.COPY_SHOTDATA,
					   ac.COPY_ASSETS,
					   ac.PASTE_ASSETS):
		ac.copy_paste(operation, slectedShots, self, args)
	else:
		raise KeyError('Unknown operation: %s' % operation)


def _tagEditor_setFocus(widget):
	LOG('')
	if hasattr(widget, 'createItem'):
		editItem = widget.createItem()
		if editItem:
			widget.setFocus()
			widget.setCurrentItem(editItem)
			widget.editItem(editItem)