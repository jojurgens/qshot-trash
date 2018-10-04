import datetime as dt
from qshot import Path
from qshot.qt import QtGui
import qshot.sm.gui.shotform_widgets as details_widgets
import qshot.sm.gui.shotform_scratch as scratch
from qshot.gui.widgets.tagEditor.tagEditor3 import TagEditor3
import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit
from qshot.qt.widgets.lineEdit2 import FunkyLineEdit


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

	elif isinstance(widget, FunkyLineEdit):
			print 'Connect FunkyLineEdit', widget.objectName()
			widget.funkyTextDone_notTested.connect(lambda: self.emitChanged())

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

##	self.pageGrid._on_data_edited({'column': {'code':colname},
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
    'anonymous2':  {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'C:/Users/jo/Downloads/585e4bcdcb11b227491c3396.png', 'thumbnail_source_date': '2018-02-13 23:26:12', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18675/585e4bcdcb11b227491c3396.png'), 'filmstrip': {}, 'thumbnail_source_filesize': 656.42, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18675/585e4bcdcb11b227491c3396_320.png', 'thumbnail_date': '2018-02-13 23:42:40', 'thumbnail': {'origin': 'C:/Users/jo/Downloads/585e4bcdcb11b227491c3396.png', 'fit': 'square', 'sizes': [(320, 320)], 'source_dimensions': (2305, 2174), 'source': 'C:/Users/jo/Downloads/585e4bcdcb11b227491c3396.png', 'source_date': '2018-02-13 23:26:12', 'date': '2018-02-13 23:42:40', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18675/585e4bcdcb11b227491c3396_320.png', 'source_filesize': 656.42}, 'thumbnail_source_dimensions': (2305, 2174)},
    'anonymous':  {'thumbnail_source_filesize': 69.29, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square', 'thumbnail_origin': 'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/889/thumbnail_320.png', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/906/thumbnail_320.png', 'thumbnail_date': '2016-05-26 15:35:22', 'thumbnail_source_date': '2015-11-02 11:41:53', 'thumbnail_source': 'S:/pipeline/qshot_storage2/thumbnail_source/User/906/thumbnail_320.png', 'thumbnail_source_dimensions': (320, 320)},
    'Outside Europe': {'thumbnail_source_filesize': 65.22, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square', 'thumbnail_origin': 'S:/pipeline/qshot_storage/thumbnails/User/829/thumbnail_320.png', 'thumbnail_path': 'S:/pipeline/qshot_storage/thumbnails/User/308/thumbnail_320.png', 'thumbnail_date': '2014-08-28 17:33:02', 'thumbnail_source_date': '2014-06-02 14:24:01', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/308/thumbnail_320.png', 'thumbnail_source_dimensions': (320, 320)},
    'Current Employee':{'thumbnail_source_filesize': 131.87, 'thumbnail_sizes': [(320, 320)], 'thumbnail_fit': 'square', 'thumbnail_origin': 'c:/users/joju/appdata/local/temp/screengrab_jo_2016-05-26_15.34.36.png', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/HACK SHIT/User/15/thumbnail_320.png', 'thumbnail_date': '2016-05-26 15:36:23', 'thumbnail_source_date': '2016-05-26 15:34:43', 'thumbnail_source': 'S:/pipeline/qshot_storage2/thumbnail_source/User/15/screengrab_jo_2016-05-26_15.34.36.png', 'thumbnail_source_dimensions': (291, 259)},
    'Former Employee':{'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17409/Mezzanine_258.jpg', 'thumbnail_source_date': '2017-10-10 12:21:32', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17409/Mezzanine_258.jpg', 'thumbnail_source_filesize': 290.73, 'thumbnail_fit': u'height', 'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17409/Mezzanine_258_320.png', 'thumbnail_date': '2017-10-10 12:21:38', 'thumbnail_source_dimensions': (1920, 1080)},
    'Student': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17411/2017_10_10_12_35_28_chrome.png', 'thumbnail_source_date': '2017-10-10 12:35:28', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17411/2017_10_10_12_35_28_chrome.png', 'thumbnail_source_filesize': 86.52, 'thumbnail_fit': u'height', 'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17411/2017_10_10_12_35_28_chrome_320.png', 'thumbnail_date': '2017-10-10 12:36:29', 'thumbnail_source_dimensions': (488, 445)},
    'Internship': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17411/2017_10_10_12_35_28_chrome.png', 'thumbnail_source_date': '2017-10-10 12:35:28', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17411/2017_10_10_12_35_28_chrome.png', 'thumbnail_source_filesize': 86.52, 'thumbnail_fit': u'height', 'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17411/2017_10_10_12_35_28_chrome_320.png', 'thumbnail_date': '2017-10-10 12:36:29', 'thumbnail_source_dimensions': (488, 445)},
    'Other Professions': {'thumbnail_source_filesize': 118, 'thumbnail_sizes': [(300, 300)], 'thumbnail_date': '2013-08-09 15:00:44', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Project/51/thumbnail_%i.png', 'thumbnail_origin': 'S:/pipeline/qshot_storage/misc/people/are.JPG', 'thumbnail_source_date': '2013-08-09 15:00:36', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/User/51/are.JPG', 'thumbnail_source_dimensions': (657, 634)},
    'Stop Motion': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:/users/jo/appdata/local/temp/wallace-and-gromit_converted-1140x678.jpg', 'thumbnail_source_date': '2018-01-31 17:17:58', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18481/wallace_and_gromit_converted_1140x678.jpg'), 'thumbnail_source_filesize': 132.41, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18481/wallace_and_gromit_converted_1140x678_320.png', 'thumbnail_source_dimensions': (0, 0), 'filmstrip': {}, 'thumbnail_date': '2018-01-31 17:17:59', 'thumbnail_crop': [204, 10, 731, 731], 'thumbnail': {'origin': 'c:/users/jo/appdata/local/temp/wallace-and-gromit_converted-1140x678.jpg', 'fit': 'square', 'sizes': [(0, 0)], 'source_dimensions': (0, 0), 'source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18481/wallace_and_gromit_converted_1140x678.jpg'), 'source_date': '2018-01-31 17:17:58', 'date': '2018-01-31 17:17:59', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18481/wallace_and_gromit_converted_1140x678_320.png', 'source_filesize': 132.41}},
    'Enthusiast': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/17410/2017_10_10_12_24_28_chrome.png', 'thumbnail_source_date': '2017-10-10 12:24:28', 'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/Assetfile/17410/2017_10_10_12_24_28_chrome.png', 'thumbnail_source_filesize': 685.51, 'thumbnail_fit': u'height', 'thumbnail_path': u'S:/pipeline/qshot_storage2/test/thumbnails//Assetfile/17410/2017_10_10_12_24_28_chrome_320.png', 'thumbnail_date': '2017-10-10 12:24:50', 'thumbnail_source_dimensions': (833, 669)},

    #'Stop Motion
    'Animator': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:/users/jo/appdata/local/temp/MuybridgeHorses.jpg', 'thumbnail_source_date': '2018-01-31 17:10:10', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18479/MuybridgeHorses.jpg'), 'thumbnail_source_filesize': 1294.58, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18479/MuybridgeHorses_320.png', 'thumbnail_source_dimensions': (0, 0), 'filmstrip': {}, 'thumbnail_date': '2018-01-31 17:10:11', 'thumbnail_crop': [46, 24, 950, 950], 'thumbnail': {'origin': 'c:/users/jo/appdata/local/temp/MuybridgeHorses.jpg', 'fit': 'square', 'sizes': [(0, 0)], 'source_dimensions': (0, 0), 'source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18479/MuybridgeHorses.jpg'), 'source_date': '2018-01-31 17:10:10', 'date': '2018-01-31 17:10:11', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18479/MuybridgeHorses_320.png', 'source_filesize': 1294.58}},
    'Modeller': {'thumbnail_sizes': [(0, 0)], 'thumbnail_origin': 'S:/pipeline/qshot_storage2/thumbnail_source/Asset/6673/screengrab_jo_2016-05-26_15.40.22.png', 'thumbnail_source_date': '2016-05-26 15:40:28', 'thumbnail_source': 'S:/pipeline/qshot_storage2/thumbnail_source/Asset/6673/screengrab_jo_2016-05-26_15.40.22.png', 'filmstrip': {}, 'thumbnail_source_filesize': 41.95, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18472/screengrab_jo_2016_05_26_15.40.22_320.png', 'thumbnail_date': '2018-01-31 16:50:00', 'thumbnail': {'origin': 'S:/pipeline/qshot_storage2/thumbnail_source/Asset/6673/screengrab_jo_2016-05-26_15.40.22.png', 'fit': 'square', 'sizes': [(0, 0)], 'source_dimensions': (0, 0), 'source': 'S:/pipeline/qshot_storage2/thumbnail_source/Asset/6673/screengrab_jo_2016-05-26_15.40.22.png', 'source_date': '2016-05-26 15:40:28', 'date': '2018-01-31 16:50:00', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18472/screengrab_jo_2016_05_26_15.40.22_320.png', 'source_filesize': 41.95}, 'thumbnail_source_dimensions': (0, 0)},
    'CG Generalist':{'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:/users/jo/appdata/local/temp/large-frontal.jpg', 'thumbnail_source_date': '2018-01-31 17:04:48', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18478/large_frontal.jpg'), 'thumbnail_source_filesize': 70.28, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18478/large_frontal_320.png', 'thumbnail_source_dimensions': (0, 0), 'filmstrip': {}, 'thumbnail_date': '2018-01-31 17:04:48', 'thumbnail_crop': [99, 0, 881, 881], 'thumbnail': {'origin': 'c:/users/jo/appdata/local/temp/large-frontal.jpg', 'fit': 'square', 'sizes': [(0, 0)], 'source_dimensions': (0, 0), 'source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18478/large_frontal.jpg'), 'source_date': '2018-01-31 17:04:48', 'date': '2018-01-31 17:04:48', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18478/large_frontal_320.png', 'source_filesize': 70.28}},
	'Compositor': {'thumbnail_sizes': [(0, 0)], 'thumbnail_origin': 'c:/users/jo/appdata/local/temp/Explosion-Nuclear-Bomb.jpg', 'thumbnail_source_date': '2018-01-31 16:54:29', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18474/Explosion_Nuclear_Bomb.jpg'), 'filmstrip': {}, 'thumbnail_source_filesize': 2925.84, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18474/Explosion_Nuclear_Bomb_320.png', 'thumbnail_date': '2018-01-31 16:54:31', 'thumbnail': {'origin': 'c:/users/jo/appdata/local/temp/Explosion-Nuclear-Bomb.jpg', 'fit': 'square', 'sizes': [(0, 0)], 'source_dimensions': (0, 0), 'source': 'c:/users/jo/appdata/local/temp/Explosion-Nuclear-Bomb.jpg', 'source_date': '2018-01-31 16:54:29', 'date': '2018-01-31 16:54:31', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18474/Explosion_Nuclear_Bomb_320.png', 'source_filesize': 2925.84}, 'thumbnail_source_dimensions': (0, 0)},
    'Lighter': {'thumbnail_sizes': [(0, 0)], 'thumbnail_origin': 'c:/users/jo/appdata/local/temp/dance-floor.jpg', 'thumbnail_source_date': '2018-01-31 16:56:20', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18475/dance_floor.jpg'), 'filmstrip': {}, 'thumbnail_source_filesize': 118.71, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18475/dance_floor_320.png', 'thumbnail_date': '2018-01-31 16:56:22', 'thumbnail': {'origin': 'c:/users/jo/appdata/local/temp/dance-floor.jpg', 'fit': 'square', 'sizes': [(0, 0)], 'source_dimensions': (0, 0), 'source': 'c:/users/jo/appdata/local/temp/dance-floor.jpg', 'source_date': '2018-01-31 16:56:20', 'date': '2018-01-31 16:56:22', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18475/dance_floor_320.png', 'source_filesize': 118.71}, 'thumbnail_source_dimensions': (0, 0)},
    'Production Designer': {'thumbnail_sizes': [(0, 0)], 'thumbnail_origin': 'C:/Users/jo/Downloads/7.jpg', 'thumbnail_source_date': '2018-01-31 16:59:03', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18476/7.jpg'), 'filmstrip': {}, 'thumbnail_source_filesize': 1618.75, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18476/7_320.png', 'thumbnail_date': '2018-01-31 16:59:11', 'thumbnail': {'origin': 'C:/Users/jo/Downloads/7.jpg', 'fit': 'square', 'sizes': [(0, 0)], 'source_dimensions': (0, 0), 'source': 'C:/Users/jo/Downloads/7.jpg', 'source_date': '2018-01-31 16:59:03', 'date': '2018-01-31 16:59:11', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18476/7_320.png', 'source_filesize': 1618.75}, 'thumbnail_source_dimensions': (0, 0)},
    'Look': {'thumbnail_sizes': [(0, 0)], 'thumbnail_origin': 'c:/users/jo/appdata/local/temp/t-edwina_joel-lighting_and_shading_with_arnold_for_maya-wk1-1405750059-thumb.jpg', 'thumbnail_source_date': '2018-01-31 17:01:27', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18477/t_edwina_joel_lighting_and_shading_with_arnold_for_maya_wk1_1405750059_thumb.jpg'), 'filmstrip': {}, 'thumbnail_source_filesize': 14.32, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18477/t_edwina_joel_lighting_and_shading_with_arnold_for_maya_wk1_1405750059_thumb_320.png', 'thumbnail_date': '2018-01-31 17:01:28', 'thumbnail': {'origin': 'c:/users/jo/appdata/local/temp/t-edwina_joel-lighting_and_shading_with_arnold_for_maya-wk1-1405750059-thumb.jpg', 'fit': 'square', 'sizes': [(0, 0)], 'source_dimensions': (0, 0), 'source': 'c:/users/jo/appdata/local/temp/t-edwina_joel-lighting_and_shading_with_arnold_for_maya-wk1-1405750059-thumb.jpg', 'source_date': '2018-01-31 17:01:27', 'date': '2018-01-31 17:01:28', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18477/t_edwina_joel_lighting_and_shading_with_arnold_for_maya_wk1_1405750059_thumb_320.png', 'source_filesize': 14.32}, 'thumbnail_source_dimensions': (0, 0)},
    'Illustrator': {'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'C:/Users/jo/Downloads/unnamed.png', 'thumbnail_source_date': '2018-01-31 17:14:56', 'thumbnail_source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18480/unnamed.png'), 'thumbnail_source_filesize': 245.47, 'thumbnail_fit': 'square', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18480/unnamed_320.png', 'thumbnail_source_dimensions': (0, 0), 'filmstrip': {}, 'thumbnail_date': '2018-01-31 17:14:58', 'thumbnail_crop': [250, 2, 1331, 1331], 'thumbnail': {'origin': 'C:/Users/jo/Downloads/unnamed.png', 'fit': 'square', 'sizes': [(0, 0)], 'source_dimensions': (0, 0), 'source': Path(u'S:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18480/unnamed.png'), 'source_date': '2018-01-31 17:14:56', 'date': '2018-01-31 17:14:58', 'path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/Assetfile/18480/unnamed_320.png', 'source_filesize': 245.47}}
}
# teeapot: _THUMBNAILS['Animation Director'] = _THUMBNAILS['Animator']
_THUMBNAILS['Animation Supervisor'] = _THUMBNAILS['Animator']
_THUMBNAILS['Animator, senior'] = _THUMBNAILS['Animator']
_THUMBNAILS['Animator 2d'] = _THUMBNAILS['Animator']
_THUMBNAILS['Lighter, Compositor'] = _THUMBNAILS['Lighter']
_THUMBNAILS['Lighting Artist'] = _THUMBNAILS['Lighter']
_THUMBNAILS['Texture / Look Dev Artist'] = _THUMBNAILS['Look']


for thumb in _THUMBNAILS.values():
	thumb['thumbnail'] = dict((k.replace('thumbnail_',''), v) \
	                          for k,v in thumb.items() if k.startswith('thumbnail_'))

def getFilters(self):
	conditions = []
	searchText = self.filterWidgets['search'].text()
	if searchText:
		textFilters = []
		for col in ['main_text',
	                'name',
		            'email',
		            'job_ad',
	                'additional_info',
	                'nationality',
	                'city',
	                'position',
	                'strengths']:
			textFilters.append([col, 'contains', searchText])
		conditions.append({'operator': 'or', 'conditions': textFilters})

	for name, widget in self.filterWidgets.items():
		if name not in ('search', 'show_hidden', 'submitted'):
			checked = [x.code for x in widget.getCheckedData()]
			if checked:
				conditions.append([name,'is',checked])

	if self.w.submittedCheckBox.isChecked():
		submitted = self.w.submitted.date().toPyDate()
		conditions.append(['submitted', 'larger_or_equal', submitted])
	if not self.w.showHidden.isChecked():
		conditions.append(['hidden','is',False])

	if conditions:
		# need to wrap in an extra condition dict because the first level gets
		# stripped away at some point (reader2.GET_FUCKSHIT passing filters as
		# **filters)
		conditions =  {'conditions': {'operator': 'all', 'conditions': conditions}}
		#print '#ed23-3 conditions', conditions
		#import pprint
		#pprint.pprint(conditions)
		return conditions
	else:
		return None


##if 1:
##	import time
##	def FIND(self, filters):
##		import qshot.sql.model as m
##		import qshot.sql.helpers as sqh
##		query = m.Candidate.query().order_by(m.Candidate.code)
##		if filters['search_text']:
##			C = m.Candidate
##			text = filters['search_text'].replace('*', '%')
##			text = '%{0}%'.format(text)
##
##			query = query.filter(m.OR(C.name.like(text),
##			                          C.main_text.like(text),
##			                          C.additional_info.like(text),
##			                          C.nationality.like(text),
##			                          C.city.like(text),
##			                          C.position.like(text),
##			                          C.position_tags.like(text),
##			                          C.worked_at_tags.like(text),
##			                          C.tagstr.like(text),
##			                          C.strengths.like(text)))
##
##		querystr = sqh.format_query(query)
##
##		tm = time.time()
##		entities = sqh.execute(querystr)
##
##		#sqh.print_query(query)
##		print 'Candidate QUERY', time.time()-tm
##
##		tm = time.time()
##		#entities = [e.extract() for e in entities]
##		for e in entities:
##			e['entity_type'] = 'Candidate'
##			e['projectname'] = 'Candidate-hack #9302'
####			if e['category']=='Outside Europe':
####				e['thumbnail'] = _THUMBNAILS['eisenstein']
####			elif e['category']=='Student':
####				e['thumbnail'] = _THUMBNAILS['mack']
####			elif e['category']=='Professional':
####				e['thumbnail'] = _THUMBNAILS['professional']
####			else:
##			e['thumbnail'] = _THUMBNAILS.get(e['category'],
##			                                 _THUMBNAILS['anonymous'])
##			e['_thumbnail'] = str(e['thumbnail'])
##		#prinxt 'Candidate EXTRACT', time.time()-tm
##		return entities

def afterLoad(entities):
	for e in entities:
		e['projectname'] = 'Candidate'
		e['entity_type'] = 'Candidate'
		if not e['_thumbnail']:
			e['thumbnail'] = _THUMBNAILS['anonymous2']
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
