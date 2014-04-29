# 38738739
	#set_webviewBABY(self, rows)
# 393983897
	""" SIDEBAR
	if self.SIDEBAR:
		if self.multi_selected:
			self.thumbnail.id = None
			self.thumbnail.setAcceptDrops(False)
		else:
			self.thumbnail.setAcceptDrops(True)
			self.thumbnail.id = rows[0]['id']
	"""

##	path_fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_path'))
# 39398398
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
	LOG('')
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
# 23093939
	"""
	if self.page_type=='Project':
		if not self.gui.start_date_enable.checkState() and 'start_date' in values:
			del(values['start_date'])

		if not self.gui.due_date_enable.checkState() and 'due_date' in values:
			del(values['due_date'])

		if values['year'] not in (None, 'None', '', 'multiple values'):
			values['year'] = int(values['year'])
	"""
		if not task:
			continue
		#row.artist_combo.set_value(task['usernames'])
		#set_artist_value(row.artist_combo, task['usernames'])
		#row.status_combo.set_value(task['status'])
		set_taskcombo_value(row.artist_combo, 'shortname', task['usernames'])
		set_taskcombo_value(row.status_combo, 'code', task['status'])

def on_taskbox_something_changed(self, what, step, data):
	LOG('%s %s' % (what, step))
	#task = self.current_entity
	entity = self.initial_values[0]
	tasks = [t for t in entity['tasks'] if t['step']==step]
	#if not tasks:
def create(self, values):
	LOG('')
	if not values.get('code') and not values.get('name'):
		QtGui.QMessageBox.information(self.gui.details_tabWidget,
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
	import qshot.sql.model as m
	self._table = m.Project # FIX THIS, IS SO STUPID

	ENTITY = self._table(**values)

	for key, value in values.items():
		if getattr(ENTITY, key, None) != value:
			print 'Possibly not saved: %s (%s)' % (key,value)

	self._table.session.add(ENTITY)
	self._table.session.commit()

	self.gui.f_id.setText(str(ENTITY.id))

	self.dirty = False
	self.initial_values = [ENTITY.extract()]
	return self.initial_values
		self.DADDY.set_task_value([('Task', tasks[0]['id'])],
		                          step, what, data)
	else:
		self.DADDY.set_task_value([(self.DADDY.page_type,
		                            self.current_entity['id'])],


##	import qshot.api.task as task_api
##	reload(task_api)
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
##	"C:\Users\joju\SkyDrive\pix\Giorgio_Vasari_-_The_battle_of_Marciano_in_Val_di_Chiana_-_Google_Art_Project.jpg"     -auto-orient     -thumbnail 300x  -gravity center -extent 300^x180   S:/pipeline/qshot_storage/thumbnails/Project/357/thumbnail_320.jpg
##	"""
##	if not source: # clear thumbnail
##		raise Exception('path not set')
##	#clear_thumbnail(self, entity_type, id)
##	#return True
##
##	thumbdir, thumbfile, sizes = thumbnail2.thumbnail_path('Project', id, [320])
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
##		                        QtGui.QMessageBox.No)
##		if reply==QtGui.QMessageBox.Yes:
##			self.save()"""
# 03039039
	"""
	# 98989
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
				widget._QCombo_setMultiCock(widget, True)

			else:
				print 'multiple_values', name, widget

# 3938938
##		else:
##			if isinstance(widget, QtGui.QComboBox):
##				widget._QCombo_setMultiCock(widget, False)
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



##			# remove 'multiple values' entry frtom combo if it has been set
##			# THIS DOESNT WORK!
##			items = [widget.itemText(i) for i in range(widget.count())]
##			if 'multiple values' in items:
##				widget.removeItem(widget.count()-1)



""" MULTISAVE
def set_multi_enable_state(self):
	LOG('')
	for w in self.single_save_widgets:
		w.setDisabled(self.multi_selected)
"""

	#def set_values(gui, data):
	fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))

	for name, widget in fields.items():
		if name=='id':
			continue
		""" MULTISAVE
		if name in rows[0]:
			if widget.whatsThis()=='single_entity_save' and self.multi_selected:
				if is_spinBox(widget):
					qth.setValue(widget, -1)
				else:
					qth.setValue(widget, '')
			else:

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
