import sys
EDIT = True
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
import qshot.entities.qgrid as qgrid
from qshot.entities.task.page.task_summary import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn


import qshot.icons2 as qicons
IS_DEV = False
class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None, **swallow):
		SOLAN = 'solan2' in projectname
		KNUTSEN = projectname == 'knutsen'
		_columns_config = [
			('hack',          '.',         'str',  False,   {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',   False,   {'hidden': not IS_DEV}),

		    qgrid.StatusColumn(gridConfig = gridConfig),
			('code',          'Name',      'str',  EDIT,   {'wordwrap': True,
		                                                    'delegate': 'shot'
##		                                                    'cellDelegateClass': SeqColorDelegate,
															}),
##			('seq2',          'Name2',      'str',  EDIT,   {'wordwrap': True,
##		                                                    'delegate': 'shot',
##		                                                    'cellDelegateClass': SeqColorDelegate_BoldAgainstWhite
##															}),

			('old_name',     ['Old Name','Sec per Day'][projectname=='knutsen'],
		     'str',  True, {'visible': projectname=='solan2',
		                    'private': projectname not in ('solan2','knutsen')}),

		    #('old_code',      'Old Name','str',    True   , {'private': projectname not in ('solan2','solan2_animatic2','knutsen')}),
			('title',         '',          'str',  EDIT,   {'wordwrap': True,
		                                                    'delegate': 'shot'}),



##		    ('animatic_2',     'Anmtc 2',  'str',      True   , {'wordwrap': True,
##		                                                         'lineBreaks': True,
##		                                                         'showTooltip': True,
##				                                                 'hidden': not SOLAN}),
##
##		    ('animatic_3',     'Anmtc 3',  'str',      True   , {'wordwrap': True,
##		                                                         'lineBreaks': True,
##		                                                         'showTooltip': True,
##				                                                 'hidden': not SOLAN}),

	    	#('description',    '',         'str',      EDIT,  {'showTooltip': True}),

			('cut_duration',   'Frames',    'int',  False, {}),
			('seconds',        '',          'int',  False, {}),
			('audio',          '',          'str',  True,  {'wordwrap': True, 'hidden': True}),
			('seq_grouping',   '',          'str',  True,  {'hidden': True}),

##			('movie_date',     '',          'int',  False, {'wordwrap': True,
##		                                                    'hidden': 'solan2_animatic' not in projectname}),
##			('asset_count',    '',          'int',  False, {'hidden': True}),
			('shot_count',     '',          'int',  False, {}),

			('location',       '',         'str',      True   , {'wordwrap': True, 'hidden': KNUTSEN}),
##		    ('int_ext',        'Int/Ext',  'str',      True   , {}),
		    ('time_of_day',    '',         'str',      True   , {'hidden': KNUTSEN}),
		    ('char_names',    ['Chars','Puppets'][projectname=='solan2'],
		                                   'str',      False  , {'hidden': 'solan2' not in projectname}),

			('description',   '',          'str',  EDIT,   {'wordwrap': True,
		                                                    'lineBreaks': True,
		                                                    'showTooltip': True}),

##			('path_root',      '',          'str',  True,  {'wordwrap': True,
##		                                                    'hidden': False}),
##			('screenplay',     '',          'str',  True,  {'hidden': False,
##		                                                    'showTooltip':True,
##		                                                    'lineBreaks': True}),
			#('path_thumbnail','',          'str',  False, {'wordwrap': True, 'hidden': not IS_DEV, 'private':True}),
			#('path_thumbnail_source','',   'str',  False, {'wordwrap': True, 'hidden': not IS_DEV, 'private':True}),
		]
		steps = config_tasks.get_steps('Sequence', projectname)
		#i = len(_columns_config)
		# insert after, INDCEX
		# find index of column after which we'll insert the task columns
		i = [i for i,x in enumerate(_columns_config) \
		    if isinstance(x, (list, tuple)) and x[0]=='location'][0]

		for y, step in enumerate(steps):
			headerIcon = config_tasks.get_step_icon(step)
			if headerIcon:
				headerIcon = headerIcon.getQPixmap()
			task_column = TaskSummaryColumn('task:'+step,
			                         step.capitalize(),
			                         editable = False,
			                         width = [66,30][SOLAN],
			                         step = step,
			                         hidden = step in ['Setup', 'Editorial', 'Render', 'Vfx', 'Comp'],
			                         headerIcon = headerIcon)
			_columns_config.insert(i+y, task_column)


		tooltips = {}
		no_grouping = ['code', 'thumbnail','id','hack','path_ref','path_thumbnail','path_thumbnail_source',]
		columns_width = {' ': 0,
		                 'asset_count': 50,
		                 'char_names': 228,
		                 'code': 68,
		                 'cut_duration': 48,
		                 'description': 222,
		                 'hack': 0,
		                 'id': 31,
		                 'location': 123,
		                 'movie_date': 71,
		                 'old_name': 50,
		                 'seconds': 36,
		                 'shot_count': 49,
		                 'task:cleanup': 27,
		                 'task:comp': 27,
		                 'task:shoot': 27,
		                 'task:vfx': 27,
		                 'thumbnail': 50,
		                 'time_of_day': 75,
		                 'title': 173}
		columns_hide = {}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		#self.set_colors()
		#self.set_tool_tip()
		1

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

	#def set_colors(self, *x, **xx):
	#	pass


import qshot.qgrid.delegates
from qshot.qt import QtGui, Qt

class SeqColorDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		import qshot.qt.color3 as color3
		import qshot.gui.pages.details_config_solan3 as config_solan3
		#reload(config_solan3)

		seqname = data.value
		if seqname in config_solan3.SEQ_COLORS:
			colorName = config_solan3.SEQ_COLORS[seqname]
			backgroundColor = color3.Color2(color3.namedColors[colorName]).qbrush
			fontColor =  QtGui.QColor(22,22,22)

			return fontColor, backgroundColor
		else:
			return super(SeqColorDelegate, self).getColors(painter, option, index, data)



class SeqColorDelegate_BoldAgainstWhite(qshot.qgrid.delegates.BaseDelegate):

	def paint(self, painter, option, index):
		painter.save()

		data = index.internalPointer().itemData[index.column()]
		value = data._rowSourceData['code']

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		font = QtGui.QFont()
		font.setBold(True)
		font.setPointSize(12)
		painter.setFont(font)

		import qshot.qt.color3 as color3
		import qshot.gui.pages.details_config_solan3 as config_solan3
		#reload(config_solan3)

		if value in config_solan3.SEQ_COLORS:
			colorName = config_solan3.SEQ_COLORS[value]
			fontColor =  color3.Color2(color3.namedColors[colorName]).qcolor
		else:
			fontColor =  QtGui.QColor('grey')

		backgroundColor = QtGui.QColor('white')
		painter.setPen(fontColor.toRgb())

		r = option.rect

		painter.drawText(r.x()+3,
			             r.y() + 2,
			             r.width() - 6,
			             r.height() - 2,
			             Qt.AlignLeft | Qt.AlignTop,
			             value)
		painter.restore()

	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		return QtGui.QColor('red'),QtGui.QColor('white')