import time
import qshot
from qshot.qt import QtGui,QtCore,Qt
from qshot import Path
import qshot.lib.helpers as h
import qshot.config as CONFIG
import qshot.loggers as _loggers
import qshot.loggers as _loggers
_logger = _loggers.register_logger('shame')
_DEBUG = _logger.debug

def is_local(f):
	if f.lower().startswith('c:/qvisten/solan')\
	   or f.lower().startswith('c:/qvisten/hakkebakke'):
		# goddamn symlink hack
		return False
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:')


def thumbnail_path_2015(entity_type, projectname, id,
                        source='', filename='', annotated=False):
	_DEBUG('')
	import qshot.sql.model as m # lazy import
	storage = qshot.storage(projectname)

	assert entity_type in m.TABLES.keys()
	assert projectname not in m.TABLES.keys()
	assert isinstance(id, (int,long))
	thumbdir = storage / 'thumbnails/{entity_type}/{id}/'.format(**locals())

	if entity_type in ('Note', qshot.ASSETFILE):
		if not source:
			raise Exception('Need source argument when entity_type is Note or Assetfile')
		thumbname = Path(source).stem
		thumbname = h.str_safe(thumbname) + '_%i.{0}'
	elif filename:
		thumbname = h.str_safe(filename) + '_%i.{0}'
	else:
		thumbname = 'thumbnail_%i.{0}'

	data = {
	    'root': storage / 'thumbnails',
	    'base': ('{projectname}/{entity_type}/{id}/{thumbname}'\
	             .format(projectname=projectname,
	                     entity_type=entity_type,
	                     thumbname=thumbname,
	                     id=id)),
	    #'ext':  ext,
	    #'sizes': sizes,
	    #'cache': thumbnail_source_backup(entity_type, projectname, id, source, annotated)
	}
	if source:
		data['cache'] = thumbnail_source_backup(entity_type, projectname, id, source, annotated)
	else:
		data['cache'] = None
	data['path'] = data['root'] + '/' + data['base']
	return data


def thumbnail_source_backup(entity_type, projectname, entity_id, source, annotated=False):
	_DEBUG('')
	import qshot.sql.model as m # lazy import
	if entity_type=='Version':
		return None
	assert entity_type in m.TABLES.keys()
	assert projectname not in m.TABLES.keys()
	assert isinstance(entity_id, (int,long))
	assert isinstance(source, basestring)
	storage = qshot.storage(projectname)

	if entity_type in (qshot.ASSETFILE, 'Note'):
		if annotated:
			source = Path(source)
			base, ext = source.splitext()
			source_backup = base + '_annotated' + ext
		else:
			source_backup = Path(storage + '/attachments',
				                 projectname, entity_type, entity_id,
			                     h.str_safe(Path(source).name))
	elif entity_type != 'Version':
		source_backup = Path(storage + '/thumbnail_source',
		                     projectname, entity_type, entity_id,
		                     h.str_safe(Path(source).name))
	else:
		source_backup
	return source_backup



def copy_source_image_th25(entity_type, projectname, entity_id, source):
	_DEBUG('')
	thumbpaths = thumbnail_path_2015(entity_type, projectname, entity_id, source)
	#LOG('%s, %s, %s' % (entity_type, id, source))
	source = Path(source)
	source_backup = Path(thumbpaths['cache'])

	source_exists = source not in ('.','') and source.exists()

	if source_exists and not source_backup.exists():
		source.copy(source_backup)
		#except:
		#	print 'FAIL', ent, source
	elif not source_exists:
		print 'MISSING', source

	return source_backup



def _obfuscate_MainWindow_initSlots_setPage(self, typ, button):
	callback = lambda x, t=typ: self.pages.set_page(self.project, t)
	button.clicked[bool].connect(callback)


##def _obfuscate_headerButton_contextMenu(self):
##	def contextMenuEvent(entity_type, event, button):
##		self._page_switch_menu.ENTITY_TYPE = entity_type
##		self._page_switch_menu.exec_(event.globalPos())
##
##	for thing in ('Overview', 'Asset', 'Sequence', 'Shot',
##	              'Version', qshot.ASSETFILE, 'Take', 'Movie'):
##		button = getattr(self, 'pageLink_'+thing)
##		button.contextMenuEvent = \
##	        lambda event, et=thing,  b=button: contextMenuEvent(et, event, button)

def _obfuscate_headerButton_contextMenu(self, header):

	def _setupHeaderButtonMenu(self, code, button):
		button.contextMenuEvent = lambda event, et=code,  b=button: \
		    self.contextMenuEvent(et, event, button)

	self._buttons = {}
	import qshot.gui.main_pages as mp

	for pageType in mp.PageManager.pages.keys():
		button = getattr(header, 'pageLink_'+pageType, None)
		if button:
			self._buttons[pageType] = button
			button.clicked[bool].connect(lambda x, t=pageType: \
			                             self._mainWindow.setPage(t))
			_setupHeaderButtonMenu(self, pageType, button)

def _obfuscate_ShotSidebar__accordionClearSelection(self, box, code):
	self.accordions[code].clear_selection.connect(
	    lambda b=box: b.clearSelection(blockSignals=False))


def _obfuscate_ShotDetails__connect_editSignal_to_setDirty(action, widget):
	# pyobfuscate lambda hack
	def focusBunny(widget):
		widget.setFocus()
	action.triggered[bool].connect(lambda x, w=widget: focusBunny(widget)) # pyobfuscate


def _obfuscate_ShotDetails__connect_valueChanged_to_save(widget, name, DADDY):
	widget.valueChanged.connect(
        lambda combo, value, key=name: scratch.save(DADDY, combo, key, value))


def _obfuscate_ShotDetails__connect_editSignal_to_setDirty(self, DADDY):
	import qshot.gui.pages.details_widgets as details_widgets
	import qshot.gui.pages.details_scratch as scratch
	import qshot.gui.tagEditor2 as tagEditor2
	for name, widget in self.widgets().items():
		if 'thumbnail' in name:
			continue

		if self.pconfig.HOTKEYS:
			hotkey = self.pconfig.CONFIG.get(name,
			                self.pconfig.CONFIG.get('f_'+name, {})).get('hotkey')

			if hotkey:
				def focusBunny(widget):
					widget.setFocus()
				action = QtGui.QAction(DADDY)
				action.setShortcut(hotkey)
				action.triggered[bool].connect(lambda x, w=widget: focusBunny(w)) # pyobfuscate
				DADDY.addAction(action)

		if isinstance(widget, details_widgets.ComboBox):
			# The ComboBox custom widgets emits signals for changes to lineEdit as well.
			# Use this for all editable combos
			# do we need editFinished or does it emit currentIndexChanged
			widget.valueChanged.connect(
		        lambda combo, value, key=name: scratch.save(DADDY, combo, key, value))

		elif isinstance(widget, QtGui.QComboBox):
			widget.currentIndexChanged[str].connect(
		        lambda value, n=name, w=widget: scratch.save(DADDY, w, n, value))

		elif isinstance(widget, (details_widgets.CompletionTextEdit,
	                             details_widgets.LineEdit)):
			widget.valueChanged.connect(lambda w=widget: self.set_dirty(True, w))
			widget.looseFocus.connect(lambda *x: self._on_widget_lost_focus(*x))

		elif isinstance(widget, (QtGui.QCheckBox)):
			widget.toggled[bool].connect(lambda x, w=widget: DADDY.save(w, x))

		elif isinstance(widget, (tagEditor2.TagEditor)):
			widget.valueChanged.connect(lambda *x: self._on_widget_lost_focus(*x))

		else:
			print TypeError("98981 - unsupported widget type: '%s' (%s)" \
		                    % (name, str(widget)))

	for rb, value in [(self.gui.rb_dialogueUnknown, None),
                  (self.gui.rb_dialogueNo, False),
                  (self.gui.rb_dialogueYes, True)]:
		rb.clicked.connect(lambda w=rb, v=value, *x:
	                           scratch.save(DADDY, w, 'has_dialogue', v))



@qshot.swallow
def doGroupColSummary(columnNames, ROWDATA):
	result = {}
	if len(ROWDATA) < 2:
		return {}
	sourcedata = ROWDATA[0]

	if 'projectname' not in sourcedata:
		# TaskStatus is missing expected columns
		return {}
	# this is too hard. assets are lazy
	if sourcedata['entity_type']=='Shot'\
	   and sourcedata['projectname'].startswith('solan')\
	   and 'SoSu' in ROWDATA:
		result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for k in CONFIG.SOLAN3_PUPPET_COUNT:
			result[k] = len([k for row in ROWDATA if row[k].value])
			if not result[k]:
				result[k] = ''
		if result:
			result

	if sourcedata['entity_type']=='Shot':
		sum_columns = ['anim_days','sched_setup_time','sched_light_time']
		result.update(dict((x,0) for x in sum_columns))
		for k in sum_columns:
			if k in ROWDATA[0]:
				result[k] = round(sum([row[k].value for row in ROWDATA if row[k].value]),1)

##	elif sourcedata['entity_type']=='Asset':# and sourcedata['projectname'].startswith('solan'):
##		shot_count = 0
##		for row in ROWDATA:
##			if row.shot_count.value:
##				shot_count += int(row.shot_count.value.split(' ')[0])
##		if shot_count:
##			result['shot_count'] = str(shot_count)
##
####		if sourcedata['projectname'].startswith('solan3'):
####			seqColumns = [x.code for x in columnList if x.columnGroup=='Sequences']
####			#result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
####			for k in seqColumns:
####				result[k] = len([k for row in ROWDATA if row[k].value])
####				if not result[k]:
####					result[k] = ''
####		if result:
####			result

	elif sourcedata['entity_type']=='Shot'\
	   and sourcedata['project']['technique']=='Stop Motion' \
	   and sourcedata.get('assets') not in (None,'deferred_assets'):
		#assets = dict((x['type'].lower(),[]) for x in sourcedata['assets'])
		assets_by_type = {}
		for row in ROWDATA:
			for x in row['assets'].value:
				assets_by_type.setdefault(x['type'].lower(),[])
				assets_by_type[x['type'].lower()].append(x['code'])
		if any([x for x in assets_by_type.values()]):
			result['assets'] = '%i pup, %i prp, %i set' % (len(set(assets_by_type.get('char',[]))),
		                                                   len(set(assets_by_type.get('prop', []))),
		                                                   len(set(assets_by_type.get('set', []))))

	elif 'bid_days' in columnNames:
		for k in ('bid_days','days_adjust','worked','remaining'):
			result[k] = sum([x[k].value for x in ROWDATA if x[k ].value])
			result[k] = round(result[k], 1)
	return result


def SmSidebar__getClearableComboFilters(self, entries):
	_DEBUG(unicode(entries))
	entries_cleaned = []
	other_filters = []
	if entries:
		assets_contains = []
		assets_not_contains = []
		for i, entry in enumerate(entries):
			if entry[2]:
				#if entry[0] == 'sm_passes':
				#	other_filters.append([entry])
				if entry[0] == 'sm_puppet_not':
					assets_not_contains.extend(entry[2])
				elif entry[0] == 'location':
					if entry[1] == 'is':
						assets_contains.append(entry[2])
					else:
						assets_not_contains.append(entry[2])
				elif entry[0] in ('sm_puppet', 'sm_prop_anim', 'location'):
					# hugo's happy refactor (no idea what it was)
					if entry[1] in ('is', 'contains'):
						assets_contains.extend(entry[2])
					else:
						assets_not_contains.extend(entry[2])
				else:
					other_filters.append(entry)

		if assets_contains:
			entries_cleaned.append(['assets', 'contains', assets_contains])
		if assets_not_contains:
			entries_cleaned.append(['assets', 'not_contains', sorted(set(assets_not_contains))])
	#print '\n'.join(map(str, entries_cleaned))
	return entries_cleaned, other_filters


_CHECKBOX_DEBUG = False

def checkBoxRect(view, rect): # 2.6.5 gridCheckBox
	cursorLocalPos = view.mapFromGlobal(QtGui.QCursor.pos())
	cursorLocalPos = QtCore.QPoint(cursorLocalPos.x(),
	                               cursorLocalPos.y() - view.header().height())
	#else:
	#	cursorLocalPos = self.parent().mapFromGlobal(QtGui.QCursor.pos())
	middle = rect.width() / 2
	checkBoxRect = QtCore.QRect(rect.x() + middle - 7, rect.y(), 18, 18)
	return checkBoxRect, cursorLocalPos, checkBoxRect.contains(cursorLocalPos)



def checkBoxDelegatePaint(self, painter, option, index, CheckBoxDelegate): # 2.6.5 gridCheckBox
	data = index.internalPointer().itemData[index.column()]
	icon = self.iconOff
	view = self.parent()
	cbRect, cursorLocalPos, hovering = None, None, None
	if (option.state & QtGui.QStyle.State_MouseOver):
		underCursor = view.underCursor['index']
		if (view.underCursor['index'].row(),
		    view.underCursor['index'].column()) == (index.row(),index.column()):
			cbRect, cursorLocalPos, hovering = checkBoxRect(view, option.rect)
##		#cursorLocalPos = self.parent().mapFromGlobal(QtGui.QCursor.pos())
##		#cursorLocalPos = QtCore.QPoint(cursorLocalPos.x(),
##		#                               cursorLocalPos.y() - self.parent().header().height())
####		##visualRect = self.parent().visualRect(index)
##		#hovering = cbRect.contains(cursorLocalPos)
##
####			#pos = event.pos()
####			#visualRect = self.parent().visualRect(index)
####			#localPos = cursorLocalPos.x() - self.parent().visualRect(index).x()
####			rect = option.rect
####			middle = rect.width() / 2
####			cbRect = QtCore.QRect(rect.x() + middle - 10, 0,
####		                                rect.width() - middle + 10, 50)
####			if cbRect.contains(cursorLocalPos):
####				print 'cbRect', QtGui.QCursor.pos().x(), mouseLocalX
####				underCursorTest = True
####			print 'localPos cursorLocalPos',cursorLocalPos
####			print 'localPos cbRect',cbRect
####			print
##	#mouseLocalX = self.parent().mapFromGlobal(QtGui.QCursor.pos()).x()
##	#print 'mus2', QtGui.QCursor.pos().x(), mouseLocalX

	if data['value']:
		if hovering:
			icon = data._columnConfig.get('iconHoverOn', self.iconHoverOn)
		else:
			icon = data._columnConfig.get('iconOn', self.iconOn)
	else:
		if hovering:
			icon = data._columnConfig.get('iconHoverOn', self.iconHoverOff)
		else:
			icon = data._columnConfig.get('iconOff', self.iconOff)

	super(CheckBoxDelegate, self).paint(painter, option, index, data, icon)

	if hovering and _CHECKBOX_DEBUG:
		painter.drawRect(cbRect)
		pen = QtGui.QPen(QtGui.QColor('white'))
		painter.setPen(pen)

		text = '%s  - %s/%s' % (hovering, index.row(), index.column())
		text += '\ncursorLocalPos:   x:%s y:%s ' % (cursorLocalPos.x(),cursorLocalPos.y())
		text += '\nrect:   x:%s y:%s w:%s h:%s' % (option.rect.x(),option.rect.y(),option.rect.width(),option.rect.height())
		text += '\ncbrect: x:%s y:%s w:%s h:%s' % (cbRect.x(),cbRect.y(),
		                                   cbRect.width(),cbRect.height())

		painter.drawText(option.rect, Qt.AlignLeft|Qt.AlignBottom, text)


def checBox_view_mouseReleaseEvent(self, event, indexes):
	tm = time.time()
	indexAt = self.indexAt(event.pos())
	cbRect, cursorLocalPos, hovering = checkBoxRect(self, self.visualRect(indexAt))
	#print '\ncbRect',cbRect
	#print 'cursorLocalPos',cursorLocalPos
	if hovering:
		item = indexAt.internalPointer()
		cell = item.itemData[indexAt.column()]
		if cell._columnConfig.datatype=='bool':
			print 'CLICKED CHECKBOX'
			self.CONTROLLER.signal_command.emit(u'save_multiple_sep2014',
				                                {'after_save_NEW_callback': None,
				                                 'entities': [(cell._rowSourceData['entity_type'],
				                                               cell._rowSourceData['id'])],
				                                 'tm': tm,
				                                 'key': cell.colName,
				                                 'highlight': False,
				                                 'value': not cell.value})
