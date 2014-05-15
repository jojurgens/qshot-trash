# -*- coding: utf-8-*-
import qshot.config as CONFIG
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.gpl.message  as message
from qshot.sql.model import Project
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

##def add_puppet(self, widget):
##	'''Insert puppet names when user clicks the tiny *Re, So, Lu* etc buttons'''
##	if isinstance(widget, QtGui.QComboBox):
##		name = qth.getValue(widget)
##		widget.blockSignals(True)
##		widget.setCurrentIndex(0)
##		widget.blockSignals(False)
##	else:
##		name = widget.whatsThis()
##
##	text = self.gui.f_sm_puppet.toPlainText()
##	field = self.gui.f_sm_puppet
##
##	tc = field.textCursor()
##	if name in ('no hat', 'no backpack'):
##		tc.insertText(' '+name)
##	else:
##		tc.movePosition(QtGui.QTextCursor.End)
##		if text:
##			tc.insertText('\n' + name)
##		else:
##			tc.insertText(name)
##		field.setTextCursor(tc)
##
##	field.setFocus()

#def saveShitBang(widget, value):


##def _on_widget_lost_focus(self, widget, value):
##	"""Called when ``looseFocus`` is emitted by the EditWidgets.
##	This fires off ``save``."""
##	LOG('')
##	key = widget.objectName()[2:]
####	if not hasattr(widget, '_defaultValue'):
####		save(self, widget, key, value)
####	el
##	if widget._defaultValue in (None, '') and value in (None,''):
##		return
##	if widget._defaultValue != value:
##		#print 'old/new value:', widget._defaultValue, value
##		save(self, widget, key, value)
##	elif key == 'sm_prop_anim' and (widget._defaultValue or value):
##		print 'SKIP %s: old/new value: %s/%s' % (key, widget._defaultValue, value)



def is_dirty(self, widgets=None):
	LOG('')
	if self.setting_initial_values:
		return
	if widget and not isinstance(widgets, (list, tuple)):
		widgets = [widgets]
	elif not widgets:
		widgets = self.widgets()

	for w in widgets:
		if hasattr(w, '_defaultValue'):
			if w._defaultValue != qth.getValue(w):
				return True
	return False


##def show_help(self, force=False):
##	"""Show overlay help text on EditWidgets."""
##	LOG('')
##	if RELOAD: reload(cnf)
##
##	HELP = {}
##	if force or self.gui.helpButton.isChecked():
##		self._popup_messages_showing = True
##		for name, widget in self.gui.__dict__.items():
##			config = cnf.CONFIG.get(name, {})
##			hotkey = config.get('hotkey')
##			help   = config.get('help')
##
##			if hotkey and help:
##				help = '<b>%s</b><br>%s' % (hotkey, help)
##			elif hotkey:
##				help = '<b>%s</b>' %hotkey
##			elif not help:
##				continue
##
####			if name in cnf.CONFIG and
####			try:
####				#print name, widget.statusTip()
####				text = widget.statusTip()
####				if text:
##			containerWidget = self.gui.widget
##			rect = widget.rect()
##			x = rect.x() + 5 + config.get('offset_x', 0)
##			y = rect.y() + 5 + config.get('offset_y', 0)
##			point = widget.mapToGlobal(QtCore.QPoint(x,y))
##			point = containerWidget.mapFromGlobal(point)
##
##			popup = message.PopupMessageWidget2(containerWidget)
##			popup.showMessage(help.replace('-','<br>'),
##		                      timeout=600000, point=point)
##			self._popup_messages.append(popup)
####			except:
####				pass
##	else:
##		self._popup_messages_showing = False
##		for pop in self._popup_messages:
##			pop.hide()



##def _load_form(self, sourcedata):
##	LOG('set values on %i sourcedata'%len(sourcedata))
##	# 38738739
##
##	self.set_dirty(False, '_load_form')
##	self._sig_hide_info_popup.emit()
##	self.setting_initial_values = True # dont signal set_dirty while setting values
##
##	# shot page
##	if not sourcedata:
##		self.clearForm()
##		return
##
##	self.setCursor(Qt.BusyCursor)
##	sourcedata = [sourcedata[0]]
##	self.__CURRENT_ENTITY = sourcedata[0]['id'] # huh, why only id?
##
##	if self.DADDY.config_global['playback']['quicktime']['auto_load']:
##		self.show_webview(sourcedata)
##	else:
##		self._show_filmstrip() # always hide webview when loading new entity
##
##	self.multi_selected = len(sourcedata)>1 # decrepate
##	self.initial_values = sourcedata
##
##	# 03039039
##	editWidgets = self.widgets()
##
##	for name, widget in editWidgets.items():
##		set_widget_value(self, name, widget, sourcedata)
##
##	# 393983897
##	## self._set_title(sourcedata)
##	ent = sourcedata[0]
##	if sourcedata[0].get('cut_duration'):# is not None and ent['cut_out'] is not None:
##		self.gui.label_length.show()
##		self.gui.label_length.setText(
##		    '{cut_duration} frames / {seconds}'.format(**sourcedata[0]))
##	else:
##		self.gui.label_length.hide()
##
##	self.gui.f_id.setText(str(ent['id']))
##
##	# Refresh gui and end busyCursor before loading webView.
##	# It feels faster
##	self.setCursor(Qt.ArrowCursor)
##	if CONFIG.process_events:
##		QtGui.QApplication.processEvents() # hm, messes w notes?
##
####	if hasattr(self, 'GRID') and not self._standalone:
####		LOG('call _load_shot_grid')
####		self._load_shot_grid(sourcedata)
##
##	if self.DADDY.config_global['playback']['quicktime']['auto_load']:
##		self.show_webview(sourcedata)
##	else:
##		self._show_filmstrip() # always hide webview when loading new entity
##
##	_set_dialogue_radioButtons(self, sourcedata)

##def _load_shot_grid(self, currentRows=None, force=True):
##	LOG('')
##	main_grid_data = [x['id'] for x in self.DADDY.GRID.CONTROLLER.sourceData()]
##	this_grid_data = [x['id'] for x in self.GRID.CONTROLLER.sourceData()]
##	if not force and main_grid_data == this_grid_data:
##		# so, do we need this, yes we do. gotta fix reload though?
##		return
##
##	sourcedata = self.DADDY.GRID.CONTROLLER.sourceData()
##	#self.GRID.CONTROLLER.updateView(sourcedata)
##	self.GRID._on_data_loaded(sourcedata)
##
##	views = self.GRID.views()
##
##	#self.GRID.select_rows_by_id([ent['id']], emit_selection_changed=False)
##	view = self.GRID.views().boxView
##	for index in view.getRows(indexes=True):
##		item = index.internalPointer()
##		id = item.get('id')['value']
##		if id == currentRows[0]['id']:
##			#view.selectRows([index], blockSignals=True)
##			view.setCurrentIndex(index)
##			view.visualRect(index).y()
##			#if index not in view.getVisibleRows():
##			#view.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
##			view.setAutoScroll(True)
##			view.scrollTo(index, QtGui.QAbstractItemView.EnsureVisible)
##
##	if self.gui.tabWidget.currentIndex()==1:
##		self.gui.tab_takes.load(sourcedata)
##		return


##def _set_dialogue_radioButtons(self, rows):
##	dialogue = rows[0]['has_dialogue']
##	if dialogue is None:
##		self.gui.rb_dialogueUnknown.setChecked(True)
##	elif dialogue:
##		self.gui.rb_dialogueYes.setChecked(True)
##	else:
##		self.gui.rb_dialogueNo.setChecked(True)


def set_webviewBABY(self, rows):
	LOG('')
	change_movie = False
	if self.CONFIG['has_webview']:
		# this is same codeas in set+webview. Clean up after schema refactor
		movie_path = ''
		if rows == -666:
			#if not self._current_quicktime:
			#	return
			#movie_path = self._current_quicktime
			pass
		elif rows and self.projectname=='solan':
			movie_path = 'N:/solan/editorial/reels/assets/%s_comp.mov' % rows[0]['code']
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

# 39398398



##def set_widget_value(self, name, widget, rows):
##	LOG(name)
##	if isinstance(widget, QtGui.QLabel):
##		if name=='code':
##			widget.setText(rows[0]['code'])
##		return
##	if isinstance(widget, QtGui.QRadioButton):
##		return
##	value = rows[0][name]
##	multiple_values = False
##	# 98989
##	# 3938938
##
##	widget.setStyleSheet('')
##
##	if isinstance(widget, QtGui.QComboBox):
##		if value is None:
##			value = '' # set to empty (first) combo item
##		qth.setValue(widget, value, True)#._QCombo_setMultiCock(widget, False)
##
##	elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox))\
##         and value is None:
##		qth.setValue(widget, -1, True)
##
##	elif isinstance(widget, QtGui.QDateEdit)\
##         and value is None:
##		widget.setDate(QtCore.QDate.currentDate())
##
##	elif isinstance(widget, QtGui.QCheckBox):
##		widget.setTristate(False)
##		#widget.setText(widget.text().split(' (multiple values)')[0])
##		#widget.setStyleSheet('')
##		widget.setChecked(value or False)
##		widget.setEnabled(True)
##
##	else:
##		if name=='id':
##			widget.setText(str(value))
##		else:
##		#elif name == 'year' and isinstance(value, (int,long)):
##		#	value = str(value)
##			widget.setValue(value, True)



def is_enabled(widget):
	LOG('')
	if isinstance(widget, (QtGui.QLineEdit, QtGui.QComboBox)):
		return widget.isEnabled()
	return widget.isEnabled()


##def clear(self):
##	LOG('')
##	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_'))
##	self.setting_initial_values = True
##
##	for name, widget in fields.items():
##		if isinstance(widget, details_widgets.LineEdit):
##			widget.setValue('')
##		elif isinstance(widget, QtGui.QLineEdit):
##			qth.setValue(widget, '')
##		elif isinstance(widget, QtGui.QComboBox):
##			qth.setValue(widget, 0)
##		elif isinstance(widget, QtGui.QSpinBox):
##			qth.setValue(widget, -1)
##
##	self.setting_initial_values = True


def get_values(self):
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

		if v==-1:
			v = None
		elif v == '':
			v = None

		cleaned[k] = v

	if self.page_type=='Project' and 'fps' in cleaned:
		cleaned['fps'] = int(cleaned['fps'])

	cleaned['id'] = qth.getValue(self.gui.f_id) # use current entity
	return cleaned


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

	self.show_message(['Saved '+name])

	if hasattr(widget, 'afterSave'):
		widget.afterSave(value)

	try:
		print 'Saved '+name, value
	except:
		print 'unicode error'
	self.setCursor(Qt.ArrowCursor)

	if key=='time_of_day' and value not in cnf.TIME_OF_DAY:
		cnf.TIME_OF_DAY.append(value)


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
	if len(ids)==1:
		self.show_message(self, ['Saved %s on 1 shot' % name])
	else:
		self.show_message(self, ['Saved %s on %i shots' % (name, len(ids))])


##def self.show_message(self, lines, timeout=1000):
##	LOG('')
##	from qshot.qt.gpl.message import PopupMessageWidget
##	if not hasattr(self, '_saved_popupmessage'):
##		return
##	if self._saved_popupmessage:
##		self._saved_popupmessage.hide()
##	w = self.gui.widget
##	self._saved_popupmessage = PopupMessageWidget(w)
##	self._saved_popupmessage.showMessage('<br>'.join(lines), timeout=timeout)
##	self._saved_popupmessage.updatePosition(QtCore.QPoint((w.x()+w.width()/2),0))


def set_webviewBABY(self, rows):
	LOG('')
	change_movie = False
	if self.CONFIG['has_webview']:
		# this is same codeas in set+webview. Clean up after schema refactor
		movie_path = ''
		if rows == -666:
			pass
		elif rows and self.projectname=='solan':
			movie_path = 'N:/solan/editorial/reels/assets/%s_comp.mov' % rows[0]['code']
		elif rows and self.projectname=='solan2':
			movie_path = 'N:/solan2/editorial/sequences/%s/shots/animatic2/%s_animatic2.mov' % (rows[0]['seqname'], rows[0]['code'])
		elif rows and rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
			movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')
		else:
			change_movie = True
			movie_path = None

	if self._current_quicktime != movie_path and self.CONFIG['has_webview']:
		set_webview(self, self, movie_path)


def set_webview(self, parent_widget, movie_path='', resize_only=False):#, width=720, height=405):
	LOG('')
	parent_widget.setStyleSheet('')

	width, height, resized = self._resize_thumb_webview(parent_widget)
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

def ssetTHumbHEigHt(self, scrollArea):
	LOG('')
	#if not self.isVisible():
	#	return
	w,h = self.width(), self.height()
	h = int(w / 1.777777)
	self.resize(QtCore.QSize(w,h))
	self.setMinimumHeight(h)
	self.setMaximumHeight(h)
	scrollArea.setMinimumHeight(h+40)
	scrollArea.setMaximumHeight(h+40)
	#print 'thumb', w,h


def _resize_thumb_webview(self, parent_widget):
	LOG('')
	#parent_w, parent_h = parent_widget.width(), parent_widget.height()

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
	self.gui.debugLabel.setText('%s %s / %s %s - %s' % (width, height, parent_w, parent_h, resized ))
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


##def menu_add_items(self):
##	code = self.first.columnConfig.code
####	if code=='sm_puppet':
####		for x in [x for x in cnf.assets if x['type'].lower()=='char']:
####			self.makeAction(x['code'], lambda value=x, *args: self.save_multi_shit(value))
##
##	if code=='location':
##		for entry in [x for x in cnf.assets if x['type'].lower()=='set']:
##			callback = lambda x, value=entry['code']:\
##			    self.save_MULTI_SHITBANG('location', value)
##			self.makeAction(entry['code'], callback)
##
##	cheese = cnf.CHEESE[:]
##	cheese.insert(0,'')
##	if code=='sm_cheese':
##		for entry in cheese:
##			callback = lambda x, value=entry:\
##		        self.save_MULTI_SHITBANG('sm_cheese', value)
##			self.makeAction(entry, callback)
##
####	elif code in ('sm_prop_anim', 'sm_prop_special'):
####		for x in [x for x in cnf.assets if x['type'].lower()=='prop']:
####			self.makeAction(x['code'], self.save_multi_shit)
##
##	if code =='time_of_day':
##		for entry in cnf.TIME_OF_DAY:
##			callback = lambda x, value=entry: \
##			    self.save_MULTI_SHITBANG('time_of_day', value)
##			self.makeAction(entry, callback)
##
##	self.addSeparator()
##	self.makeAction('Clear', callback = \
##	                lambda *x: self.save_MULTI_SHITBANG(code, None))
##	self.addSeparator()


def copy_solan_data(self):
	self