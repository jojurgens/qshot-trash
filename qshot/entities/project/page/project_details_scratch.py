# -*- coding: utf-8-*-

# Absolute crap code. Most of this is deprecated or should be

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
from qshot.sql.model import Project
from qshot.lib.qpath import Path
import pprint

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))


def is_spinBox(widget):
	return isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox))

def load(self, rows, blockSignals=False):
	LOG.debug('set values on %i rows'%len(rows))
	if not rows:
		clear(self)
		return

	#set_webviewBABY(self, rows)

##	if self.dirty:
##		#projectss = ['project','projects'][
##		message = ('You have made changes to the previously selected item(s).\n'
##		           'Do you want to save them first?')
##		#self.__debug(message)
##		reply = QtGui.QMessageBox.question(self.gui.tabWidget,
##		                        'Unsaved changes', message,
##		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##		                        QtGui.QMessageBox.No)
##		if reply==QtGui.QMessageBox.Yes:
##			self.save()

	self.multi_selected = len(rows)>1
	self.initial_values = rows

	set_multi_enable_state(self)

	#def load(gui, data):
	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))

	for name, widget in fields.items():
		if name=='id':
			continue
		if name in rows[0]:
			if widget.whatsThis()=='single_entity_save' and self.multi_selected:
				if is_spinBox(widget):
					qth.setValue(widget, -1, blockSignals)
				else:
					qth.setValue(widget, '', blockSignals)
			else:
				set_widget_value(self, name, widget, rows, blockSignals)

	if self.SIDEBAR:
		if self.multi_selected:
			self.thumbnail.id = None
			self.thumbnail.setAcceptDrops(False)
		else:
			self.thumbnail.setAcceptDrops(True)
			self.thumbnail.id = rows[0]['id']

##	path_fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_path'))

	self.set_title(rows)

	try:
		self.gui.f_id.blockSignals(True)
		self.gui.f_id.setText(','.join(map(str, [row['id'] for row in rows])))
		self.gui.f_id.blockSignals(False)
	except:
		LOG.debug('missing id field')

	# Refresh gui and end busyCursor before loading webView.
	# It feels faster
	self.setCursor(Qt.ArrowCursor)
	LOG.debug('processEvents')
	QtGui.QApplication.processEvents() # hm, messes w notes?
	LOG.debug('processEvents done')

def set_webviewBABY(self, rows):
	change_movie = False
	if self.CONFIG['has_webview']:
		# this is same codeas in set+webview. Clean up after schema refactor
		movie_path = ''
		if rows == -666:
			#if not self.current_quicktime:
			#	return
			#movie_path = self.current_quicktime
			pass
		elif rows and rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
			movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')
			if movie_path != self.current_quicktime:
				change_movie = True
			#self.current_quicktime = movie_path
		else:
			#self.current_quicktime = None
			change_movie = True

		if change_movie:
			self.gui.webView.setHtml("""
			<body bgcolor="#444444" padding=0 border=0 margin=0>
			</body></html>""")

	# a/s tab
	if change_movie and self.CONFIG['has_webview']:
		set_webview(self, rows, self)

def set_artist_value(combo, code):
	LOG.debug(code)
	if not code:
		qth.setValue(combo, '', blockSignals=True)
	else:
		data_by_code = dict((d['shortname'], d) for d in combo.data)
		if code in data_by_shortname:
			qth.setValue(combo, code, blockSignals=True)
		else:
			LOG.warn("'%s' not in combo.data" % code)

def set_taskcombo_value(combo, key, code):
	LOG.debug(code)
	if not code:
		qth.setValue(combo, '', blockSignals=True)
	else:
		data_by_code = dict((d[key], d) for d in combo.data)
		if code in data_by_code:
			qth.setValue(combo, code, blockSignals=True)#, errors='warn')
		else:
			LOG.warn("'%s' not in combo.data" % code)


##def set_status_value(self, status):
##	if not status:
##		qth.setValue(combo, '', blockSignals=True)
##	else:
##		data_by_code = dict((d['code'], d) for d in combo.data)
##		if status in data_by_status:
##			qth.setValue(combo, status, blockSignals=True)
##		else:
##			print ValueError(value)

##	data_by_code = dict((d['code'], d) for d in self.data)
##	if value in data_by_code:
##		qth.setValue(self, data_by_code[value]['name'], blockSignals)
##		return
##	elif 'name' in self.data[0].keys():
##		data_by_name = dict((d['name'], d) for d in self.data)
##		if value in data_by_name:
##			qth.setValue(self, data_by_name[value], blockSignals)
##			return
##	print ValueError(value)

def set_taskbox_values(self, parent_entity_data):
	LOG.debug('')
	if parent_entity_data['tasks']=='deferred_load':
		QtCore.QTimer.singleShot(500, lambda: self.set_taskbox_values(parent_entity_data))
		return
	box = self.task_box

	if not parent_entity_data['tasks']:
		for step, row in box.rows.items():
			row.artist_combo.set_value('')
			row.status_combo.set_value('')
			return

	tasks = dict((t['step'],t) for t in parent_entity_data['tasks'])
	for step, row in box.rows.items():
		task = tasks.get(step)
		if not task:
			continue
		#row.artist_combo.set_value(task['usernames'])
		#set_artist_value(row.artist_combo, task['usernames'])
		#row.status_combo.set_value(task['status'])
		set_taskcombo_value(row.artist_combo, 'shortname', task['usernames'])
		set_taskcombo_value(row.status_combo, 'code', task['status'])

def on_taskbox_something_changed(self, what, step, data):
	LOG.debug('%s %s' % (what, step))
	#task = self.current_entity
	entity = self.initial_values[0]
	tasks = [t for t in entity['tasks'] if t['step']==step]
	#if not tasks:
	#	raise Exception('No task')
	#task = tasks[0]
	if tasks:
		if what=='artist':
			# hack, must be done in taskfilters or whatever gets the user list
			data['entity_type']='User'
		elif what=='status':
			data = data['code'] # status string, not record

		self.DADDY.set_task_value([('Task', tasks[0]['id'])],
		                          step, what, data)
	else:
		self.DADDY.set_task_value([(self.DADDY.page_type,
		                            self.current_entity['id'])],
		                          step, what, data)

##	import qshot.api.task as task_api
##
##	if what=='artist':
##		if data:
##			task_api.update(task, artist=data['id'], commit=False)
##		else:
##			task_api.update(task, None, commit=False)
##	elif what=='status':
##		if data:
##			task_api.update(task, status=data['code'], commit=False)
##		else:
##			task_api.update(task, status=None, commit=False)


	if not data:
		message = "Cleared %s on %s task on %s '%s'"\
		    % (what, step, entity['entity_type'], entity['code'])
	else:
		name = data # status as string
		if what=='artist':
			name = data['name']
		message = "Set %s to '%s' on %s task on %s '%s'"\
		    % (what, name, step, entity['entity_type'], entity['code'])

	#show_message(self.parent().parent().parent(), [message])
	self._sig_show_info_popup.emit([message], 3000)

	#self.DIRTY = True
	#self.gui.tasksContainer.setMaximumWidth(300)

##def clear_thumbnail(self, entity_type, id):
##	ENTITY = Project.query().filter(Project.id==id).one()
##	if ENTITY is not None:
##		ENTITY.path_thumbnail_source = None
##		ENTITY.path_thumbnail = None
##		ENTITY.session.commit()
##		self._sig_detailpage_save_updates.emit([
##	        (ENTITY.ID, 'path_thumbnail_source', None),
##	        (ENTITY.ID, 'path_thumbnail', None)])

##def save_thumbnail(self, entity_type, id, source, fit='width'):
##	"""
##	C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1/convert.exe
##	-define jpeg:size=640x480
##	"XXX.jpg"     -auto-orient     -thumbnail 300x  -gravity center -extent 300^x180  x/thumbnails/Project/357/thumbnail_320.jpg
##	"""
##	if not source: # clear thumbnail
##		raise Exception('path not set')
##	#clear_thumbnail(self, entity_type, sid)
##	#return True
##
##	thumbdir, thumbfile, sizes = qshot.gui.datatypes.thumbnail.thumbnail2.thumbnail_path('Project', id, [320])
##	target = thumbdir + thumbfile % 320
##
##	try:
##		str(source)
##	except:
##		QtGui.QMessageBox.critical(self.gui.centralwidget, u'ÆØÅ',
##		        (u'The selected image or a parent folder contains silly characters,\n'
##		         u'such as æ, ø, å. Please rename it first.'),
##		        QtGui.QMessageBox.Ok)
##		return False
##
##	convert = convert_thumbnail(self, source, target, fit=fit)
##	if not convert:
##		return
##
##	self.thumbnail.setImage(target)
##
####	# save original path to db
####	if refresh:
####		# only updating existing thumbnail, so dont save to db
####		return
##
##	thumb_tpl = '%s%s|%s' % (thumbdir, thumbfile, ','.join(map(str, sizes)))
##	ENTITY = Project.query().filter(Project.id==id).one()
##	if ENTITY is not None:
##		ENTITY.path_thumbnail_source = source
##		ENTITY.path_thumbnail = thumb_tpl
##		ENTITY.session.commit()
##
##	self._sig_show_info_popup.emit([
##	    'Saved '+source,
##	    'to '+target
##	], 1000)
##	self._sig_detailpage_save_updates.emit([
##	    (ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
##	    (ENTITY.ID, 'path_thumbnail', thumb_tpl)])
##
##	return thumb_tpl


##def convert_thumbnail(self, source, target, fit='width'):
##	import qshot.lib.image as image
##	try:
##		#image.convert(path, target, resize='320x320', crop='320x180+0+0', gravity='center', overwrite=True)
##		#flagstring='-thumbnail 320^x180 -gravity center -extent 320x180',
##		size = '320x'
##		extent = '320^x180'
##		if fit=='height':
##			size = 'x180'
##			extent = '320x180^'
####		extent = '300^x180' # huh?
####		size   = '300x180'
####		extent = '300x180'
##		image.convert(source, target,
##		              define = 'jpeg:size=640x480',
##		              flagstring = ('-auto-orient  -thumbnail {size}  '
##		                            '-gravity center -extent {extent}').format(**locals()),
##		              #thumbnail = '300x',
##		              #gravity = 'center',
##		              #extent = '320^x180',
##		              overwrite = True)
##		return True
##	except Exception as err:
##		prinxt err
##		# dont do gui stuff here, silly. move to caller
##		QtGui.QMessageBox.information(self.gui.details_tabWidget, 'Error',
##		                              ('Could not convert image.\n'
##		                               'Try saving it as png from Photoshop first.'),
##		                              QtGui.QMessageBox.Ok)
##		return False


def set_widget_value(self, name, widget, rows, blockSignals=False):
	LOG.debug(name)
	value = rows[0][name]
	multiple_values = False
	widget.blockSignals(blockSignals)
	if self.multi_selected:
		values = [row[name] for row in rows]
		multiple_values = not all([v==values[0] for v in values[1:]])
		multiple_values = not all([v in (False, None) for v in values])

		if multiple_values:
			#if name=='year':
			#	widget.setEnabled(False)

			if isinstance(widget, QtGui.QLineEdit):
				widget.setText('multiple values')

			elif isinstance(widget, QtGui.QCheckBox):
				widget.setTristate(True)
				widget.setCheckState(Qt.PartiallyChecked)
				text = (widget.text()+' (multiple values)')\
				    .replace(' (multiple values) (multiple values)',' (multiple values)')
				widget.setText(text)
				#widget.setStyleSheet('color: rgb(166,166,166)')
				widget.setEnabled(False)

			elif isinstance(widget, QtGui.QComboBox):
				widget._QCombo_setMultiValue(widget, True)
			else:
				LOG.warn('multiple_values: %s/%s' % (name, widget))
##		else:
##			if isinstance(widget, QtGui.QComboBox):
##				widget._QCombo_setMultiValue(widget, False)
##
##			if isinstance(widget, QtGui.QCheckBox):
##				widget.setTristate(False)
##				widget.setText(widget.text().split(' (multiple values)')[0])
##				#widget.setStyleSheet('')
##				widget.setChecked(value or False)
##				widget.setEnabled(True)
##
##			elif isinstance(widget, QtGui.QDateEdit):
##				# and rows[0][name] is None:
##				return
##			qth.setValue(widget, rows[0][name])

	if not multiple_values:
		# single value
		widget.setStyleSheet('')

		if name=='year': # project hack
			value = str(value)

		if isinstance(widget, QtGui.QComboBox):
			if value is None:
				value = '' # set to empty (first) combo item
			if isinstance(value, (int, long)):
				value = str(value)
			qth.setValue(widget, value, True)#._QCombo_setMultiValue(widget, False)
			widget.blockSignals(blockSignals)

			# remove 'multiple values' entry frtom combo if it has been set
			# THIS DOESNT WORK!
			items = [widget.itemText(i) for i in range(widget.count())]
			if 'multiple values' in items:
				widget.removeItem(widget.count()-1)

		elif is_spinBox(widget) and value is None:
			qth.setValue(widget, -1, True)

		elif isinstance(widget, QtGui.QDateEdit)\
		     and value is None:
			widget.setDate(QtCore.QDate.currentDate())

		elif isinstance(widget, QtGui.QCheckBox):
			widget.setTristate(False)
			widget.setText(widget.text().split(' (multiple values)')[0])
			#widget.setStyleSheet('')
			widget.setChecked(value or False)
			widget.setEnabled(True)

		else:
			# JAJAJAJAJ
			if name == 'tags' and isinstance(value, list):
				value = ', '.join(value)
			elif name == 'year' and isinstance(value, (int,long)):
				value = str(value)
			qth.setValue(widget, value, True)

		widget.blockSignals(False)


def set_multi_enable_state(self):
	LOG.debug('')
	for w in self.single_save_widgets:
		w.setDisabled(self.multi_selected)


def is_enabled(widget):
	LOG.debug('')
	if isinstance(widget, (QtGui.QLineEdit, QtGui.QComboBox)):
		return widget.isEnabled()
	return widget.isEnabled()


def clear(self):
	LOG.debug('')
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


def __get_values(self):
	LOG.debug('')
	values = {}
	fields = self.widgets()
##	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_'))
##	radiobuttons = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('rb_'))

	for name, widget in fields.items():
		if is_enabled(widget):
			values[name] = qth.getValue(widget)

	if self.page_type=='Project':
		if not self.gui.start_date_enable.checkState() and 'start_date' in values:
			del(values['start_date'])

		if not self.gui.due_date_enable.checkState() and 'due_date' in values:
			del(values['due_date'])

		if values['year'] not in (None, 'None', '', 'multiple values'):
			values['year'] = int(values['year'])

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
			v = None # no_value break
		elif v == '':
			v = None

		cleaned[k] = v

	if self.page_type=='Project' and 'fps' in cleaned:
		cleaned['fps'] = int(cleaned['fps'])

	cleaned['id'] = qth.getValue(self.gui.f_id) # use current entity
	return cleaned


def get_values(self):
	values = {}
	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))
	fields2 = self.widgets()
	for name, widget in fields.items():
		if is_enabled(widget):
			values[name] = qth.getValue(widget)

	if hasattr(self.gui, 'start_date_enable'):
		if not self.gui.start_date_enable.checkState() and 'start_date' in values:
			del(values['start_date'])
		if not self.gui.due_date_enable.checkState() and 'due_date' in values:
			del(values['due_date'])

	if values['year']:
		try:
			values['year'] = int(values['year'])
		except:
			pass # multiple values

	cleaned = {}
	for k, v in values.items():
		if v=='multiple values':
			continue

		if self.initial_values and self.initial_values[0].get(k) == v:
			continue

		if v in (-1, '', qshot._NO_VALUE):
			v = None

		cleaned[k] = v

	if cleaned.get('fps'):
		cleaned['fps'] = int(cleaned['fps'])

	cleaned['id'] = qth.getValue(self.gui.f_id)
	return cleaned


def create(self, values):
	LOG.debug('')
	if not values.get('code') and not values.get('name'):
		QtGui.QMessageBox.information(self,
	                    'Error', 'Name and/or Code not set',
	                    QtGui.QMessageBox.Ok)
		return

	if self.page_type=='Project':
		if not values['name']:
			import qshot.lib.helpers as h
			values['name'] = values['code']#h.str_safe(values['name'])
			qth.setValue(self.gui.f_name, values['name'])
		if not values['code']:
			import qshot.lib.helpers as h
			values['code'] = h.str_safe(values['name']).lower()
			qth.setValue(self.gui.f_code, values['code'])

	DIE = False # debug
	if DIE: # DIE = True
		return

	values = dict((k,v) for k,v in values.items() if v not in (None,''))
	if 'code' not in values:
		import qshot.lib.helpers as h
		values['code'] = h.str_safe(values['name'], scandinavian=True).lower()

	import qshot.sql.model as m
	projectnames = m.Project.find(m.Project.code==values['code'])
	if projectnames:
		QtGui.QMessageBox.warning(self,
	                    'Duplicate name', "A project with the code '%s' already exists. Please choose something else" % values['code'],
	                    QtGui.QMessageBox.Ok)
		return

	ENTITY = m.Project(**values)

	for key, value in values.items():
		if getattr(ENTITY, key, None) != value:
			LOG.critical('Possibly not saved: %s (%s)' % (key,value))

	ENTITY.add_to_session(True)

	self.gui.f_id.setText(str(ENTITY.id))

	self.dirty = False
	self.initial_values = [ENTITY.extract()]
	return self.initial_values


def save(self, values):
	try:
		LOG.debug(unicode(values))
	except:
		LOG.debug('')
	db_ids = values.pop('id')
	if not db_ids:
		new_projects = create(self, values)
		if not new_projects:
			return
		assert isinstance(new_projects, list)
		#self._sig_detailpage_save_new.emit(new_projects)
		return new_projects
	else:
		db_ids = map(int, db_ids.split(','))

	if not hasattr(self, '_table'):
		LOG.critical("self._table.query() ERROR")
		import qshot.sql.model as m
		self._table = m.Project

	entities = self._table.query().filter(self._table.id.in_(db_ids)).all()

	changed = []
	result_text = []

	for ENTITY in entities:
		for k, v in values.items():
			if not hasattr(ENTITY, k):
				#print 'no attr on project:',k
				continue
			original_value = getattr(ENTITY, k, None)

			if v==-1:
				v = None # no_value break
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
##				if k == 'path_root':
##					# model automatically modifies these columns when path_root is changed:
##					changed.append((ENTITY.ID, 'path_movie', ENTITY.path_movie))
##					changed.append((ENTITY.ID, 'path_offline', ENTITY.path_offline))
##					changed.append((ENTITY.ID, 'path_online', ENTITY.path_online))

	if not changed:
		show_message(self.gui.scrollAreaWidgetContents_2,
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
	try:
		self.appx.gui.showPopupThing(result_text, 2000)
	except:
		pass
	self.set_dirty(False, 'save done')

	return changed


def save_shot(self, values): # entity_type
	LOG.debug('')
	entity_type = 'Shot'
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

	if not hasattr(self, '_table'): # page_type
		LOG.critical("self._table.query() ERROR")
		import qshot.sql.model as m
		self._table = m.Shot

	entities = self._table.query().filter(self._table.id.in_(db_ids)).all()

	changed = []
	result_text = []

	for ENTITY in entities:
		for k, v in values.items():
			if not hasattr(ENTITY, k):
				#print 'no attr on project:',k
				continue
			original_value = getattr(ENTITY, k, None)

			if v==-1:
				v = None # no_value break
			if v in ('',None) and original_value in ('',None):
				continue
			elif v != original_value:
				if entity_type=='Project':
					name = ENTITY.name or ENTITY.code
				else:
					name = ENTITY.code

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
		show_message(self.gui.scrollAreaWidgetContents_2,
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


def show_message(widget, lines, timeout=2000):
	LOG.debug('')
	from qshot.qt.gpl.message import PopupMessageWidget
	popup = PopupMessageWidget(widget)
	popup.showMessage('<br>'.join(lines), timeout=timeout)
	popup.updatePosition(QtCore.QPoint((widget.x()+20),10))
	return popup

"""
Details.set_thumbnail failed
<qshot/entities/shot/page/shot_details.DetailsTab object at 0x0B3987C8> missing id field
Could not parse stylesheet of widget 0xb421158
Using config file in S:\gpac directory
Osmozilla initialized
Creating Osmozilla terminal
Failed to create compositor->video_out, did not find any suitable driver.[Compositor] Failed to initialize compositor: I/O Error
GF_COMPOSITOR_THREAD_INIT_FAILED : Deleting compositor.
[Terminal] Failed to create Compositor.
"""
def set_webview(self, rows, parent_widget):#, width=720, height=405):
	#self.current_quicktime = ''
	#self.gui.webView.hide()
	parent_widget.setStyleSheet('')
	#parent_widget.setContentsMargin(0,0,0,0)
	parent_w, parent_h = parent_widget.width(), parent_widget.height()

	if hasattr(self.gui, 'mainFrame_right'):
		parent_widget = self.gui.mainFrame_right
		rect = parent_widget.visibleRegion().boundingRect()
		parent_w, parent_h = rect.width(), rect.height()
		# kattemann:
		# ghhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhyyyyytgvbfc_widget.visibleRegion()

	#width, height = 720, 480
	width = parent_w# - 30 # is scrollbar visible
	if width > 720:
		width = 720
	height = int(width/1.7777)
	#width,height = 720,480
	if hasattr(self.gui, 'mainFrame_right'):
		w,h = 12,12
		self.gui.webView.setMinimumSize(QtCore.QSize(width+w, height+h))
		self.gui.webView.setMaximumSize(QtCore.QSize(height, height+h))
	else:
		self.gui.webView.setMinimumSize(QtCore.QSize(width+20, height+20))
		self.gui.webView.setMaximumSize(QtCore.QSize(height, height+20))

		if hasattr(self.gui, 'infoFrame'):
			self.gui.infoFrame.setMaximumWidth(width-10)
	#self.gui.webView.page().mainFrame().setContentsMargins(0,0,0,0)

	movie_path = ''
	if rows == -666:
		if not self.current_quicktime:
			LOG.debug('quicktime already loaded')
			return
		movie_path = self.current_quicktime
	elif rows and rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
		movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')
		if movie_path == self.current_quicktime:
			return
		self.current_quicktime = movie_path
		LOG.debug(movie_path)
	else:
		self.current_quicktime = None
		LOG.debug('no quicktime')
	self.gui.thumbnailContainer.hide()
	if movie_path:
		if not Path(movie_path).exists():
			self.gui.webView.setHtml(movie_path)
			self.gui.webView.show()
			return
		#{parent_w}, {parent_h} / {width}, {height}
		html = """
	        <body bgcolor="#444444" padding=0 border=0 margin=0>
	        <embed src="file:///{movie_path}"
	               width="{width}" height="{height}"
	               scale=tofit
	               controller=true
	               loop=false
	               showlogo=false
	               BGCOLOR = #444444
	               autoplay=True></embed><br>
	        </body></html>""".format(**locals())
		#print movie_path
		# {parent_w}, {parent_h}
		#self.thumbnail.hide()
		#self.gui.webView.hide()
		#self.gui.thumbnailContainer.hide()
		self.gui.webView.setHtml(html)
		self.gui.webView.show()
	else:
		self.gui.thumbnailContainer.show()
		self.gui.webView.setHtml('')
		self.gui.webView.hide()
		#self.thumbnail.show()



