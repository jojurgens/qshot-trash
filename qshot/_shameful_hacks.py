
def is_local(f):
	if f.lower().startswith('c:/qvisten/solan')\
	   or f.lower().startswith('c:/qvisten/hakkebakke'):
		# goddamn symlink hack
		return False
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:')


import qshot.sql.model as m
from qshot import Path
import qshot.lib.helpers as h
STORAGE_SERVER = 'S:/pipeline/qshot_storage2'

def thumbnail_path_2015(entity_type, projectname, id,
                        source='', filename='', annotated=False):
	assert entity_type in m.TABLES.keys()
	assert projectname not in m.TABLES.keys()
	assert isinstance(id, (int,long))
	thumbdir = Path(STORAGE_SERVER + 'thumbnails/{entity_type}/{id}/'.format(**locals()))

	if entity_type in ('Note', 'Assetfile'):
		if not source:
			raise Exception('Need source argument when entity_type is Note or Asetfile')
		thumbname = Path(source).stem
		thumbname = h.str_safe(thumbname) + '_%i.{0}'
	elif filename:
		thumbname = h.str_safe(filename) + '_%i.{0}'
	else:
		thumbname = 'thumbnail_%i.{0}'

	data = {
	    'root': Path(STORAGE_SERVER + '/thumbnails'),
	    'base': ('{projectname}/{entity_type}/{id}/{thumbname}'\
	             .format(projectname=projectname, entity_type=entity_type,
	                     thumbname=thumbname, id=id)),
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


def thumbnail_route_saves_hackbang(what, *args, **kwargs):

	if what == 'note_dropped_attachment':
		import qshot.thumbnail.entity_types as th25_entity_types
		return th25_entity_types.save_note_thumbnail_th25(*args, **kwargs)

	elif what == 'note_annotated_attachment':
		import qshot.thumbnail.entity_types as th25_entity_types
		return th25_entity_types.save_note_thumbnail_th25(*args, **kwargs)

	elif what in ('gallery_create', 'CreateAsset',
	              'EntityPage__on_received_drop'):
		import qshot.api.thumbnail as api_thumbnail
		return api_thumbnail.create(*args, **kwargs)

	elif what == 'EntityPage__on_received_drop':
		import qshot.gui.thumbnail
		qshot.gui.thumbnail.save_thumbnail(*args, **kwargs)
	else:
		raise Exception('fuck faen')

##	elif placeholder:
##		return (STORAGE_SERVER2 + 'placeholders/',
##		        '%s_%%s.png' % placeholder, [290])
##	return []

def thumbnail_source_backup(entity_type, projectname, entity_id, source, annotated=False):
	if entity_type=='Version':
		return None
	assert entity_type in m.TABLES.keys()
	assert projectname not in m.TABLES.keys()
	assert isinstance(entity_id, (int,long))
	assert isinstance(source, basestring)

	if entity_type in ('Assetfile', 'Note'):
		if annotated:
			source = Path(source)
			base, ext = source.splitext()
			source_backup = base + '_annotated' + ext
		else:
			source_backup = Path('S:/pipeline/qshot_storage2/attachments',
				                 projectname, entity_type, entity_id,
			                     h.str_safe(Path(source).name))
	elif entity_type != 'Version':
		source_backup = Path('S:/pipeline/qshot_storage2/thumbnail_source',
		                     projectname, entity_type, entity_id,
		                     h.str_safe(Path(source).name))
	else:
		source_backup
	return source_backup



def copy_source_image_th25(entity_type, projectname, entity_id, source):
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



# api.gallery
##def _do_copy_source_image(entity_type, projectname, entity_id, source):
##	#LOG('%s, %s, %s' % (entity_type, id, source))
##	source = Path(source)
##	thumbpaths = shame.thumbnail_path_2015(entity_type, projectname,
##	                                       entity_id, source)
##
##	if entity_type == 'Assetfile':
##		source_backup = Path('S:/pipeline/qshot_storage/attachments',
##		                     entity_type, entity_id, source.name)
##	else:
##		source_backup = Path('S:/pipeline/qshot_storage/thumbnail_source',
##		                     entity_type, entity_id, source.name)
##
##	source_exists = source!= '.' and source.exists()
##
##	if source_exists and not source_backup.exists():
##		try:
##			source.copy(source_backup)
##		except:
##			print 'FAIL', ent, source
##	elif not source_exists:
##		print 'MISSING', source
##
##	return source_backup

# thumbnail.thumbnail
##def copy_source_image(entity_type, entity_id, source):
##	LOG('%s, %s, %s' % (entity_type, id, source))
##	source = Path(source)
##
##	if entity_type == 'Assetfile':
##		source_backup = Path('S:/pipeline/qshot_storage/attachments',
##		                     entity_type, entity_id, source.name)
##	else:
##		source_backup = Path('S:/pipeline/qshot_storage/thumbnail_source',
##		                     entity_type, entity_id, source.name)
##
##	source_exists = source!= '.' and source.exists()
##
##	if source_exists and not source_backup.exists():
##		try:
##			source.copy(source_backup)
##		except:
##			print 'FAIL', ent, source
##	elif not source_exists:
##		print 'MISSING', source
##
##	return source_backup

##def copy_source_image_to_cache(entity_type, entity_id, source):
##	#LOG('%s, %s, %s' % (entity_type, id, source))
##	source = Path(source)
##	shame = 1
##
##	if entity_type == 'Assetfile':
##		source_backup = Path('S:/pipeline/qshot_storage/attachments',
##		                     entity_type, entity_id, source.name)
##	else:
##		source_backup = Path('S:/pipeline/qshot_storage/thumbnail_source',
##		                     entity_type, entity_id, source.name)
##
##	source_exists = source!= '.' and source.exists()
##
##	if source_exists and not source_backup.exists():
##		try:
##			source.copy(source_backup)
##		except:
##			print 'FAIL', ent, source
##	elif not source_exists:
##		print 'MISSING', source
##
##	return source_backup


def __thumbnailX_path2(entity_type='', id=None):
	# used by filmstrip
	return Path(STORAGE_SERVER + 'thumbnails/%s/%i/' % (entity_type, id))


def __thumbnailX_path(entity_type='', id=None, sizes=None, thumbnail=True,
                   placeholder='drop_image'):
	if id:
		thumbdir = (STORAGE_SERVER + 'thumbnails/',
		            '{entity_type}/{id}/'.format(**locals()))
		if thumbnail:
			return (thumbdir[0],
			        thumbdir[1] + 'thumbnail_%i.{0}',
			        sizes)
	elif placeholder:
		return (STORAGE_SERVER + 'placeholders/',
		        '%s_%%s.png' % placeholder, [290])
	return []



def _obfuscate_MainWindow_initSlots_setPage(self, typ, button):
	callback = lambda x, t=typ: self.pages.set_page(self.project, t)
	button.clicked[bool].connect(callback)


def _obfuscate_headerButton_contextMenu(self):
	def contextMenuEvent(entity_type, event, button):
		self._page_switch_menu.ENTITY_TYPE = entity_type
		self._page_switch_menu.exec_(event.globalPos())

	for thing in ('Overview', 'Asset', 'Sequence', 'Shot',
	              'Version', 'Assetfile', 'Take'):
		button = getattr(self, 'pageLink_'+thing)
		button.contextMenuEvent = \
	        lambda event, et=thing,  b=button: contextMenuEvent(et, event, button)


def _obfuscate_ShotSidebar__accordionClearSelection(self, box, code):
	self.accordions[code].clear_selection.connect(
	    lambda b=box: b.clear_selection(blockSignals=False))


def _obfuscate_ShotDetails__connect_editSignal_to_setDirty(action, widget):
	# pyobfuscate lambda hack
	def focusBunny(widget):
		widget.setFocus()
	action.triggered[bool].connect(lambda x, w=widget: focusBunny(widget)) # pyobfuscate


def _obfuscate_ShotDetails__connect_valueChanged_to_save(widget, name, DADDY):
	widget.valueChanged.connect(
        lambda combo, value, key=name: scratch.save(DADDY, combo, key, value))


def _obfuscate_ShotDetails__connect_editSignal_to_setDirty(self, DADDY):
	from qshot.qt import QtGui,QtCore,Qt
	import qshot.gui.pages.details_widgets as details_widgets
	import qshot.gui.pages.details_scratch as scratch
	for name, widget in self.widgets().items():
		if 'thumbnail' in name:
			continue
		hotkey = self.pconfig.CONFIG.get(name,self.pconfig.CONFIG.get('f_'+name, {})).get('hotkey')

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

		elif isinstance(widget, details_widgets.TagWidget):
			widget.valueChanged.connect(lambda *x: self._on_widget_lost_focus(*x))

		else:
			print TypeError("98981 - unsupported widget type: '%s' (%s)" \
		                    % (name, str(widget)))

	for rb, value in [(self.gui.rb_dialogueUnknown, None),
                  (self.gui.rb_dialogueNo, False),
                  (self.gui.rb_dialogueYes, True)]:
		rb.clicked.connect(lambda w=rb, v=value, *x:
	                           scratch.save(DADDY, w, 'has_dialogue', v))