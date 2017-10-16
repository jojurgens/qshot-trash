from qshot.qt import QtGui
import qshot.gui.pages.details_widgets as details_widgets
import qshot.gui.pages.details_scratch as scratch
from qshot.gui.widgets.tagEditor.tagEditor3 import TagEditor3
import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit


# TODO: Different widgets have slightly diferent signals and behaviour.

# For example, LineEdit has both valueChanged and looseFocus. I'm not sure
# _onTextChanged > is even called

def connectWidgetToSave(self, name, widget):
	"""Adapted from messy ugly ShotDetails `_obfuscate_ShotDetails__connect_editSignal_to_setDirty`.
	TRying to clean up this damn mess"""
	#for name, widget in self.widgets().items():
	#if 'thumbnail' in name:
	#	continue

##	if self.pconfig.HOTKEYS:
##		hotkey = self.pconfig.CONFIG.get(name,
##	                    self.pconfig.CONFIG.get('f_'+name, {})).get('hotkey')
##
##		if hotkey:
##			def focusBunny(widget):
##				widget.setFocus()
##			action = QtGui.QAction(DADDY)
##			action.setShortcut(hotkey)
##			action.triggered[bool].connect(lambda x, w=widget: focusBunny(w)) # pyobfuscate
##			DADDY.addAction(action)

	if isinstance(widget, details_widgets.ComboBox):
		# The ComboBox custom widgets emits signals for changes to lineEdit as well.
		# Use this for all editable combos
		# do we need editFinished or does it emit currentIndexChanged
		print 'Connect form combo', widget.objectName()
		widget.valueChanged.connect(lambda *x: self.emitChanged())

	elif isinstance(widget, QtGui.QComboBox):
		print 'Connect standard combo', widget.objectName()
		widget.currentIndexChanged[str].connect(lambda *x: self.emitChanged())

	elif isinstance(widget, (details_widgets.CompletionTextEdit,
                             details_widgets.LineEdit)):
		print 'Connect custom lineEdit', widget.objectName()
		widget.looseFocus.connect(lambda: self.emitChanged())

	elif isinstance(widget, (QtGui.QCheckBox)):
		print 'Connect custom checkBox', widget.objectName()
		widget.toggled[bool].connect(lambda *x: self.emitChanged())

	elif isinstance(widget, (TagEditor3)):
		print 'Connect custom TagEditor', widget.objectName()
		widget.valueChanged.connect(lambda *x: self.emitChanged())

	elif isinstance(widget, auto_resizing_text_edit.AutoResizingTextEdit):
		widget.looseFocus.connect(lambda *x: self.emitChanged())

	else:#f isinstance(QtGui.QWidget) and hasattr(widget, 'setText'):
		print TypeError("98981 - unsupported widget type: '%s' (%s)" \
	                    % (name, str(widget)))

def emitBadaBing(self, saved_changes):
	for k, v in saved_changes.items():
		if k!= 'id':
			args = {'column': {'code': k},
			        'rowdata': self.current_entity,
			        'value': v,
			        'highlight': True}
			self.widget.formSaved.emit(args)

##	self.GRID._on_data_edited({'column': {'code':colname},
##			                   'rowdata': self.current_entity,
##			                   'value':
##
##                              rowdata = {
##                                  'entity_type': 'Shot',
##                                  'id': int(self.gui.f_id.text())},
##                              value = value,
##                              highlight = True)


_THUMBNAILS = {
    'Professional': {'thumbnail_source_filesize': 134, 'thumbnail_sizes': [(300, 300)], 'thumbnail_origin': 'S:/pipeline/qshot_storage/misc/people/armando.jpg', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/User/826/thumbnail_%i.jpg', 'thumbnail_date': '2013-10-03 15:59:01', 'thumbnail_source_date': '2013-10-03 15:58:57', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/826/armando.jpg', 'thumbnail_source_dimensions': (720, 720)},
    'anonymous':  {'thumbnail_source_filesize': 69.29, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square', 'thumbnail_origin': 'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/889/thumbnail_320.png', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/906/thumbnail_320.png', 'thumbnail_date': '2016-05-26 15:35:22', 'thumbnail_source_date': '2015-11-02 11:41:53', 'thumbnail_source': 'S:/pipeline/qshot_storage2/thumbnail_source/User/906/thumbnail_320.png', 'thumbnail_source_dimensions': (320, 320)},
    'Outside Europe': {'thumbnail_source_filesize': 65.22, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square', 'thumbnail_origin': 'S:/pipeline/qshot_storage/thumbnails/User/829/thumbnail_320.png', 'thumbnail_path': 'S:/pipeline/qshot_storage/thumbnails/User/308/thumbnail_320.png', 'thumbnail_date': '2014-08-28 17:33:02', 'thumbnail_source_date': '2014-06-02 14:24:01', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/308/thumbnail_320.png', 'thumbnail_source_dimensions': (320, 320)},
    'Current Employee':{'thumbnail_source_filesize': 131.87, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square', 'thumbnail_origin': 'c:/users/joju/appdata/local/temp/screengrab_jo_2016-05-26_15.34.36.png', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/15/thumbnail_320.png', 'thumbnail_date': '2016-05-26 15:36:23', 'thumbnail_source_date': '2016-05-26 15:34:43', 'thumbnail_source': 'S:/pipeline/qshot_storage2/thumbnail_source/User/15/screengrab_jo_2016-05-26_15.34.36.png', 'thumbnail_source_dimensions': (291, 259)},
    'Former Employee':{'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17409/Mezzanine_258.jpg', 'thumbnail_source_date': '2017-10-10 12:21:32', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17409/Mezzanine_258.jpg', 'thumbnail_source_filesize': 290.73, 'thumbnail_fit': u'height', 'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17409/Mezzanine_258_320.png', 'thumbnail_date': '2017-10-10 12:21:38', 'thumbnail_source_dimensions': (1920, 1080)},
    'Student': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17411/2017_10_10_12_35_28_chrome.png', 'thumbnail_source_date': '2017-10-10 12:35:28', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17411/2017_10_10_12_35_28_chrome.png', 'thumbnail_source_filesize': 86.52, 'thumbnail_fit': u'height', 'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17411/2017_10_10_12_35_28_chrome_320.png', 'thumbnail_date': '2017-10-10 12:36:29', 'thumbnail_source_dimensions': (488, 445)},
    'Internship': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17411/2017_10_10_12_35_28_chrome.png', 'thumbnail_source_date': '2017-10-10 12:35:28', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17411/2017_10_10_12_35_28_chrome.png', 'thumbnail_source_filesize': 86.52, 'thumbnail_fit': u'height', 'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17411/2017_10_10_12_35_28_chrome_320.png', 'thumbnail_date': '2017-10-10 12:36:29', 'thumbnail_source_dimensions': (488, 445)},
    'Other Professions': {'thumbnail_source_filesize': 118, 'thumbnail_sizes': [(300, 300)], 'thumbnail_date': '2013-08-09 15:00:44', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Project/51/thumbnail_%i.png', 'thumbnail_origin': 'S:/pipeline/qshot_storage/misc/people/are.JPG', 'thumbnail_source_date': '2013-08-09 15:00:36', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/51/are.JPG', 'thumbnail_source_dimensions': (657, 634)},
    'Stop Motion': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17408/sock_puppet_scary.jpg', 'thumbnail_source_date': '2017-10-10 12:13:21', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17408/sock_puppet_scary.jpg', 'thumbnail_source_filesize': 247.17, 'thumbnail_fit': u'height', 'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17408/sock_puppet_scary_320.png', 'thumbnail_date': '2017-10-10 12:13:26', 'thumbnail_source_dimensions': (820, 500)},
    'Enthusiast': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17410/2017_10_10_12_24_28_chrome.png', 'thumbnail_source_date': '2017-10-10 12:24:28', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17410/2017_10_10_12_24_28_chrome.png', 'thumbnail_source_filesize': 685.51, 'thumbnail_fit': u'height', 'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17410/2017_10_10_12_24_28_chrome_320.png', 'thumbnail_date': '2017-10-10 12:24:50', 'thumbnail_source_dimensions': (833, 669)},
}
for thumb in _THUMBNAILS.values():
	thumb['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
	                          for k,v in thumb.items() if k.startswith('thumbnail_'))

def getFilters(self):
	conditions = []
	searchText = self.filterWidgets['search'].text()
	if searchText:
##			                          main_text
##			                          additional_info
##			                          nationality
##			                          city
##			                          position
##			                          position_tags
##			                          worked_at_tags
##			                          tagstr
##			                          strengths.like(text))
		textFilters = []
		for col in ['main_text',
	                'additional_info',
	                'nationality',
	                'city',
	                'position',
	                'strengths']:
			textFilters.append([col, 'contains', searchText])
		conditions.append({'operator': 'or', 'conditions': textFilters})

##			{'conditions': [{'conditions': [['tagstr', 'is', [u'a. ws.cont door']]],
##						     'operator': 'all'}],
##			 'operator': 'all'}
##
##		# need to wrap in an extra condition dict because the first level gets
##		# stripped away at some point (reader2.GET_FUCKSHIT passing filters as
##		# **filters)
	if conditions:
		conditions =  {'conditions': {'operator': 'all', 'conditions': conditions}}
		import pprint
		pprint.pprint(conditions)
		return conditions
	else:
		return None


#combo.checkStateChanged.connect(
#    lambda entries: self.setClearButtonVisibility(state=len(entries)>0))
#combo.finishedEditing.connect(
#    lambda entries: self.onChanged())

if 1:
	import time
	def FIND(self, filters):
		import qshot.sql.model as m
		import qshot.sql.helpers as sqh
		query = m.Candidate.query().order_by(m.Candidate.code)
		if filters['search_text']:
			C = m.Candidate
			text = filters['search_text'].replace('*', '%')
			text = '%{0}%'.format(text)

			query = query.filter(m.OR(C.name.like(text),
			                          C.main_text.like(text),
			                          C.additional_info.like(text),
			                          C.nationality.like(text),
			                          C.city.like(text),
			                          C.position.like(text),
			                          C.position_tags.like(text),
			                          C.worked_at_tags.like(text),
			                          C.tagstr.like(text),
			                          C.strengths.like(text)))

		querystr = sqh.format_query(query)

		tm = time.time()
		entities = sqh.execute(querystr)

		#sqh.print_query(query)
		print 'Candidate QUERY', time.time()-tm

		tm = time.time()
		#entities = [e.extract() for e in entities]
		for e in entities:
			e['entity_type'] = 'Candidate'
			e['projectname'] = 'Candidate-hack #9302'
##			if e['category']=='Outside Europe':
##				e['thumbnail'] = _THUMBNAILS['eisenstein']
##			elif e['category']=='Student':
##				e['thumbnail'] = _THUMBNAILS['mack']
##			elif e['category']=='Professional':
##				e['thumbnail'] = _THUMBNAILS['professional']
##			else:
			e['thumbnail'] = _THUMBNAILS.get(e['category'],
			                                 _THUMBNAILS['anonymous'])
			e['_thumbnail'] = str(e['thumbnail'])
		#prinxt 'Candidate EXTRACT', time.time()-tm
		return entities

def afterLoad(entities):
	for e in entities:
		e['entity_type'] = 'Candidate'
		e['projectname'] = 'Candidate-hack #9302'
		e['thumbnail'] = _THUMBNAILS.get(e['category'],
	                                     _THUMBNAILS['anonymous'])
		e['_thumbnail'] = str(e['thumbnail'])
	return entities



##	##		if filters['active'] and filters['long_gone']:
##	##			query = query.filter(m.or_(m.Candidate.active==True,
##	##			                           m.Candidate.long_gone==True))
##	##		elif not filters['active'] and not filters['long_gone']:
##	##			query = query.filter(m.or_(m.Candidate.active==True, m.Candidate.long_gone==True))
##
##
##		if filters.get('conditions'):
##			# HACKY SCHMACKY
##			query = query.filter(m.Candidate.id.in_(filters['conditions']['conditions'][0][2]))
##
##		elif filters:
##			if filters['search_text']:# and len(filters['search_text'])>2:
##				clauses, text = [], filters['search_text'].replace('*', '%')
##				if len(text)<3:
##					for k in ('firstname', 'lastname'):
##						clauses.append(getattr(m.Candidate, k).like('{0}%'.format(text)))
##				else:
##					clauses.append(m.Candidate.name.like(text))
##				query = query.filter(m.or_(*clauses))
##
##			if filters['active']:
##				query = query.filter(m.Candidate.active==True)
##			if filters['assign_tasks']:
##				query = query.filter(m.Candidate.assign_tasks==True)
##			if filters.get('location'):
##				query = query.filter(m.Candidate.location==filters['location'])
##			if not filters['long_gone']:
##				query = query.filter(m.Candidate.long_gone==False)



{'Current Employee': {
    'thumbnail_date': '2016-05-26 15:36:23',
    'thumbnail_fit': 'square',
    'thumbnail_origin': 'c:/users/joju/appdata/local/temp/screengrab_jo_2016-05-26_15.34.36.png',
    'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/15/thumbnail_320.png',
    'thumbnail_sizes': [(320, 320)],
    'thumbnail_source': 'S:/pipeline/qshot_storage2/thumbnail_source/User/15/screengrab_jo_2016-05-26_15.34.36.png',
    'thumbnail_source_date': '2016-05-26 15:34:43',
    'thumbnail_source_dimensions': (291, 259),
    'thumbnail_source_filesize': 131.87},
 'Enthusiast': {
     'thumbnail_date': '2017-10-10 12:24:50',
     'thumbnail_fit': u'height',
     'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17410/2017_10_10_12_24_28_chrome.png',
     'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17410/2017_10_10_12_24_28_chrome_320.png',
     'thumbnail_sizes': [(320, 320)],
     'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17410/2017_10_10_12_24_28_chrome.png',
     'thumbnail_source_date': '2017-10-10 12:24:28',
     'thumbnail_source_dimensions': (833, 669),
     'thumbnail_source_filesize': 685.51},
 'Former Employee': {
     'thumbnail_date': '2017-10-10 12:21:38',
     'thumbnail_fit': u'height',
     'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17409/Mezzanine_258.jpg',
     'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17409/Mezzanine_258_320.png',
     'thumbnail_sizes': [(320, 320)],
     'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17409/Mezzanine_258.jpg',
     'thumbnail_source_date': '2017-10-10 12:21:32',
     'thumbnail_source_dimensions': (1920, 1080),
     'thumbnail_source_filesize': 290.73},
 'Internship': {
     'thumbnail_date': '2017-10-10 12:36:29',
     'thumbnail_fit': u'height',
     'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17411/2017_10_10_12_35_28_chrome.png',
     'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17411/2017_10_10_12_35_28_chrome_320.png',
     'thumbnail_sizes': [(320, 320)],
     'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17411/2017_10_10_12_35_28_chrome.png',
     'thumbnail_source_date': '2017-10-10 12:35:28',
     'thumbnail_source_dimensions': (488, 445),
     'thumbnail_source_filesize': 86.52},
 'Other Professions': {
     'thumbnail_date': '2013-08-09 15:00:44',
     'thumbnail_origin': 'S:/pipeline/qshot_storage/misc/people/are.JPG',
     'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Project/51/thumbnail_%i.png',
     'thumbnail_sizes': [(300, 300)],
     'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/51/are.JPG',
     'thumbnail_source_date': '2013-08-09 15:00:36',
     'thumbnail_source_dimensions': (657, 634),
     'thumbnail_source_filesize': 118},
 'Outside Europe': {
     'thumbnail_date': '2014-08-28 17:33:02',
     'thumbnail_fit': 'square',
     'thumbnail_origin': 'S:/pipeline/qshot_storage/thumbnails/User/829/thumbnail_320.png',
     'thumbnail_path': 'S:/pipeline/qshot_storage/thumbnails/User/308/thumbnail_320.png',
     'thumbnail_sizes': [(320, 320)],
     'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/308/thumbnail_320.png',
     'thumbnail_source_date': '2014-06-02 14:24:01',
     'thumbnail_source_dimensions': (320, 320),
     'thumbnail_source_filesize': 65.22},
 'Professional': {
     'thumbnail_date': '2013-10-03 15:59:01',
     'thumbnail_origin': 'S:/pipeline/qshot_storage/misc/people/armando.jpg',
     'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/User/826/thumbnail_%i.jpg',
     'thumbnail_sizes': [(300, 300)],
     'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/826/armando.jpg',
     'thumbnail_source_date': '2013-10-03 15:58:57',
     'thumbnail_source_dimensions': (720, 720),
     'thumbnail_source_filesize': 134},
 'Stop Motion': {
     'thumbnail_date': '2017-10-10 12:13:26',
     'thumbnail_fit': u'height',
     'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17408/sock_puppet_scary.jpg',
     'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17408/sock_puppet_scary_320.png',
     'thumbnail_sizes': [(320, 320)],
     'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17408/sock_puppet_scary.jpg',
     'thumbnail_source_date': '2017-10-10 12:13:21',
     'thumbnail_source_dimensions': (820, 500),
     'thumbnail_source_filesize': 247.17},
 'Student': {
     'thumbnail_date': '2017-10-10 12:36:29',
     'thumbnail_fit': u'height',
     'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17411/2017_10_10_12_35_28_chrome.png',
     'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17411/2017_10_10_12_35_28_chrome_320.png',
     'thumbnail_sizes': [(320, 320)],
     'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17411/2017_10_10_12_35_28_chrome.png',
     'thumbnail_source_date': '2017-10-10 12:35:28',
     'thumbnail_source_dimensions': (488, 445),
     'thumbnail_source_filesize': 86.52},
 'anonymous': {
     'thumbnail_date': '2016-05-26 15:35:22',
     'thumbnail_fit': 'square',
     'thumbnail_origin': 'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/889/thumbnail_320.png',
     'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/906/thumbnail_320.png',
     'thumbnail_sizes': [(320, 320)],
     'thumbnail_source': 'S:/pipeline/qshot_storage2/thumbnail_source/User/906/thumbnail_320.png',
     'thumbnail_source_date': '2015-11-02 11:41:53',
     'thumbnail_source_dimensions': (320, 320),
     'thumbnail_source_filesize': 69.29}
}

for thumb in _THUMBNAILS.values():
	thumb['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
	                          for k,v in thumb.items() if k.startswith('thumbnail_'))