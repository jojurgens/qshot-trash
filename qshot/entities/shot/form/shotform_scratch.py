# -*- coding: utf-8-*-
"""This is still in use, but it's old shitcode that should be completely rewritten"""

import sys, time
import qshot
import qshot.config as CONFIG
import qshot.icons2 as qicons2
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.gpl.message  as message
from qshot.lib.qpath import Path
import qshot.sql.model as m
import qshot.entities.shot.form.shotform_widgets as details_widgets
import qshot.gui.widgets.tagEditor as tagEditor2
import qshot.entities.shot.form.shotform_assetboxes as shotform_assetboxes
import pprint

from qshot.loggers2 import getLogger
_LOGNAME = 'gui.pages.details.scratch'
LOG = getLogger(_LOGNAME).debug

import qshot.config as CONFIG
RELOAD = CONFIG.debug['reload_details_scratch']

import qshot.ui.icons_gui.gui_qrc

class SaveError(Exception):
	pass


def _after_grid_selection_changed(self, view, rows):
	LOG('')
	if not rows:
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			self.PARENT_DETAILS_PAGE.clear() # breakpoint 2015-09-12
		elif hasattr(self, 'tab_details') and hasattr(self.tab_details, 'child_widget'):
			qshot.RAISE_HELL('self.solan_hacktab')
			self.solan_hacktab.page.GRID
		else:
			self.clear()
##		elif hasattr(self, 'tab_details') and hasattr(self.tab_details, 'child_widget'):
##			self.solan_hacktab.page.GRID

		return
	ITEMS = [r.treeItemx for r in rows] # emitIndexes - fastgrid
	selection_ids = [it.getRowCellValue('id') for it in ITEMS] # deprecated method, fix later

	if getattr(self, 'solan_hacktab', None):
		raise Exception('solan_hacktab')
		try:
			codes = [r.sourcedata['code'] for r in rows]
			right_rows = [e['id'] for e in self.solan_hacktab.page.ENTITY_LIST2
				          if e['code'] in codes]
			self.solan_hacktab.page.GRID.select_rows_by_id(right_rows,
				                                           emit_selection_changed=True)
		except:
			pass

	if self._parentPage:
		# Row was clicked on ShotDetails subpage. We're supposed to select the
		# corresponding row in the main grid, but that isn't working properly, so
		# we end up emptying the Details page grid. Just disable it for now -
		# syncing beween the main shotlist and the details page needs to be redone
		# completely.
		##self._parentPage.GRID.select_rows_by_id(selection_ids,
		##                                        emit_selection_changed=True)
		self.PARENT_DETAILS_PAGE._loadShotPanel(rows[0].sourcedata)
		pass
	else:
		#elif hasattr(self, 'tab_details') and hasattr(self.tab_details, 'GRID'):
		try:
			self.tab_details.GRID
		except:
			return # hack - ShotDetails not built yet
		other_side_selection = [x.get('id')['value']
		                         for x in self.tab_details.GRID.view3().getSelectedItems()]
		same_selection = sorted(selection_ids) == sorted(other_side_selection)
		if not same_selection:
			self.tab_details.GRID.select_rows_by_id(selection_ids, emit_selection_changed=False)

		# set-entity is called in other ways too, but we need this for the gridCombo
		# TODO: this will set the entity when page isnt visible, fix that (visibility)
		if len(rows)>1:
			self.tab_details.disable()
		else:
			self.tab_details._loadShotPanel(rows[0].sourcedata)

		# 3i93jd QuickScrub
		self._after_grid_selection_changed_DATA(view, rows,
		                                        thisSuckerIsCalledByDetailsTab=True)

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
		# todo: Restore previous, eh, no
		#self.reloadPanels(reloadGrid=True)
	_tagEditor_setFocus(widget)


def _tagEditor_setFocus(widget):
	LOG('')
	if hasattr(widget, 'createItem'):
		editItem = widget.createItem()
		if editItem:
			widget.setFocus()
			widget.setCurrentItem(editItem)
			widget.editItem(editItem)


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
			print 'Saved '+name, value
		except:
			print 'unicode error'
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

##	except Exception as err:
##		message = ('Failed to save data. A debug report has been sent to Jo.\n\n'
##		           'Please note that you should not switch shots until the latest\n'
##		           'asset assignment has been saved. \n'
##		           'If this problem continues, please restart Qshot.'
##		           '\n\nError: %s' % repr(err))
##		QtGui.QMessageBox.critical(self, 'Error', message,
##		                           QtGui.QMessageBox.Ok)
##		del(message)
##		self.reloadPanels(reloadGrid=True)
##
##		# raise --------------------------------
##		# add some extra debug stuff (RollBar etc)
##		_entity = self.current_entity['ID']
##		vaffel = dict((k,v) for k,v in self.__dict__.items()
##					  if isinstance(v, (basestring, int, long, float, bool)))
##		del(k,v)
##		raise SaveError, '%s (%s)' % (err.args[0], err.__class__.__name__), sys.exc_info()[2]


def _restorePreviousSelection(self):
	self.formGrid.reload(select_rows=[self.current_entity['id']])
	self.reloadPanels()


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
		print err




##def _refresh_tags_after_save(self, value):
##	LOG('')
##	import qshot.api.cache as api_cache
##	project_id = self.config_page['project']['id']
##	tags = api_cache.Tags.get('Shot', project_id)
##	saved_tags = [x for x in value.split('#') if x]
##
##	if any([x not in tags for x in saved_tags]) or not saved_tags:
##		# fetch tags from database
##		tags = api_cache.Tags.get('Shot', project_id, refresh=True)
##
##		# add tags to filterBox combo
##		combo = self.mainPage.sidebar.boxes['sm_misc'].f_tagstr
##		combo.blockSignals(True)
##		combo.clear()
##		combo.addItem('')
##		for tag in tags:
##			combo.addItem(tag)
##		combo.blockSignals(False)
##
##		# reset completer
##		try:
##			self.gui.f_tagstr.setCompleter(tags, 'Shot', caller='Details._setup_completers')
##		except:
##			print "FAIL: self.gui.f_tagstr.setCompleter"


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
	# Cheap hack to ensure that anything currently being edited is saved
	self.gui.gridCombo.combo.setFocus(True)
	if hotkey=='Ctrl+Left':
		self.formGrid.selectPrevious()
	else:
		self.formGrid.selectNext()

def copyPasteClear(self, operation):
	import shotform_actions as ac
	# should move this up up up
	currentShot = self.current_entity
	slectedShots = self.formGrid.selectedData()

	if operation==ac.COPY_SHOTDATA:
		if not slectedShots:
			self.app18.gui.show_warning('No shot loaded')
			return
		QtGui.QApplication.clipboard().setText('%s %s' % (ac.COPY_SHOTDATA_HACK, currentShot['id']))
		return

	elif operation in (ac.PASTE_SHOTDATA,
					   ac.PASTE_VFXDATA,
					   ac.PASTE_TAGS):
		text = QtGui.QApplication.clipboard().text()
		if not text.startswith(ac.COPY_SHOTDATA_HACK):
			self.app18.gui.show_warning('No shot in paste buffer')
			return
		source_shot_id = int(text.split(' ')[-1])
		ac.pasteShotData(self, source_shot_id,
						 current_shot,
						 tags_only = (operation==ac.PASTE_TAGS))

	elif operation in (ac.CLEAR_ALL_SHOTDATA,
					   ac.CLEAR_SHOTDATA,
					   ac.CLEAR_VFXDATA,
					   ac.CLEAR_ASSETS):
		ac.clearShotData(self, self.formGrid, operation)

	elif operation in (ac.COPY_ASSETS,
					   ac.PASTE_ASSETS):
		#ac.copyPasteAssets(operation, slectedShots, self.window())
		ac.copyPasteAssets(self.PANELS, self.formGrid, operation)
	else:
		raise KeyError('Unknown operation: %s' % operation)

	if operation.startswith('paste') or operation.startswith('clear'):
		#assetboxes.clear(widget, [x['id'] for x in slected], refreshGui=True)
		self.reloadPanels()
		self.repaint()
