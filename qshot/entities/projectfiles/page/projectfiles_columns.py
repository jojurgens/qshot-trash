import time
from qshot.qt import QtGui
from qshot.qgrid.columns import Column
from qshot.loggers import register_logger
import qshot.qgrid.data
import qshot.qgrid.delegates
import qshot.programs.dragon.cuts as cuts

_LOGNAME = 'qshot.entities.user.page.user_columns'

class CutTextCell(qshot.qgrid.data.Cell):
	def set_data(self):
		tm = time.time()
		super(CutTextCell, self).set_data()

		tooltip = self._columnConfig.tooltip
		colname = self._columnConfig.code
		if colname in self._rowSourceData['calculations']:
			tooltip += '<br><b>%s</b>' % self._rowSourceData['calculations'][colname]
		self.tooltip = tooltip

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

class CutTextDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data, **kwargs):
		fontColor, backgroundColor = super(CutTextDelegate, self)\
		    .getColors(painter, option, index, data, **kwargs)
		code = self.columnSingle.code
		if code in ('shotname', 'seq_in', 'seq_out', 'length_shot'):
			fontColor = QtGui.QColor(117,244,255)
		elif code in ('seq_audio_in', 'seq_audio_out', 'length_audio', 'offset_sec_str', 'audio_shot_name'):
			fontColor = QtGui.QColor(255,194,160)
		elif code in ('pre_silence', 'head', 'tail', 'post_silence'):
			fontColor = QtGui.QColor(178,255,160)
		else:
			fontColor = QtGui.QColor(255,249,160)
		#data['tooltip'] = 'sdjskjfkdjfkdjf'

		return fontColor, backgroundColor


IS_DEV = False
class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, projectname=None, **swallow):
		self.__debug('')
		SM = projectname in ('hakkebakke','solan3')
		_columns_config = [
			('hack',          '.',        'str',   False,  {'width':15, 'hidden':True, 'private':True}),
			('step',          '',         'str',   False,  {}),
			('master',        '',         'bool',  False,  {'hidden':True}),
			('exists',        '',         'bool',  False,  {'hidden':True}),
			('date',          '',         'str',   False,  {}),
			('code',          'Path',     'str',   False,  {}),
		]

		columns_width = {}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
##				    'cellDelegateClass': CutTextDelegate,
##				    'cellClass': CutTextCell,
##				    'tooltip': cuts.HELP.get(code,''),
##				    #'toolTip': cuts.HELP.get('code',''),
##					#'grouping': code not in  no_grouping,

					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)
				#col['headerName'] = code

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])