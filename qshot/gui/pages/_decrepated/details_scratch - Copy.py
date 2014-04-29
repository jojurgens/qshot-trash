# -*- coding: utf-8-*-
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.gpl.message  as message
from qshot.sql.model import Project
from qshot.lib.qpath import Path
import qshot.gui.pages.details_config as cnf
#from copy import deepcopy
import pprint

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
LOG = register_logger(_LOGNAME).debug

def add_puppet(self, widget):
	'''Insert puppet names when user clicks the tiny *Re, So, Lu* etc buttons'''
	name = widget.whatsThis()
	text = self.gui.f_sm_puppet.toPlainText()
	field = self.gui.f_sm_puppet

	tc = field.textCursor()
	if name in ('no hat', 'no backpack'):
		tc.insertText(' '+name)
	else:
		tc.movePosition(QtGui.QTextCursor.End)
		if text:
			tc.insertText('\n' + name)
		else:
			tc.insertText(name)
		field.setTextCursor(tc)

	field.setFocus()



def _on_widget_lost_focus(self, widget, value):
	"""Called when ``looseFocus`` is emitted by the EditWidgets.
	This fires off ``save``."""
	LOG('')
	if widget._defaultValue != value:
		print 'old/new value:', widget._defaultValue, value
		key = widget.objectName()[2:]
		save(self, widget, key, value)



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


def show_help(self, force=False):
	"""Show overlay help text on EditWidgets."""
	LOG('')
	reload(cnf)

	HELP = {}
	if force or self.gui.helpButton.isChecked():
		self._popup_messages_showing = True
		for name, widget in self.gui.__dict__.items():
			config = cnf.CONFIG.get(name, {})
			hotkey = config.get('hotkey')
			help   = config.get('help')

			if hotkey and help:
				help = '<b>%s</b><br>%s' % (hotkey, help)
			elif hotkey:
				help = '<b>%s</b>' %hotkey
			elif not help:
				continue

##			if name in cnf.CONFIG and
##			try:
##				#print name, widget.statusTip()
##				text = widget.statusTip()
##				if text:
			containerWidget = self.gui.widget
			rect = widget.rect()
			x = rect.x() + 5 + config.get('offset_x', 0)
			y = rect.y() + 5 + config.get('offset_y', 0)
			point = widget.mapToGlobal(QtCore.QPoint(x,y))
			point = containerWidget.mapFromGlobal(point)

			popup = message.PopupMessageWidget2(containerWidget)
			popup.showMessage(help.replace('-','<br>'),
		                      timeout=600000, point=point)
			self._popup_messages.append(popup)
##			except:
##				pass
	else:
		self._popup_messages_showing = False
		for pop in self._popup_messages:
			pop.hide()



def set_values(self, rows):
	LOG('set values on %i rows'%len(rows))
	# 38738739

	self.set_dirty(False, 'set_values')
	self._sig_hide_info_popup.emit()
	self.setting_initial_values = True # dont signal set_dirty while setting values

	# shot page
	if not rows:
		self.clear()
		return

	self.setCursor(Qt.BusyCursor)
	rows = [rows[0]]
	self.__CURRENT_ENTITY = rows[0]['id'] # huh, why only id?

	if self.DADDY.config_global['playback']['quicktime']['auto_load']:
		self.show_webview(rows)
	else:
		self._show_filmstrip() # always hide webview when loading new entity

	self.multi_selected = len(rows)>1 # decrepate
	self.initial_values = rows

	# 03039039
	editWidgets = self.widgets()
##	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_'))

	for name, widget in editWidgets.items():
		set_widget_value(self, name, widget, rows)

	# 393983897
	ent = rows[0]
	if rows[0].get('cut_duration'):# is not None and ent['cut_out'] is not None:
		self.gui.label_length.show()
		self.gui.label_length.setText(
		    '{cut_duration} frames / {seconds}'.format(**rows[0]))
	else:
		self.gui.label_length.hide()

	self.gui.f_id.setText(str(ent['id']))

	# Refresh gui and end busyCursor before loading webView.
	# It feels faster
	self.setCursor(Qt.ArrowCursor)
	QtGui.QApplication.processEvents() # hm, messes w notes?

	if hasattr(self, 'GRID') and not self._standalone:
		LOG('call update_grid')
		update_grid(self, rows)


def update_grid(self, rows):
	LOG('')
	main_grid_data = [x['id'] for x in self.DADDY.GRID.CONTROLLER.sourceData()]
	this_grid_data = [x['id'] for x in self.GRID.CONTROLLER.sourceData()]
	if main_grid_data != this_grid_data:
		self.GRID.CONTROLLER.updateView(self.DADDY.GRID.CONTROLLER.sourceData())

	views = self.GRID.views()
	#views.setLayout('boxView')

	#self.GRID.CONTROLLER.clearSelection()

	#self.GRID.select_rows_by_id([ent['id']], emit_selection_changed=False)
	view = self.GRID.views().boxView
	for index in view.getRows(indexes=True):
		item = index.internalPointer()
		id = item.get('id')['value']
		if id == rows[0]['id']:
			#view.selectRows([index], blockSignals=True)
			view.setCurrentIndex(index)
			view.visualRect(index).y()
			#if index not in view.getVisibleRows():
			#view.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
			view.setAutoScroll(True)
			view.scrollTo(index, QtGui.QAbstractItemView.EnsureVisible)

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



def set_widget_value(self, name, widget, rows):
	LOG(name)
	value = rows[0][name]
	multiple_values = False
	# 98989
	# 3938938

	widget.setStyleSheet('')

	if isinstance(widget, QtGui.QComboBox):
		if value is None:
			value = '' # set to empty (first) combo item
		qth.setValue(widget, value, True)#._QCombo_setMultiCock(widget, False)

	elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox))\
         and value is None:
		qth.setValue(widget, -1, True)

	elif isinstance(widget, QtGui.QDateEdit)\
         and value is None:
		widget.setDate(QtCore.QDate.currentDate())

	elif isinstance(widget, QtGui.QCheckBox):
		widget.setTristate(False)
		#widget.setText(widget.text().split(' (multiple values)')[0])
		#widget.setStyleSheet('')
		widget.setChecked(value or False)
		widget.setEnabled(True)

	else:
		# JAJAJAJAJ
		if name == 'tags' and isinstance(value, list):
			value = ', '.join(value)
		#elif name == 'year' and isinstance(value, (int,long)):
		#	value = str(value)
		qth.setValue(widget, value, True)



def is_enabled(widget):
	LOG('')
	if isinstance(widget, (QtGui.QLineEdit, QtGui.QComboBox)):
		return widget.isEnabled()
	return widget.isEnabled()


def clear(self):
	LOG('')
	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))
	self.setting_initial_values = True

	for name, widget in fields.items():
		if isinstance(widget, QtGui.QLineEdit):
			qth.setValue(widget, '')
		elif isinstance(widget, QtGui.QComboBox):
			qth.setValue(widget, 0)
		elif isinstance(widget, QtGui.QSpinBox):
			qth.setValue(widget, -1)

	self.setting_initial_values = True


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
	LOG(key)
	if self.setting_initial_values:
		return
	self.GRID.ENTITY_LIST2 = self.initial_values
	self.GRID._on_data_edited(column = {'code':key},
	                          rowdata = {
	                              'entity_type': 'Shot',
	                              'id': int(self.gui.f_id.text())},
	                          value = value,
	                          bugfixwhore = None #[key, value]
	                          )
	name = ''
	config = cnf.CONFIG.get('f_'+key, cnf.CONFIG.get('vfx_'+key))
	if config:
		name = config.get('name')
	if not name:
		name = key.split('sm_')[-1].split('_vfx_')[-1]
		name = name.capitalize().replace('_',' ')

	show_message(self, ['Saved '+name])

	if hasattr(widget, 'afterSave'):
		widget.afterSave(value)
	print 'Saved '+name, value



def __save_old(self, values):
	try:
		LOG(unicode(values))
	except:
		LOG('')
	db_ids = values.pop('id')
	if not db_ids:
		new_projects = create(self, values)
		if not new_projects:
			return
		assert isinstance(new_projects, list)
		self._sig_detailpage_save_new.emit(new_projects)
		return None
	else:
		db_ids = map(int, db_ids.split(','))

	if not hasattr(self, '_table'):
		print "self._table.query() ERROR"
		import qshot.sql.model as m
		self._table = m.Project

	entities = self._table.query().filter(self._table.id.in_(db_ids)).all()

	changed = []
	result_text = []

	for ENTITY in entities:
		for k, v in values.items():
			if not hasattr(ENTITY, k):
				print 'no attr on project:',k
				continue
			original_value = getattr(ENTITY, k, None)

			if v==-1:
				v = None
			if v in ('',None) and original_value in ('',None):
				continue
			elif v != original_value:
				name = ENTITY.name or ENTITY.code
				try:
					if isinstance(original_value, basestring) and len(original_value)>20:
						original_value = original_value[:20]+'...'
					vv = v
					if isinstance(vv, basestring) and len(vv)>20:
						vv = vv[:20]+'...'

					result_text.append(u"Changed <i>{k}</i> on <b>{name}</b> from <b>{original_value}</b> to <b>{v}</b>"\
					                   .format(**locals()))
				except:
					result_text.append(u"{0}.{1}: unicode error".format(name, k, original_value,v))

				setattr(ENTITY, k, v)
				changed.append((ENTITY.ID, k, v))

	if not changed:
		show_message(self.gui.widget,
		             ['No changes to save'], 1000)
		return
	else:
		ENTITY.session.commit()

	if len(result_text)>10:
		result_text_length = len(result_text)
		if result_text_length>10:
			result_text = result_text[:10]
		result_text.append('%i more...'%(result_text_length-10))
		result_text.insert(0, 'Saved %i values'%result_text_length)
	self._sig_show_info_popup.emit(result_text, 2000)

	self.set_dirty(False, 'save done')

	return changed




def show_message(self, lines, timeout=1000):
	LOG('')
	from qshot.qt.gpl.message import PopupMessageWidget
	if self._saved_popupmessage:
		self._saved_popupmessage.hide()
	w = self.gui.widget
	self._saved_popupmessage = PopupMessageWidget(w)
	self._saved_popupmessage.showMessage('<br>'.join(lines), timeout=timeout)
	self._saved_popupmessage.updatePosition(QtCore.QPoint((w.x()+w.width()/2),0))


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
			#if movie_path != self._current_quicktime:
			#	change_movie = True
		elif rows and rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
			movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')
			#if movie_path != self._current_quicktime:
			#	change_movie = True
			#self._current_quicktime = movie_path
		else:
			#self._current_quicktime = None
			change_movie = True
			movie_path = None

##		if movie_path:
##			self.gui.webView.setHtml("""
##			<body bgcolor="#444444" padding=0 border=0 margin=0>
##			</body></html>""")
##			# a/s tab
	if movie_path == self._current_quicktime:
		return
	else:
		self._current_quicktime = movie_path

	if movie_path and self.CONFIG['has_webview']:
		set_webview(self, self, movie_path)


def set_webview(self, parent_widget, movie_path='', resize_only=False):#, width=720, height=405):
	LOG('')
	parent_widget.setStyleSheet('')
	#self.gui.webView.show()

	width, height, resized = resize_thumb_webview(self, parent_widget)
	#self.gui.webView.setHtml('')
	#QtGui.QApplication.processEvents()
	#if resized:
	self.gui.webView.show()



##	movie_path = ''
##	if rows == -666:
##		if not self._current_quicktime:
##			LOG('quicktime already loaded')
##			return
##		movie_path = self._current_quicktime
##	elif rows and rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
##		movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')
##		if movie_path == self._current_quicktime:
##			return
##		self._current_quicktime = movie_path
##		LOG(movie_path)
##	else:
##		self._current_quicktime = None
##		LOG('no quicktime')

	#self.gui.thumbnailContainer.hide()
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
		#{parent_w}, {parent_h} / {width}, {height}
		args = locals().copy()
		args.update(self.DADDY.config_global['playback']['quicktime'])
		html = """
	        <body bgcolor="#444444" padding=0 border=0 margin=0>
	        <embed src="file:///{movie_path}"
	               width="{width}" height="{height}"
	               scale=tofit
	               controller=true
	               loop={loop}
	               showlogo=false
		           margin=0
		           padding=0
	               BGCOLOR = #444444
	               autoplay={auto_play}></embed><br>
	        </body></html>""".format(**args)
		print movie_path
		# {parent_w}, {parent_h}
		#self.thumbnail.hide()
		#self.gui.webView.hide()
		#self.gui.thumbnailContainer.hide()
		self.gui.webView.setHtml(html)
		self.gui.webView.show()
	else:
		#self.gui.thumbnailContainer.show()
		self.gui.webView.setHtml('')
		self.gui.webView.hide()
		#self.thumbnail.show()

"""
def ssetTHumbHEigHt(self):
	LOG('')
	#if not self.isVisible():
	#	return
	t = self.gui.thumbSucker23
	w,h = self.width(), self.height()

##	if self._thumbnail_current_size == (w,h):
##		return
##	else:
##		self._thumbnail_current_size = (w,h)

	h = int(w / 1.777777)
	t.resize(QtCore.QSize(w,h))
	t.setMinimumHeight(h)
	t.setMaximumHeight(h)
	self.gui.scrollArea.setMinimumHeight(h+40)
	self.gui.scrollArea.setMaximumHeight(h+40)
	#print 'thumb', w,h
"""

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


def resize_thumb_webview(self, parent_widget):
	LOG('')
	#parent_widget.setContentsMargin(0,0,0,0)
	#parent_w, parent_h = parent_widget.width(), parent_widget.height()

	#if hasattr(self.gui, 'mainFrame_right'):
	container_widget = self.gui.mainFrame_right
	rect = container_widget.visibleRegion().boundingRect()
	parent_w, parent_h = rect.width(), rect.height()
	#print parent_w, parent_h
	# kattemann:
	# ghhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhyyyyytgvbfc_widget.visibleRegion()

	#width, height = 720, 480
	width = parent_w# - 30 # is scrollbar visible
	if width > 720:
		width = 720
	height = int(width/1.7777)
	#width,height = 720,480
	#if hasattr(self.gui, 'mainFrame_right'):
	w,h = 12,12

	resized = False
	if (width, height) != self._webView_current_size:
		self.gui.webView.setMinimumSize(QtCore.QSize(width+w, height+h))
		self.gui.webView.setMaximumSize(QtCore.QSize(height, height+h))
		resized = True
		self._webView_current_size = (width, height)
##	else:
##		self.gui.webView.setMinimumSize(QtCore.QSize(width+20, height+20))
##		self.gui.webView.setMaximumSize(QtCore.QSize(height, height+20))
##
##		if hasattr(self.gui, 'infoFrame'):
##			self.gui.infoFrame.setMaximumWidth(width-10)
	#self.gui.webView.page().mainFrame().setContentsMargins(0,0,0,0)
	print 'web ',width, height
	return width, height, resized


def wheelEvent(self, event):
	LOG('')
	if event.modifiers() == Qt.ControlModifier:
		#numDegrees = event.delta() / 8
		#numSteps = numDegrees / 15.0
		mouseDirection = ('down','up')[event.delta()>0]
		if mouseDirection=='down':
			print 'down'
			self.gui.gridCombo.selectNext()
		else:
			self.gui.gridCombo.selectPrevious()


def showHIdeThumbnailBoxieThing(self, showHide):
	if showHide:
		self.gui.thumbSucker23.show()
	else:
		self.gui.thumbSucker23.hide()