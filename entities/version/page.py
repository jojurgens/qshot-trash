from qshot.qt import QtCore
import qshot.lib.qpath.pathstr as pathstr
import qshot.lib.helpers as h
import qshot.gui.pages.entity_page
##import qshot.gui.pages.version.version_columnconfig as columnconfig
##import qshot.gui.pages.version.version_toolbar as version_toolbar
import qshot.loggers as loggers
from qshot.qgrid.columns import Column

from qshot.loggers import register_logger
_LOGNAME = 'qshot.entities.version.page'
_debug = register_logger(_LOGNAME).debug

class VersionColumns(object):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.VersionColumns').debug
	def __init__(self):
		self.__debug('')
		_columns_config = [
		    # code            name           type        editable  hidden   html   config
			('hack',          '.',           'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			('thumbnail',     'Thumbnail',   'image',    False,   None),
			('id',            'id',          'id',       False,   {'hidden': True}),

			('shotname',      'Shot',        'str',      False,    {'hidden': True, 'wordwrap': True}),
			('code',          'Code',        'str',      False,    {'hidden': True, 'wordwrap': True}),
			('name',          'Name',        'str',      False,    {'wordwrap': True}),
			('status',        'Status',      'str',      False,    {'hidden': True}),

			('summary_dates', 'Dates',       'str',      False,    {'html': True}),
			('summary_frames','Frames',      'str',      False,    {'html': True}),
			('errors',        'Errors',      'str',      False,    {'html': True}),

			('source_in',     'Source In',   'int',      False,    {'hidden': True}),
			('source_out',    'Source Out',  'int',      False,    {'hidden': True}),
			('length',        'Length',      'int',      False,    {'hidden': False}),

			('oldest',      'Oldest frame',   'str',     False,    {'hidden': True}),
			('newest',      'Newest frame',   'str',     False,    {'hidden': True}),
			('age_difference','Render Time Range', 'str',False,    {'hidden': True}),
			('days',        'render Days',    'int',     False,    {'hidden': True}),

			('size',          'Size',         'int',     False,    {'hidden': False}),
			('missing_frameranges', 'Missing','str',     False,    {}),
			('equal_length',  'Equal Length', 'str',     False,    {}),
			('overshoot',     'Overshoot',    'str',     False,    {})
		]
		_columnWidths = {'summary_dates': 130, 'name': 90, 'thumbnail': 105,
		                 'summary_frames': 130, 'errors': 200,
		                 'status': 43, 'newest': 57,
		                 'days': 50, 'shotname': 82, 'overshoot': 34,
		                 'length': 45, 'equal_length': 36,  'oldest': 68,
		                 'missing_frameranges': 67, 'source_in': 0, 'age_difference': 54, 'hack': 0,
		                  'source_out': 0, 'id': 0, 'size': 62}

		self.columns = []
		columnconfig = []
		for code, name, datatype, editable, config in _columns_config:
				col = {
					'code':     code,
					'name':     code,
					#'grouping': code not in  no_grouping,
				    'width':    _columnWidths.get(code, 50),
					'nicename': name,# or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					#'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				#if code in columns_width:
				#	col['width'] = columns_width[code]

				self.columns.append(Column(**col))

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])

class MediaColumns(object):
	__debug = register_logger(_LOGNAME + '.MediaColumns').debug
	def __init__(self):
		self.__debug('')
		_columns_config = [
			('hack',          '.',           'str',    False,   {'width':15, 'hidden':True, 'private':True}),
			('id',            'id',          'id',     False,   {'hidden': True}),
			('code',          'Name',        'str',    False,   None),
			('type',          'Type',        'str',    False,   {'hidden': True}),
			('length',        'Length',      'str',    False,   None),
			('modified',      'Date',        'str',    False,   None),
			('path_absolute', 'Path',        'str',    False,   None),
		]

		self.columns = []
		columnconfig = []
		for code, name, datatype, editable, config in _columns_config:
				col = {
					'code':     code,
					'name':     code,
					#'grouping': code not in  no_grouping,
				    #'width':    _columnWidths.get(code, 50),
					'nicename': name,# or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					#'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				#if code in columns_width:
				#	col['width'] = columns_width[code]

				self.columns.append(Column(**col))

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		#self.set_colors()
		#self.set_tool_tip()



class VersionPage(qshot.gui.pages.entity_page.EntityPage):
	type = 'Version'

	load_media_from_versionpage = QtCore.pyqtSignal(list)

	__debug = loggers.register_logger(_LOGNAME +'.VersionPage').debug
	__signal = loggers.register_logger(_LOGNAME +'.VersionPage.signals').warn
	__critical = loggers.register_logger(_LOGNAME +'.VersionPage').critical

	_column_config = VersionColumns()

	def __init__(self, *args, **kwargs):
		self.__critical('')
		super(VersionPage, self).__init__(*args, **kwargs)


##	def build(self):
##		return self.build_old()


	def _set_toolbar(self, width=None, height=None):
		self.__debug('')
		tb = VersionToolbar(self.widget, self,
		                    height = 25,
		                    ENTITY_TYPE = self.type,
		                    PROJECTNAME = self.projectname,
		                    STEPS = None,
		                    APP_ID = self._app_id,
		                    DADDY = self,
		                    view_controller = self.CONTROLLER) # todo: self.classes
		return tb

	def load(self, data):
		if not data:
			self.__critical('no data; abort')
			self.clear()
			return
		self.__critical('%i data entries'%len(data))

		versions, shot = None, None
		if data[0]['type'] == 'Shot': # temp hackarooni when this  is called whens selcting shot row
			versions = []
			for shot in data:
				versions.extend(shot['versions'])
				for version in shot['versions']:
					version.__SHOTNAME__X__ = shot['code']
	##				sourcedata.append(v)
	#			versions.extend(d['versions'])
			data = versions
			del(versions, shot)

		versiondata = [extract_version_data(d) for d in data]

		self.CONTROLLER.updateView(versiondata, emit_layout_changed = True)

	def _on_selection_changed(self, rows):
		self.__signal('')
		versions = [r.sourcedata for r in rows]
		self.widget.load_media_from_versionpage.emit(versions)

		#import qshot.gui.pages.version.version_scratch as scratch
		#reload(scratch)
		#scratch.media_load(self, version_ids)

def CODE(v):
	code = v.code.split(v.step)[-1].replace('-fullres','')
	return code

def ERRORS(version):
	if not version or not version._errors:
		return ''
	err = []
	for line in version._errors.split(';;'):
		if line.startswith('#1'):
			err.append('<font color=red>%s</font>'%line[3:])
		elif line.startswith('#2'):
			err.append('<font color=yellow>%s</font>'%line[3:])
		else:
			err.append(line[3:])
	return '<br>'.join(err)


def extract_version_data(v):
	_debug(str(v))
	# todo: this belongs somewhere else
	versiondata = []
	#for i, v in enumerate(data):
	#	v = data[0]

	# dont do this - requres a query if media not fetched:
##	fullres = [m for m in v['media'] if m.type=='fullres']
##	proxy   = [m for m in v['media'] if m.type=='proxy']
##
##	# use fullres or proxy for file display
##	# todo: pass which? what iof only one exists?
##	if fullres:
##		files = fullres[0]
##	elif proxy:
##		files = proxy[0]
##	else:
##		files = []

	size = pathstr.size_pretty('', v.size)
	code = CODE(v)

	def table_row(k, v):
		return '<tr><td><b><font color="#808080">%s:</font></b></td><td><font color=#C0C0C0>%s</font></td></tr>' % (k, v)

	size = pathstr.size_pretty('', v.size)
	summary_frames = [
	        table_row('Size',              size),
	        table_row('Length',            v.length),
	        table_row('Missing',    v.missing_frameranges or 0),
	        #table_row('Equal Length',      ('no','yes')[v.equal_length]),
	        #table_row('Overshoot',         ('no','yes')[v.overshoot is True])
	]
	summary_frames = '<table>%s</table>' % '\n'.join(summary_frames)

	summary_dates = [
	        table_row('Age', h.time_ago(v.newest).replace(' ago','')),

	        table_row('Oldest', '%s' % v.oldest.strftime('%b %d, %y')),
	        table_row('Newest', '%s' % v.newest.strftime('%b %d, %y')),

##	        table_row('Oldest frame', '%s (%s)'\
##	                  % (v.oldest.strftime('%b %d, %y'), h.time_ago(v.oldest))),
##	        table_row('Newest frame', '%s (%s)'\
##	                  % (v.newest.strftime('%b %d, %y'), h.time_ago(v.newest))),
	        #table_row('Days',  v.days),
	        table_row('Range', '%s days' % v.age_difference),
	        ]
	summary_dates = '<table>%s</table>' % '\n'.join(summary_dates)

	versiondata = {
            'id': v.id,
	        'code': v.code,
	        'name': v.name,
	        'summary_frames': summary_frames,
	        'summary_dates': summary_dates,
	        'shotname': getattr(v, '__SHOTNAME__X__', -1),
	        'status': '',
	        'errors': ERRORS(v),
	        'length': v.length,
            'date': v.newest,
            'missing_frameranges': v.missing_frameranges,
            'path': '%s/%s' % (v.path_root, v.path_base),
	        'size': size,
		    'hello': 'skjedw39'
    }
	return versiondata


class MediaPage(qshot.gui.pages.entity_page.EntityPage):
	type = 'Media'

	__critical = loggers.register_logger(_LOGNAME+'.MediaPage').critical

	_column_config = MediaColumns()

	def __init__(self, *args, **kwargs):
		self.__critical('')
		super(MediaPage, self).__init__(*args, **kwargs)

	def build(self):
		return self.build_old()

	def load(self, data):
		if not data:
			self.__critical('no data; abort')
			self.clear()
			return
		self.__critical('%i data entries'%len(data))

		data = [d.extract() for d in data]
		self.CONTROLLER.updateView(data, emit_layout_changed = True)


from qshot.qt.widgets import busySpinner
from qshot.lib.qpath import Path
from qshot.gui.toolbar import *
import qshot.gui.toolbar2 as tb2
import qshot.gui.menus2 as menus2


TASKFILTERS = False
PLAYBUTTONS = True

class _ToolbarButtons(object):
	__logname = 'qgui.toolbars._ToolbarButtons'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_play_button(self, owner, layout, label='Play', w=25, h=20): # w 60
		return tb2.make_iconbutton(owner, layout, label,
		                            qicons.film.play_darktheme,
		                            self._emit_play,
		                            #iconWidth=18, iconHeight=18,
		                            tooltip = 'Play Sequence in Rv (Control+Spacebar)'
		                            )


	def add_play_selected_button(self, owner, layout, label='Play Selected', w=25, h=20):
		return tb2.make_iconbutton(owner, layout, label,
		                            qicons.film.play_smallArrow_darktheme,
		                            self._emit_play_selected,
		                            tooltip = 'Play Selected Shots in Rv (Spacebar)')


	def add_play_options_button(self, owner, layout, label='Playback Options', w=25, h=20):
		button = tb2.make_iconbutton(owner, layout, label,
		                              qicons.film.playback_config,
		                              iconWidth=21, iconHeight=17,
		                              tooltip = 'Playback options')
		menu = menus2.PlaybackOptionsMenu(self, self.DADDY.globalGridConfig)
		button.setMenu(menu)

		menu.set_playback_option.connect(self.set_playback_option)
		return button, menu


	def _emit_play(self, *x):
		self.__signal('emit play')
		self.play.emit()


	def _emit_play_selected(self, *x):
		self.__signal('emit play_selected')
		self.play_selected.emit()


	def add_export_button(self, owner, layout):
		return tb2.make_iconbutton(owner, layout, '',
		                       qicons.film.film_grey,
		                       self.export,
		                       tooltip = 'Export shots to Quicktime with Rvio')


class VersionToolbar(tb2.ToolBar, _ToolbarButtons):

	play          = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export        = QtCore.pyqtSignal()
	#set_playback_option = QtCore.pyqtSignal(str, str)

	__debug = qshot.loggers.register_logger(_LOGNAME+'.VersionToolbar').debug
	__signal = qshot.loggers.register_logger(_LOGNAME+'.signals').warn

	steps = ('anim','light','render','vfx','comp')

	def __init__(self, parent, owner, width=None, height=None, color=None,
	             horizontal=True, view_controller=None, DADDY=None,
	             ENTITY_TYPE='', PROJECTNAME='', STEPS=None, APP_ID=None):
		self.__debug('')
		self.entity_type = ENTITY_TYPE
		self.projectname = PROJECTNAME
		self.steps = STEPS
		self._app_id = APP_ID
		self.DADDY = DADDY
		self.owner = owner

		super(VersionToolbar, self).__init__(parent, width, height, color,
		                                     horizontal, view_controller)


	def add_items(self):
		self.__debug('')
		tb2.add_spacer(self.mainLayout, 10, 1, False)
		self.add_play_button(None, self.mainLayout, label='')
		self.add_play_selected_button(None, self.mainLayout, label='')
		#self.add_play_options_button(None, self.mainLayout, label='')

		tb2.add_spacer(self.mainLayout, 1, 1, False)
		self.add_step_combo(None, self.mainLayout)

		self.mainLayout.addWidget(QtGui.QCheckBox('Show Current Only'))

		tb2.add_spacer(self.mainLayout, 10, 1, True)


	def add_step_combo(self, owner, layout):
		self.__debug('')
		steps = ('block','light','comp')
		self.stepCombo = StepCombo(owner, layout, steps=steps)
		#if not CONFIG.DOUBLE_TOOLBAR:
		#	self.stepCombo.setMaximumWidth(40)
		self.__signal('connect StepCombo.currentIndexChanged > ToolBar._emit_step_selected')
		self.stepCombo.currentIndexChanged.connect(self._emit_step_selected)


	def _emit_step_selected(self, *x):
		self.__signal('emit toolbar_step_selected')
		self.toolbar_step_selected.emit(self.stepCombo.getValue())


	def set_step(self, step, blockSignals):
		self.__debug(step)
		try:
			self.stepCombo.setValue(step, blockSignals)
		except:
			self.__debug('stepCombo error')



if __name__=='__main__':
	VersionPage().show()