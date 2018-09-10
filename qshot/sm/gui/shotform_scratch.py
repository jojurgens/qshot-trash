# -*- coding: utf-8-*-
import sys, time
import qshot
import qshot.config as CONFIG
import qshot.icons2 as qicons2
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.gpl.message  as message
from qshot.lib.qpath import Path
import qshot.sql.model as m
import qshot.sm.gui.shotform_widgets as details_widgets
import qshot.gui.tagEditor2 as tagEditor2
import pprint

from qshot.loggers import register_logger
_LOGNAME = 'gui.pages.details.scratch'
LOG = register_logger(_LOGNAME).debug

import qshot.config as CONFIG
RELOAD = CONFIG.debug['reload_details_scratch']

import qshot.ui.icons_gui.gui_qrc

class SaveError(Exception):
	pass
##import qshot.qt
##class OddStatefulSplitter(QtGui.StatefulSplitter):
##	__debug   = qshot.loggers.register_logger(_LOGNAME+'.SplitterHandle').debug
##	_UI_HACK_HAHAHAHAHAHA_ = 'OH MY GOD HOW MUCH DO I SUCK'

##def resizeButtFucker(self):
##	w,h = self.width(), self.height()-10
##
##
####	w,h = self.rect().width(), self.rect().height()-10
####	w,h = self.viewport().width(), self.viewport().height()
####	w,h = self.viewport().width(), self.viewport().height()
##
##	#vis = self.visibleRegion().boundingRect()
##	#w,h = vis.width(), vis.height()
##	h2 = int(w / 1.777777)
##	if h2 > h:
##		w2 = int(h * 1.777777)
##		#print '@2w/h: %i/%i - w2/h2: %i/%i  -- rz: %ix%i' % (w,h,w2,h2,w2, h)
##		self.thumbSucker.resize(w2, h)
##		self.thumbSucker.setMaximumWidth(w2)
##		self.thumbSucker.setMaximumHeight(h)
##		#self.thumbSucker.setIconSize(QtCore.QSize(w2, h))
##	else:
##		#print 'FUCK YOUR UGLY FACE',  w, h
##		self.thumbSucker.resize(w, h2)
##	self.resized.emit()

##def _delayedResizeEvent(self):
##	if self.webView.isVisible():
##		#if QtGui.QApplication.mouseButtons() != Qt.LeftButton:
##		self.webView.set_webview(None, True)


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
		self.PARENT_DETAILS_PAGE.set_entity(rows[0].sourcedata)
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
			self.tab_details.set_entity(rows[0].sourcedata)

		# 3i93jd QuickScrub
		self._after_grid_selection_changed_DATA(view, rows,
		                                        thisSuckerIsCalledByDetailsTab=True)


def setValue_assetBoxes(self, assets):
	LOG(','.join([x['code'] for x in assets]))

	if self.app18.projectname=='sabeltann':
		assets_by_type = dict((x,[]) for x in ('char','prop','set',
		                                       'setdress','vfx','vehicle'))
		for ass in assets:
			asstype = ass['type'].lower()
			if asstype in assets_by_type:
				assets_by_type[ass['type'].lower()].append(ass['code'])

		for asstype in ('char','prop','set','setdress','vfx','vehicle'):
			widget = getattr(self.gui, 'f_asset_'+asstype)
			assets = assets_by_type.get(asstype)
			if assets:
				widget = getattr(self.gui, 'f_asset_'+asstype)
				widget.setValue(assets_by_type[asstype])
				widget._defaultValue = '#'.join(assets_by_type[asstype])
			else:
				widget.clear()
				widget._defaultValue = ''
	else:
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

def load_shitbang(self, data):
	LOG('')
	raise Exception('load_shitbang')
	if not self.isVisible():
		return
	daddy_filters = self.parent_page.get_filters('load_shitbang')
	if daddy_filters.get('fancyfilters') or daddy_filters.get('text_search'):
		shotnames = [s['code'] for s in self.parent_page.ENTITY_LIST2]
		self.page.load({'fancyfilters': ['code','is', shotnames]})
		return

	if not daddy_filters.get('sequences'):
		self.page.clear()
		return

	from qshot.sql.model import Sequence
	seqs = [q['code'] for q in daddy_filters['sequences']]
	seqss = Sequence.find(Sequence.projectname==self.other_project['code'],
                          Sequence.code.in_(seqs))
	if seqss:
		self.page.load({'sequences': [q.extract() for q in seqss]})
	else:
		self.page.clear()


def save_assets(self, widget, asset_type, value):
	LOG('')
	if not self.gui.f_id.text():
		QtGui.QMessageBox.warning(widget, 'Has hecho algo mal',
		                          '-     No shot selected     -',
		                          QtGui.QMessageBox.Ok)
		return
	assets = [tag for widget in self.form.widgets().values()
	          if isinstance(widget, tagEditor2.Editor2)
	          for tag in widget.tags()]

	assets2 = []
	for widget in [w for w in self.form.widgets().values()
	               if isinstance(w, tagEditor2.Editor2)]:
		assets2.extend(widget.tags())
	assert assets == assets2
# Old stop motion movies - fix later
##	# Need to pass all assets to save function, so gather'em up
##	assets = self.gui.f_sm_puppet.tags() +  self.gui.f_sm_prop_anim.tags()
##	if hasattr( self.gui, 'f_asset_other'):
##		assets.extend(self.gui.f_asset_other.tags())
##	if hasattr(self.gui, 'f_sets'):
##		assets.extend(self.gui.f_sets.tags())
##	else:
##		if hasattr(self.gui, 'f_assets_set'):
##			assets.extend(self.gui.f_assets_set.tags())
##		else:
##			assets.append(self.gui.f_location.currentText())
##	assets = [x for x in assets if x]
##
##
##	# if user entered a NEW name into the box, we need to create an asset of
##	# that type, so figure out the type based on which box user typed into
##	asset_type = {'sm_puppet': 'Char',
##	              'sm_prop_anim': 'Prop',
##	              'assets_set': 'Set',
##	              'sets': 'Set',
##	              'asset_other': 'UNKNOWN TYPE, PLEASE FIX',
##	              'location': 'Set'}[colname]

	# Do save (and create new assest if user wants to)
	import qshot.sm.gui.shotform_assetboxes as assetboxes
	saved, created_new = assetboxes.save(self,
	                                     project_id = self.config_page['project']['id'],
	                                     shot_id = int(self.gui.f_id.text()),
	                                     assets = assets,
	                                     asset_type=asset_type)
	if not saved:
		#self.reloadPanels(reloadGrid=True)
		#self.set_entity(self.current_entity, force=True)
		self.setCursor(Qt.ArrowCursor)
		#self.gui.f_sm_puppet.takeTag(value)
		if self.current_entity.get('assets'):
			setValue_assetBoxes(self, self.current_entity['assets'])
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
			print 'TAGED focus'
		else:
			'TAGED wtf focus'



# TODO: look at user_details_save; only setting changed values etc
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
			self.app18.gui.tags_updated(colname, self.current_entity, value.split('#'))
			#self.gui.f_tagstr.setCompleter(tags, 'Shot', caller='Details._setup_completers')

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


def Form_copy_solan_data(self, entities=None):
	entities = entities or self.mainPageGrid.views().getSelected()
	for ent in entities:
		if not isinstance(ent, dict):
			ent = ent.sourcedata

		id   = ent['id']
		code = ent['code']
		from qshot.sql.model import Shot
		this = Shot.find_one(Shot.id==id)
		other = Shot.find(Shot.projectname=='solan2', Shot.code==code)

		if other:
			other = other[0]
			keys, skip = [],[]
			keys = sorted([k for k in other.columns() if k.startswith('sm_') or k.startswith('vfx_')])
			skip = sorted([k for k in other.columns() if not k.startswith('sm_') and not k.startswith('vfx_')])
			keys.extend(['title','time_of_day','location','has_dialogue'])
			for k in keys:
				if k in ('sm_breakdown_status', 'sm_match', 'sm_anm_cuts'):
					continue
				#print k, getattr(other, k)
				setattr(this, k, getattr(other, k))
			this.commit()
			self.clear()

	self.mainPage.current_entity = None
	self.mainPage.entity_page.GRID.reload(caller='copy_solan_data', busyCursor=True)
	self.mainPage.entity_page.GRID.select_rows_by_id([this.id],
                                                  emit_selection_changed=True)
	current_entity = [e for e in self.mainPage.entity_page.GRID.ENTITY_LIST2 \
                      if e['id']==this.id][0]
	self.mainPage.set_entity(current_entity, force=True)
	self.gui.f_title.setFocus()

def Form__drag_drop_solan_data(self, that_id, this_id):
	from qshot.sql.model import Shot
	this = Shot.find_one(Shot.id==this_id)
	other = Shot.find_one(Shot.id==that_id)

	if other:
		animatic_name = other.projectname.replace('solan2_animatic','')

		keys, skip = [],[]
		keys = sorted([k for k in other.columns() if k.startswith('sm_') or k.startswith('vfx_')])
		skip = sorted([k for k in other.columns() if not k.startswith('sm_') and not k.startswith('vfx_')])
		keys.extend(['title','time_of_day','location','has_dialogue'])
		for k in keys:
			if k in ('sm_breakdown_status', 'sm_match', 'sm_anm_cuts'):
				continue
			print k, getattr(other, k)
			setattr(this, k, getattr(other, k))
##		if not other.sm_notes or 'Breakdown data copied from' not in other.sm_notes:
##			message = 'Breakdown data copied from Animatic %s/%s' % (animatic_name, other.code)
##			if this.sm_notes:
##				this.sm_notes += '\n\n' + message
##			else:
##				this.sm_notes = message

		this.commit()
		self.clear()

	self.mainPage.current_entity = None
	self.mainPage.entity_page.GRID.reload(caller='copy_solan_data', busyCursor=True)
	self.mainPage.entity_page.GRID.select_rows_by_id([this.id],
                                                  emit_selection_changed=True)
	current_entity = [e for e in self.mainPage.entity_page.GRID.ENTITY_LIST2 \
                      if e['id']==this.id][0]
	self.mainPage.set_entity(current_entity, force=True)
	self.gui.f_title.setFocus()




def Form__set_shotgroup_field(self):
	self

def setFontSize(self, x=''):
	LOG('')
	cnf = self.mainPage.config_global
	cnf['panelFontSize'].setdefault(self.projectname, None)

	size = cnf['panelFontSize'][self.projectname]
	DEFAULT_SIZE = 11

	if (x == '-' and  cnf.fontSize==DEFAULT_SIZE+1)\
       or (x == '+' and cnf.fontSize==DEFAULT_SIZE-1):
		x = 'restore'

	if x in (-1, '', 'restore'):
		styleSheet = self.gui.mainFrame_left.styleSheet()
		if styleSheet:
			styleSheet = styleSheet.replace('font-size:%ipx' % size, '')
			self.gui.mainFrame_left.setStyleSheet(styleSheet)
		cnf['panelFontSize'][self.projectname] = None
	else:
		if x and not cnf['panelFontSize'][self.projectname]:
			size = DEFAULT_SIZE
		if x=='+':
			size += 1
		elif x=='-':
			size -= 1

		if size:
			self.gui.mainFrame_left.setStyleSheet('font-size:%ipx' % size)
		cnf['panelFontSize'][self.projectname] = size


def AngelsQuickFix(mainWidnow):
	text, ok = QtGui.QInputDialog.getText(mainWidnow, 'Ayudar a los pobres y humildes emigran gallego',
                                          'Enter desired width. Default is 650.                                                                        .')
	if ok:
		w = int(text)
		p = mainWidnow.page()
		p.tab_details.gui.mainFrame_left.setFixedWidth(w)
		if w < 650:
			p.tab_details.gui.left_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		else:
			p.tab_details.gui.left_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
