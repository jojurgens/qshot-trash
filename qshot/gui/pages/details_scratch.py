# -*- coding: utf-8-*-
import time
import qshot
import qshot.config as CONFIG
from qshot.config import FEATURE, COMMERCIAL
import qshot.icons2 as qicons2
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.gpl.message  as message
from qshot.lib.qpath import Path
import qshot.sql.model as m
#import qshot.gui.pages.details_config as cnf
import qshot.gui.pages.details_widgets as details_widgets
import qshot.gui.tagEditor as tagEditor
#from copy import deepcopy
import pprint

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
LOG = register_logger(_LOGNAME).debug

import qshot.config as CONFIG
RELOAD = CONFIG.debug['reload_details_scratch']

import qshot.ui.icons_gui.gui_qrc

if __name__=='__main__':
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	widget = WIDGET
	layout.addWidget(widget)
	app.exec_()


def rename_shots(page):
	seq_id = page.ENTITY_LIST2[0]['sequence_id']
	dialog = RenameShots(page.widget, page, seq_id)
	dialog.show()

def move_shots(page):
	slected = page.get_selected_entities()
	if not slected:
		QtGui.QMessageBox.critical(page.widget, 'Error',
		                           "No shots selected",
		                           QtGui.QMessageBox.Ok)
		return

	text, ok = QtGui.QInputDialog.getText(page.widget,
	                                      'Move to Sequence',
	                                      'Sequence Name:')
	if ok:
		entity = page.ENTITY_LIST2[0]#['sequence_id']
		from qshot.sql.model import Shot, Sequence
		seq = Sequence.find(Sequence.project_id==entity['project_id'],
			                Sequence.code==text)
		if not seq:
			QtGui.QMessageBox.critical(page.widget, 'Error',
			                           "No sequence named '%s' exists" % text,
			                           QtGui.QMessageBox.Ok)
			return

		s = ['','s'][len(slected)>1]
		message = ('Are you sure you want to move the %i selected shot%s to %s?\n'
		           'Please note that you will need to rename/renumber the shots afterwards') \
		    % (len(slected),s,seq[0].code)
		reply = QtGui.QMessageBox.question(page.widget, "You sure?", message,
		                                   QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
		                                   QtGui.QMessageBox.Ok)
		if reply==QtGui.QMessageBox.No:
			return


	#dialog = RenameShots(page.widget, page, seq_id)
	#dialog.show()

def do_rename_shots(seq_id, new_seqname,
                    rename_shots, renumber_shots, selected_only, daddy):
	from qshot.sql.model import Shot
	shots = Shot.query(joinedload=['sequence']).order_by(Shot.edit_in)\
	                                           .filter(Shot.sequence_id==seq_id)
	shots = shots.all()
	#if screenplay:
	#	shots[0].sequence.screenplay = screenplay

	if shots[0].sequence.code != new_seqname:
		shots[0].sequence.code = new_seqname
		for s in shots:
			s.seqname = new_seqname
	for i, s in enumerate(shots):
		s.code = '%s_s%03d.0' % (new_seqname, i+1)
	Shot.commit()
	daddy.get_sequences('solan2')
	daddy.GRID.reload()


class RenameShots(QtGui.QDialog):
	def __init__(self, parent, daddy, seq_id):
		super(RenameShots, self).__init__(parent)
		layout = QtGui.QVBoxLayout(self)
		from qshot.sql.model import Sequence
		seq = Sequence.find_one(Sequence.id==seq_id)

		f_seqname = QtGui.QLineEdit(self)
		f_seqname.setText(seq.code)

		f_screenplay = QtGui.QLineEdit(self)

		layout.addWidget(QtGui.QLabel('Sequence:'))
		layout.addWidget(f_seqname)

		layout.addWidget(QtGui.QLabel('Screenplay Seq Number(s):'))
		layout.addWidget(f_screenplay)

		butt = QtGui.QPushButton('Oh YEAH!')
		def go_baby(*x):
			new_seqname = f_seqname.text()
			from qconfig.naming import is_seqname
			if not is_seqname(new_seqname):
				QtGui.QMessageBox.critical(self, 'Nope, sorry',
				                           "The sequence name does not follow Qvisten's naming conventions",
							  QtGui.QMessageBox.Ok)
				return
			do_rename_shots(seq_id, new_seqname, f_screenplay.text(), daddy)
			self.close()
		butt.clicked.connect(go_baby)
		layout.addWidget(butt)

"""
class RenameShots(QtGui.QDialog):
	def __init__(self, parent, daddy, seq_id):
		super(RenameShots, self).__init__(parent)
		layout = QtGui.QVBoxLayout(self)
		#from qshot.sql.model import Sequence
		#seq = Sequence.find_one(Sequence.id==seq_id)

		f_seqname = QtGui.QLineEdit(self)
		#f_seqname.setText(seq.code)
		f_seqname.setDisabled(True)

		f_rename_shots = QtGui.QCheckBox('Rename shots')
		f_rename_shots.setChecked(True)
		f_rename_shots.setDisabled(True)

		f_renumber_shots = QtGui.QCheckBox('Renumber shots')
		f_selected_only = QtGui.QCheckBox('Selected Only')

		f_change_sequence = QtGui.QCheckBox('Move to Sequence:')
		f_change_sequence.clicked[bool].connect(f_seqname.setEnabled)
		f_change_sequence.clicked[bool].connect(f_rename_shots.setEnabled)

##		f_screenplay = QtGui.QLineEdit(self)
		#layout.addWidget(QtGui.QLabel('Move to sequence:'))
		#layout.addWidget(QtGui.QLabel('Sequence:'))
		for w in (f_change_sequence, f_seqname, f_rename_shots,
		          f_renumber_shots, f_selected_only):
			layout.addWidget(w)

		butt = QtGui.QPushButton('Ok')

		def go_baby(*x):
			new_seqname = ''
			if f_change_sequence.isChecked():
				new_seqname = f_seqname.text()
				from qconfig.naming import is_seqname
				if not is_seqname(new_seqname):
					QtGui.QMessageBox.critical(self, 'Nope, sorry',
						                       "The sequence name does not follow Qvisten's naming conventions",
						          QtGui.QMessageBox.Ok)
					return
			do_rename_shots(new_seqname,
			                f_rename_shots.isChecked(),
			                f_renumber_shots.isChecked(),
			                f_selected_only.isChecked(),
			                daddy)
			self.close()
		butt.clicked.connect(go_baby)
		layout.addWidget(butt)
"""


def _after_grid_selection_changed(self, view, rows):
	if not rows:
		if hasattr(self, 'PARENT_DETAILS_PAGE'):
			self.PARENT_DETAILS_PAGE.clear()
		elif hasattr(self, 'tab_details') and hasattr(self.tab_details, 'child_widget'):
			self.solan_hacktab.page.GRID

		return
	selection_ids = [r.sourcedata['id'] for r in rows]

	if getattr(self, 'solan_hacktab', None):
		try:
			codes = [r.sourcedata['code'] for r in rows]
			right_rows = [e['id'] for e in self.solan_hacktab.page.ENTITY_LIST2
				          if e['code'] in codes]
			self.solan_hacktab.page.GRID.select_rows_by_id(right_rows,
				                                           emit_selection_changed=True)
		except:
			pass

	if self._parentPage:
		# row was clicked on ShotDetails subpage
		self._parentPage.GRID.select_rows_by_id(selection_ids,
		                                        emit_selection_changed=True)
		self.PARENT_DETAILS_PAGE.set_entity(rows[0].sourcedata)
	else:
		#elif hasattr(self, 'tab_details') and hasattr(self.tab_details, 'GRID'):
		try:
			self.tab_details.GRID
		except:
			return # hack - ShotDetails not built yet
		other_side_selection = [x.get('id')['value']
		                         for x in self.tab_details.GRID.view().getSelectedItems()]
		same_selection = sorted(selection_ids) == sorted(other_side_selection)
		if not same_selection:
			self.tab_details.GRID.select_rows_by_id(selection_ids, emit_selection_changed=False)

		# set-entity is called in other ways too, but we need this for the gridCombo
		# TODO: this will set the entity when page isnt visible, fix that (visibility)
		self.tab_details.set_entity(rows[0].sourcedata)

def setValue_assetBoxes(self, sourcedata):	
	assets = sourcedata[0].get('assets', [])
	assets = dict((typ, [x['code'] for x in assets if x['type'].lower()==typ])
	              for typ in ('char','prop','set'))
	self.gui.f_sm_puppet.setValue(assets['char'])
	self.gui.f_sm_prop_anim.setValue(assets['prop'])
	if assets['set']:
		qth.setValue2(self.gui.f_location, assets['set'][0])
	else:
		qth.setValue2(self.gui.f_location, '')



def load_shitbang(self, data):	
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

def set_artist_value(combo, code):
	LOG(code)
	if not code:
		qth.setValue(combo, '', blockSignals=True)
	else:
		data_by_code = dict((d['shortname'], d) for d in combo.data)
		if code in data_by_shortname:
			qth.setValue(combo, code, blockSignals=True)
		else:
			print ValueError(value)

def set_taskcombo_value(combo, key, code):
	LOG(code)
	if not code:
		qth.setValue(combo, '', blockSignals=True)
	else:
		data_by_code = dict((d[key], d) for d in combo.data)
		if code in data_by_code:
			qth.setValue(combo, code, blockSignals=True)#, errors='warn')
		else:
			print 'task error!',code


def validate_asset(self, widget, key, value):
	from qshot.sql.helpers import execute
	assets = value.split('#')
	asset_str = "'%s'" % ("','".join(assets))

	query = ("SELECT id,code FROM Asset WHERE project_id=%s AND code IN (%s)" \
	         % (self.config_page['project']['id'], asset_str))
	db_assets = [x['code'] for x in execute(query)]
	missing = [x for x in assets if x not in db_assets]
	exists = [x for x in assets if x in db_assets]

	if missing:
		message = ("No %s named '%s' exists. Do you want to create it now?"
		           % (['Puppet','Prop'][key=='sm_prop_anim'], "' or '".join(missing)))
		reply = QtGui.QMessageBox.question(self, "Unkown Asset", message,
		                                   QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
		                                   QtGui.QMessageBox.Ok)
		if reply == QtGui.QMessageBox.Ok:
			asstype = ['Char','Prop'][key=='sm_prop_anim']
			from qshot.sql.model import Asset, Project
			project = Project.find_one(Project.id==self.config_page['project']['id'])
			for code in missing:
				ass = Asset(code=code, project=project, type=asstype)
				ass.add_to_session()
			Asset.commit()
			self.form._setup_completers(refresh=True)
			return True, value
		else:
			return False, '#'.join(exists)
	return True, value


# TODO: look at user_details_save; only setting changed values etc
def save(self, widget, key, value):
	if self.setting_initial_values:
		return
	LOG(key)
	if key in ('sm_puppet', 'sm_prop_anim') and value:
		validate, value = validate_asset(self, widget, key, value)
		if not validate:
			widget = getattr(self.form.gui, 'f_'+key)
			widget.setValue(value)
			return
	cnf = self.pconfig
	#self.GRID.ENTITY_LIST2 = self.initial_values
	self.setCursor(Qt.BusyCursor)
	self.GRID._on_data_edited(column = {'code':key},
	                          rowdata = {
	                              'entity_type': 'Shot',
	                              'id': int(self.gui.f_id.text())},
	                          value = value,
	                          bugfixwhore = None
	                          )
	name = ''
	config = cnf.CONFIG.get('f_'+key, cnf.CONFIG.get('vfx_'+key))
	if config:
		name = config.get('name')
	if not name:
		name = key.split('sm_')[-1].split('_vfx_')[-1]
		name = name.capitalize().replace('_',' ')

	self.form.show_message(['Saved '+name])

	if hasattr(widget, 'afterSave'):
		widget.afterSave(value)

	try:
		print 'Saved '+name, value
	except:
		print 'unicode error'
	self.setCursor(Qt.ArrowCursor)

	if key=='time_of_day' and value not in cnf.TIME_OF_DAY:
		cnf.TIME_OF_DAY.append(value)

	if key=='sm_mattepaint' and value not in cnf.MATTEPAINT:
		cnf.MATTEPAINT.append(value)


	# update sidebar filters tag combo
	if key=='tagstr':
		import qshot.api.cache as api_cache
		project_id = self.config_page['project']['id']
		tags = api_cache.Tags.get('Shot', project_id)
		new_tags = [x for x in value.split(' ') if x]

		if any([x not in tags for x in new_tags]) or not new_tags:
			tags = api_cache.Tags.get('Shot', project_id, refresh=True)
			#cnf.TAGS.append(value)
			#cnf.TAGS = sorted(set(cnf.TAGS))
			combo = self.DADDY.sidebar.boxes['sm_misc'].f_tagstr
			combo.blockSignals(True)
			combo.clear()
			combo.addItem('')
			for tag in tags:
				combo.addItem(tag)
			combo.blockSignals(False)
##			#try:
##			completer = tagEditor.DictionaryCompleter(tags, self.DADDY.widget)
##			self.form.gui.f_tagstr.setCompleter(completer)

	if key=='sm_puppet':
		try:
			add_puppet_assets(int(self.gui.f_id.text()), value)
			self.DADDY.sub_tabs.tabs['Asset'].load([self.current_entity])
		except Exception as err:
			print repr(err)
##			except Exception as err:
##				print repr(err)
##				self.form.gui.f_tagstr.setCompleter(
##				    details_widgets.DictionaryCompleter(tags, self.DADDY))


def add_puppet_assets(shot_id, asset_text):
	import qshot.sql.model as m
	SHOT = m.Shot.find_one(m.Shot.id==shot_id)
	if not asset_text:
		SHOT.assets = []
		SHOT.commit()
		return
	assert asset_text == SHOT.sm_puppet

	ASSETS = m.Asset.find(m.Asset.projectname=='solan2',
	                      m.Asset.type=='char',
	                      precommit=False)

	ASSETS = dict((a.code.lower(), a) for a in ASSETS)
	ASSETS['shop lady']   = ASSETS['coffeseller/shop lady']
	ASSETS['slappen']     = ASSETS['olram slaapen']
	ASSETS['plosen']      = ASSETS['frimand plosen']
	ASSETS['postman']     = ASSETS['postmann']
	ASSETS['extra man']   = ASSETS['felleskjop mann']
	ASSETS['extra man 1'] = ASSETS['felleskjop mann']
	ASSETS['extra man 2'] = ASSETS['junkie']
	ASSETS['felleskjop man'] = ASSETS['felleskjop mann']
	ASSETS['reodor']      = ASSETS['reodor felgen']
	ASSETS['post man']    = ASSETS['postmann']
	ASSETS['melvin']      = ASSETS['melvind snerken']


	pupp1 = asset_text.split('\n')
	pupp2 = [p.split(' - ')[0]\
                        .split(' no ')[0]\
                        .split(' on ')[0]\
                        .split('?')[0]\
                        .split(' (')[0]\
                        .split(' not')[0]\
                        .split(' scarf')[0]\
                        .split('backpack')[0]\
                        .split('bouncingboots')[0]\
                        .split('cheeseharness')[0]\
                        .split(' skates')[0]\
                        .strip() for p in pupp1 if p]
	shot_assets = []
	for p in sorted(pupp2):
		if p.lower() not in ASSETS:
			print 'missing:', SHOT.code, p
		else:
			shot_assets.append(ASSETS[p.lower()])
	SHOT.assets = shot_assets
	SHOT.commit()



def save_MULTI_SHITBANG(self, colname, ids, value):
	data = []
	for id in ids:
		data.append({'entity_type': 'Shot', 'id': id})

	self.GRID._on_data_edited(column = {'code':colname},
	                          rowdata = data,
	                          value = value,
	                          bugfixwhore = None,
	                          MULTI_SAVE = True)
	name = self.GRID.CONTROLLER.COLUMNS[colname]['nicename']
	try:
		if len(ids)==1:
			self.form.show_message(['Saved %s on 1 shot' % name])
		else:
			self.form.show_message(['Saved %s on %i shots' % (name, len(ids))])
	except Exception as err:
		print err


def wheelEvent(self, event):
	LOG('')
	if event.modifiers() == Qt.ControlModifier:
		mouseDirection = ('down','up')[event.delta()>0]
		if mouseDirection=='down':
			print 'down'
			self.gui.gridCombo.selectNext()
		else:
			self.gui.gridCombo.selectPrevious()


def Form_copy_solan_data(self, entities=None):
	entities = entities or self.DADDY.GRID.views().getSelected()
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

	self.DADDY.current_entity = None
	self.DADDY.entity_page.GRID.reload(_caller='copy_solan_data', busyCursor=True)
	self.DADDY.entity_page.GRID.select_rows_by_id([this.id],
                                                  emit_selection_changed=True)
	current_entity = [e for e in self.DADDY.entity_page.GRID.ENTITY_LIST2 \
                      if e['id']==this.id][0]
	self.DADDY.set_entity(current_entity, force=True)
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

	self.DADDY.current_entity = None
	self.DADDY.entity_page.GRID.reload(_caller='copy_solan_data', busyCursor=True)
	self.DADDY.entity_page.GRID.select_rows_by_id([this.id],
                                                  emit_selection_changed=True)
	current_entity = [e for e in self.DADDY.entity_page.GRID.ENTITY_LIST2 \
                      if e['id']==this.id][0]
	self.DADDY.set_entity(current_entity, force=True)
	self.gui.f_title.setFocus()




def Form__set_shotgroup_field(self):
	self