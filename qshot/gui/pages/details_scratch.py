# -*- coding: utf-8-*-
import qshot
import qshot.config as CONFIG
from qshot.config import FEATURE, COMMERCIAL
import qshot.icons2 as qicons2
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.gpl.message  as message
from qshot.lib.qpath import Path
import qshot.gui.pages.details_config as cnf
import qshot.gui.pages.details_widgets as details_widgets
#from copy import deepcopy
import pprint

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
LOG = register_logger(_LOGNAME).debug

import qshot.config as CONFIG
RELOAD = CONFIG.debug['reload_details_scratch']

import qshot.ui.icons_gui.gui_qrc
##def tagsstr_setValue(self, text, blockSignals):
##	if not text:
##		self._defaultValue = ''
##		return ''
##	tags = [t.strip() for t in text.split(',') if t]
##	return ', '.join(tags)
##	self._defaultValue_raw = text
##	img = '<img src=":/icons/transparent.png" width=5>'
##	span1 = ('<span style="background-color: lightBlue; '
##	         'color:black;"><img src=":/icons/transparent.png" width=3>')
##	span2 = '<img src=":/icons/transparent.png" width=3></span>'
##	text = img.join(['%s%s%s' % (span1, tag, span2) for tag in tags])
##	text += '<img src=":/icons/transparent.png" width=5>'
##	self._defaultValue = text
##	return text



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


def do_rename_shots(seq_id, new_seqname, screenplay, daddy):
	from qshot.sql.model import Shot
	shots = Shot.query(joinedload=['sequence']).order_by(Shot.edit_in)\
	                                           .filter(Shot.sequence_id==seq_id)
	shots = shots.all()
	if screenplay:
		shots[0].sequence.screenplay = screenplay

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
		self._parentPage.GRID.select_rows_by_id(selection_ids, emit_selection_changed=True)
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




def load_shitbang(self, data):
	if not self.isVisible():
		return
	daddy_filters = self.parent_page.get_filters()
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


def set_webviewBABY(self, rows):
	LOG('')
	change_movie = False
	if self.CONFIG['has_webview']:
		# this is same codeas in set+webview. Clean up after schema refactor
		movie_path = ''
		if rows == qshot.NO_VALUE:
			#if not self._current_quicktime:
			#	return
			#movie_path = self._current_quicktime
			pass
		elif rows and self.projectname=='solan':
			movie_path = FEATURE+'solan/editorial/reels/assets/%s_comp.mov' % rows[0]['code']
			if movie_path != self._current_quicktime:
				change_movie = True
		elif rows and rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
			movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')
			if movie_path != self._current_quicktime:
				change_movie = True
			#self._current_quicktime = movie_path
		else:
			#self._current_quicktime = None
			change_movie = True

		if change_movie:
			self.gui.webView.setHtml("""
			<body bgcolor="#444444" padding=0 border=0 margin=0>
			</body></html>""")

	# a/s tab
	if change_movie and self.CONFIG['has_webview']:
		set_webview(self, rows, self)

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


def __is_enabled(widget):
	LOG('')
	if isinstance(widget, (QtGui.QLineEdit, QtGui.QComboBox)):
		return widget.isEnabled()
	return widget.isEnabled()

def ___get_values(self):
	LOG('')
	values = {}
	fields = self.widgets()
##	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_'))
##	radiobuttons = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('rb_'))

	for name, widget in fields.items():
		if is_enabled(widget):
			values[name] = qth.getValue(widget)
# 23093939

	cleaned = {}
	for k, v in values.items():
		if v=='multiple values':
			continue

		if isinstance(fields[k], QtGui.QCheckBox)\
			and 'multiple values' in fields[k].text():
			continue

		if self.initial_values and self.initial_values[0].get(k) == v:
			continue

		if v==-1: # no_value break
			'no_value break'
		if v in (-1, '', qshot.NO_VALUE):
			v = None

		cleaned[k] = v

	if self.page_type=='Project' and 'fps' in cleaned:
		cleaned['fps'] = int(cleaned['fps'])

	cleaned['id'] = qth.getValue(self.gui.f_id) # use current entity
	return cleaned

# TODO: look at user_details_save; only setting changed values etc
def save(self, widget, key, value):
	if self.setting_initial_values:
		return
	LOG(key)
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

##	if key=='sm_schedule' and value not in cnf.SCHEDULE:
##		cnf.SCHEDULE.append(value)
##		cnf.SCHEDULE = sorted(cnf.SCHEDULE)
##		# refill sidebar combo
##		# of COURSE this needs to be moved and refactored
##		combo = self.DADDY.sidebar.boxes['sm_misc'].f_sm_schedule
##		combo.blockSignals(True)
##		combo.clear()
##		combo.addItem('')
##		for x in cnf.SCHEDULE:
##			combo.addItem(x)
##		combo.blockSignals(False)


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
			#try:
			completer = details_widgets.DictionaryCompleter(tags, self.DADDY.widget)
			self.form.gui.f_tagstr.setCompleter(completer)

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


def set_webviewBABY(self, rows):
	LOG('')
	change_movie = False
	if self.CONFIG['has_webview']:
		# this is same codeas in set+webview. Clean up after schema refactor
		movie_path = ''
		if rows == qshot.NO_VALUE:
			pass

		elif rows and self.projectname=='solan':
			movie_path = FEATURE+'solan/editorial/reels/assets/%s_comp.mov' % rows[0]['code']

		elif rows and self.projectname=='solan2':
			movie_path = FEATURE+'solan2/editorial/sequences/%s/shots/animatic2/%s_animatic2.mov' % (rows[0]['seqname'], rows[0]['code'])

		elif rows and self.projectname=='solan2_animatic35':
			# "N:\solan2_animatic35\editorial\sequences\q005.0\shots\animatic\q005.0_s001.0_animatic35.mov"
			movie_path = (FEATURE+'solan2_animatic35/editorial/sequences/%s/shots/animatic/'
			              '%s_animatic35.mov') % (rows[0]['seqname'], rows[0]['code'])

		elif rows and self.projectname=='solan2_animatic4':
			# "N:\solan2_animatic35\editorial\sequences\q005.0\shots\animatic\q005.0_s001.0_animatic35.mov"
			movie_path = (FEATURE+'solan2_animatic4/editorial/sequences/%s/shots/animatic/'
			              '%s_animatic4.mov') % (rows[0]['seqname'], rows[0]['code'])

		elif rows and rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
			movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')

		else:
			change_movie = True
			movie_path = None

	if self._current_quicktime != movie_path and self.CONFIG['has_webview']:
		set_webview(self, self, movie_path)


def set_webview(self, parent_widget, movie_path='', resize_only=False, size=None):#, width=720, height=405):
	LOG('')
	parent_widget.setStyleSheet('')
	if size is None:
		size = self.get_preview_area_size()

	width, height, resized = self._resize_thumb_webview(parent_widget, size)
	self.gui.webView.show()

	if movie_path or resize_only:
		if resize_only:
			movie_path = self._current_quicktime
		else:
			if not Path(movie_path).exists():
				self.gui.webView.setHtml(movie_path)
				self.gui.webView.show()
				print 'Missin file:',movie_path
				return
			parent_widget.gui.thumbnailContainer.hide()

		args = locals().copy()
		args.update(self.DADDY.config_global['playback']['quicktime'])
		args['volume'] = [0,100][self.DADDY.config_global['playback']['quicktime']['play_audio']]
		args['starttime'] = ''
		if not 'solan' in movie_path and 'solan2' not in movie_path:
			args['starttime'] = 'STARTTIME=00:00:00:02'
		html = """
	        <body bgcolor="#444444" padding=0 border=0 margin=0>
		    <embed src="file:///{movie_path}"
	               width="{width}" height="{height}"
	               scale=tofit
	               controller=true
	               loop={loop}
		           {starttime}
		           volume={volume}
	               showlogo=false
		           margin=0
		           padding=0
	               BGCOLOR = #444444
	               autoplay={auto_play}></embed><br> {width} {height}
	        </body></html>""".format(**args)
		print movie_path
		self._current_quicktime = movie_path # wheres this supposed to be set?
		self.gui.webView.setHtml(html)
		self.gui.webView.show()
	else:
		self.gui.webView.setHtml('')
		self.gui.webView.hide()

def ssetTHumbHEigHt(self, scrollArea, size='auto'):
	LOG('')
	#if not self.isVisible():
	#	return
	w,h = self.width(), self.height()
	h = int(w / 1.777777)
	if size=='tiny':
		w,h = 240, int(240/1.777777)
	self.resize(QtCore.QSize(w,h))
	#self.setMinimumWidth(w)
	#self.setMaximumWidth(w)
	self.setMinimumHeight(h)
	self.setMaximumHeight(h)
	scrollArea.setMinimumHeight(h+0)
	scrollArea.setMaximumHeight(h+0)
	#print 'thumb', w,h

##def get_thumbsize_setting(self):
##	size = 'auto'
##	try:
##		tiny = self.config_page['config_global']['playback']['quicktime'].get('size_tiny')
##		if tiny:
##			size = 'tiny'
##	except:
##		pass
##	return size


def _resize_thumb_webview(self, parent_widget, size='auto'):
	LOG('')

	if size=='tiny':
		width,height = 240, int(240/1.777777)
	else:
		container_widget = self.gui.mainFrame_right
		#container_widget = self.gui.scrollArea
		rect = container_widget.visibleRegion().boundingRect()
		parent_w, parent_h = rect.width(), rect.height()
		if parent_w == 0 or parent_w == 0:
			print 'WIDGET SIZE IS 0x0. ABORT, DAMNIT'
			return None, None, None

		width = parent_w - 20 # is scrollbar visible
		if width > 720:
			width = 720
		height = int(width/1.7777)
##		self.gui.debugLabel.setText('%s %s / %s %s - %s' \
##		                            % (width, height, parent_w, parent_h, resized ))

	w,h = 12,12

	resized = False
	if (width, height) != self._webView_current_size:
		self.gui.scrollArea.setMinimumHeight(height+20)
		self.gui.scrollArea.setMaximumHeight(height+20)
		self.gui.webView.setMinimumSize(QtCore.QSize(width+w, height+h))
		self.gui.webView.setMaximumSize(QtCore.QSize(height, height+h))
		resized = True
		self._webView_current_size = (width, height)

	#print 'web ',width, height
	return width, height, resized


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
		if 'Breakdown data copied from' not in other.sm_notes:
			message = 'Breakdown data copied from Animatic %s/%s' % (animatic_name, other.code)
			if this.sm_notes:
				this.sm_notes += '\n\n' + message
			else:
				this.sm_notes = message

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


def Form__clear_data(self):
	for ent in self.DADDY.GRID.views().getSelected():
		ent = ent.sourcedata
		id   = ent['id']
		code = ent['code']
		from qshot.sql.model import Shot
		this = Shot.find_one(Shot.id==id)
		#other = Shot.find(Shot.projectname=='solan2', Shot.code==code)

		for key in this.columns():
			if key in ('sm_match', 'sm_anm_cuts'):
				continue
			if key.startswith('sm_'):
				this[key] = ''
			elif key.startswith('vfx_'):
				this[key] = False

		this.title = ''
		this.time_of_day = ''
		this.location = ''
		this.has_dialogue = None

	Shot.commit()

	self.clear()
	self.DADDY.current_entity = None
	self.DADDY.entity_page.GRID.reload(_caller='copy_solan_data', busyCursor=True)
	self.DADDY.entity_page.GRID.select_rows_by_id([this.id],
                                                  emit_selection_changed=True)
	current_entity = [e for e in self.DADDY.entity_page.GRID.ENTITY_LIST2 \
                      if e['id']==this.id][0]
	self.DADDY.set_entity(current_entity, force=True)
	self.gui.f_title.setFocus()

	self.form._set_breakdown_status_buttons(False, False, False)

def Form__show_shot_group_dialog(self):
	if self.shot_group_dialog:
		if self.shot_group_dialog.isVisible():
			return

	import qshot.qt.omnibar.shot_widget as shotcol
	if RELOAD: reload(shotcol)

	self.shot_group_dialog = shotcol.main(self.gui.widget, CHEAP_UGLY_HACK=self)
##	if self.DADDY.current_entity['shotgroup_id']:
##		self.shot_group_dialog.controller.
####	                 preSelectCollection = self.DADDY.current_entity['shotgroup_id'],
####	                 preSelectShot = self.DADDY.current_entity['code'])
##	#self.shot_group_dialog.
	self.shot_group_dialog.signal_shot_added_to_collection.connect(
        lambda col, sht: Form__on_shot_added_to_collection(self, col, sht))

	self.shot_group_dialog.signal_shot_removed.connect(
        lambda *x: Form__on_shot_added_to_collection(self))


##def Form__on_shot_added_to_collection(self, shotgroup, shot):
##	"""Reset entity so that shotgroup shiows in form. This is buggy"""
##	print 'current entity', self.DADDY.current_entity['code']
##	print 'asdded shot   ', shot['code']
##	print 'shots', ', '.join([e['code'] for e in self.DADDY.GRID.ENTITY_LIST2])
##	print 'shots', ', '.join([str(e['id']) for e in self.DADDY.GRID.ENTITY_LIST2])
##	self.DADDY.GRID.re load()
##	entity = [e for e in self.DADDY.GRID.ENTITY_LIST2
##	          if e['id'] == self.DADDY.current_entity['id']]
##	if not entity:
##		print 'current entity', self.DADDY.current_entity['code']
##		print 'asdded shot   ', shot['code']
##		print 'shots', ', '.join([e['code'] for e in self.DADDY.GRID.ENTITY_LIST2])
##		entity
##	self.DADDY.GRID.reload()
##	entity = [e for e in self.DADDY.GRID.ENTITY_LIST2
##	          if e['id'] == self.DADDY.current_entity['id']]
##	self.DADDY.set_entity(entity[0], force=True)

def Form__on_shot_added_to_collection(self, *x):
	"""Reload grid and force set *same* entity so that shotgroup shows in form
	and details grid. This is clumsy - should just inject"""
	self.DADDY.GRID.reload()
	entity = [e for e in self.DADDY.GRID.ENTITY_LIST2
	          if e['id'] == self.DADDY.current_entity['id']]
	if entity:
		self.DADDY.set_entity(entity[0], force=True)

# ---------------------------------
##def Form__load_shotgroup(self):
##	current_entity__shotgroup_id = self.DADDY.current_entity['shotgroup_id']
##	if current_entity__shotgroup_id:
##		sidebar = self.DADDY.DADDY.sidebar
##		sidebar.custom_search_checkbox.setVisible(True)
##		sidebar.custom_search.setText('shotgroup_id:%i' % current_entity__shotgroup_id)
##		sidebar.custom_search_checkbox.setChecked(True)
##		sidebar.accordion_widget.setEnabled(False)
##		sidebar._emit_filters_changed()
##	else:
##		#self.show_message(['Selected shot dfoes not belong to any groups'])
##		self.DADDY.DADDY.widget.signal_command.emit('popupMessage',
##		                    {'message': 'Current shot does not belong to any ShotGroup',
##		                     'timeout': 800,
##		                     'underMouse':True})


def Form__load_shotgroup(self):
	if getattr(self.gui.button_loadShotGroup, 'CLEAR_SEARCH_hackhackhack', False):
		self.gui.button_loadShotGroup.setIcon(qicons2.arrow.thin_right_8.getQIcon())
		self.gui.button_loadShotGroup.CLEAR_SEARCH_hackhackhack = False

		sidebar = self.DADDY.DADDY.sidebar
		sidebar.custom_search_checkbox.setVisible(False)
		sidebar.custom_search.setText('')
		sidebar.custom_search_checkbox.setChecked(False)
		sidebar.accordion_widget.setEnabled(True)
		sidebar._emit_filters_changed()

	else:
		self.gui.button_loadShotGroup.setIcon(qicons2.actions.clear_small.getQIcon())
		self.gui.button_loadShotGroup.CLEAR_SEARCH_hackhackhack = True

		current_entity__shotgroup_id = self.DADDY.current_entity['shotgroup_id']
		if current_entity__shotgroup_id:
			sidebar = self.DADDY.DADDY.sidebar
			sidebar.custom_search_checkbox.setVisible(True)
			sidebar.custom_search.setText('shotgroup_id:%s' % current_entity__shotgroup_id)
			sidebar.custom_search_checkbox.setChecked(True)
			sidebar.accordion_widget.setEnabled(False)
			sidebar._emit_filters_changed()
		else:
			#self.show_message(['Selected shot dfoes not belong to any groups'])
			self.DADDY.DADDY.widget.signal_command.emit('popupMessage',
				                {'message':  'Current shot does not belong to any ShotGroup',
				                 'timeout': 800,
				                 'underMouse':True})


def Form__load_schedule(self): # decrepatish
	if getattr(self.gui.button_loadSchedule, 'CLEAR_SEARCH_hackhackhack', False):
		self.gui.button_loadSchedule.setIcon(qicons2.arrow.thin_right_8.getQIcon())
		self.gui.button_loadSchedule.CLEAR_SEARCH_hackhackhack = False

		sidebar = self.DADDY.DADDY.sidebar
		sidebar.custom_search_checkbox.setVisible(False)
		sidebar.custom_search.setText('')
		sidebar.custom_search_checkbox.setChecked(False)
		sidebar.accordion_widget.setEnabled(True)
		sidebar._emit_filters_changed()

	else:
		self.gui.button_loadSchedule.setIcon(qicons2.actions.clear_small.getQIcon())
		self.gui.button_loadSchedule.CLEAR_SEARCH_hackhackhack = True

		current_entity__shotgroup_id = self.DADDY.current_entity['sm_schedule']
		if current_entity__shotgroup_id:
			sidebar = self.DADDY.DADDY.sidebar
			sidebar.custom_search_checkbox.setVisible(True)
			sidebar.custom_search.setText('sm_schedule:%s' % current_entity__shotgroup_id)
			sidebar.custom_search_checkbox.setChecked(True)
			sidebar.accordion_widget.setEnabled(False)
			sidebar._emit_filters_changed()
		else:
			#self.show_message(['Selected shot dfoes not belong to any groups'])
			self.DADDY.DADDY.widget.signal_command.emit('popupMessage',
				                {'message': 'Current shot has not been scheduled',
				                 'timeout': 800,
				                 'underMouse':True})





# ---------------------------------


##	current_group = self.gui.shot_group.text()
##	if not current_group:
##		return
##	# hack hck hack
	#sidebar.custom_search.setVisible(True)

	# UGLY BUGY HACK RIGHT HERE
	#import qshot.sql.helpers as sqh
	#collection = execute(
	#	            ("SELECT id, code, name FROM Shotgroup "
	#	             "WHERE retired!=1 and id=%i") % shot['shotgroup_id'],
	#	            scoped_session = True)

##	sidebar.custom_search.setText('shotgroup_id:'+current_group)




def Form__set_shotgroup_field(self):
	self