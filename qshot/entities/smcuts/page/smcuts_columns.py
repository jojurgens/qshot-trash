import time
import qshot
from qshot.qt import QtGui
from qshot.loggers import register_logger
import qshot.programs.dragon.cuts as cuts
if qshot.QGRID1:
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.delegates as qgrid_delegates
else:
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.delegates as qgrid_delegates

_LOGNAME = 'qshot.entities.user.page.user_columns'

class CutTextCell(qgrid_data.Cell):
	def setCellData(self):
		tm = time.time()
		super(CutTextCell, self).setCellData()

		tooltip = self._columnConfig.tooltip
		colname = self._columnConfig.code
		if colname in self._rowSourceData['calculations']:
			tooltip += '<br><b>%s</b>' % self._rowSourceData['calculations'][colname]
		self.tooltip = tooltip
		self._cellTime = time.time()-tm


class CutTextDelegate(qgrid_delegates.BaseDelegate):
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


class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, projectname=None, **swallow):
		self.__debug('')
		SM = projectname in ('hakkebakke','solan3')
		_columns_config = [
		    # code            name     datatype editable  visible  config
		    ('hack',          '.',        'str',   False,   False, {'width':15, 'private':True}),
			('shotname',      'Shot',     'str',   False,   True,  {'headerName': '\nShot'         }),
			('is_first',      '',         'bool',  False,   False, {'headerName': 'Is\nFirst'      }),
			('is_last',       '',         'bool',  False,   False, {'headerName': 'Is\nLast'      }),
			('seq_in',        '',         'int',   False,   True,  {'headerName': 'Seq\nIn'        }),
			('seq_out',       '',         'int',   False,   True,  {'headerName': 'Seq\nOut'       }),
			('take_in',       '',         'int',   False,   SM,    {'headerName': 'Take\nIn'       }),
			('pre_silence',   '',         'int',   False,   False, {'headerName': 'Pre\nSilence'   }),
			('head',          '',         'int',   False,   True,  {'headerName': '\nHead',        }),
			('seq_audio_in',  '',         'int',   False,   False, {'headerName': 'Seq audio\nIn'  }),
			('seq_audio_out', '',         'int',   False,   False, {'headerName': 'Seq audio\nOut' }),
			('shot_audio_in', '',         'int',   False,   False, {'headerName': 'Shot audio\nIn' }),
			('shot_audio_out','',         'int',   False,   False, {'headerName': 'Shot audio\nOut'}),
			('shot_in',       '',         'int',   False,   True,  {'headerName': 'Shot\nIn'       }),
			('shot_out',      '',         'int',   False,   True,  {'headerName': 'Shot\nOut'      }),
			('tail',          '',         'int',   False,   True,  {'headerName': '\nTail'         }),
			('post_silence',  '',         'int',   False,   False, {'headerName': 'Post\nSilence'  }),
			('take_out',      '',         'int',   False,   SM,    {'headerName': 'Take\nOut'      }),
			('length_shot',   '',         'int',   False,   True,  {'headerName': 'Length\nShot'   }),
			('length_take',   '',         'int',   False,   SM,    {'headerName': 'Length\nTake'   }),
			('length_audio',  '',         'int',   False,   True,  {'headerName': 'Length\nAudio'  }),
			('offset_sec_str','',         'int',   False,   True,  {'headerName': 'Offset\nSeconds'}),
			('shot_offset',   '',         'int',   False,   False, {'headerName': 'Offset'         }),
			('audio_shot_name', '',       'str',   False,   False, {'headerName': 'Audio\nName'    }),
			('audio_seq',     '',         'str',   False,   False, {'headerName': 'Sequence\nAudio'}),
			('audio_shot',    '',         'str',   False,   True,  {'headerName': 'Shot\nAudio'}),
			('calculations',  '',         'str',   False,   False, {'headerName': '\nCalculations'}),
		]


		columns_width = {'seq_audio_in': 39,
		                 'seq_audio_out': 40,
		                 'audio_shot_name': 464,
		                 'end': 31,
		                 'hack': 0,
		                 'head': 37,
		                 'length_audio': 46,
		                 'length_shot': 50,
		                 'length_take': 46,
		                 'offset': 42,
		                 'offset_sec_str': 54,
		                 'post_silence': 47,
		                 'pre_silence': 50,
		                 'seq_in': 33,
		                 'seq_out': 36,
		                 'shot_in': 33,
		                 'shot_out': 32,
		                 'shotname': 80,
		                 'start': 35,
		                 'tail': 28}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				if len(entry)==5:
					code, name, datatype, editable, config = entry
				else:
					code, name, datatype, editable, visible, config = entry
					config['hidden'] = not visible

				config = config or {}

				col = {
					'code':     code,
					'name':     code,
				    'cellDelegateClass': CutTextDelegate,
				    'cellClass': CutTextCell,
				    'tooltip': cuts.HELP.get(code,''),
				    #'toolTip': cuts.HELP.get('code',''),
					#'grouping': code not in  no_grouping,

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
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

##		self.columns = []
##		columnconfig = []
##		#steps = config_tasks.get_steps('Shot', projectname)
##		i = [i for i,x in enumerate(_columns_config) \
##			 if isinstance(x, (list, tuple)) and x[0]=='scene'][0]
##		for y, step in enumerate(steps):
##			task_column = TaskSummaryColumn('task:'+step,
##			                         step.capitalize(),
##			                         editable = False,
##			                         width = 66,
##			                         step = step,
##			                         hidden = step in ('block','layout'),
##			                         headerIcon = config_tasks.get_step_icon(step).getQPixmap())
##			_columns_config.insert(i+y, task_column)
##
####		for code, name, datatype, editable, config in _columns_config:
####				col = {
####					'code':     code,
####					'name':     code,
####					'nicename': name or ' '.join([x.capitalize() for x in name.split('_')]),
####				    'width':    _columnWidths.get(code, 50),
####					'datatype': datatype,
####					'editable': editable
####				}
####				if config:
####					col.update(config)
####				self.columns.append(qgrid_columns.Column(**col))
##
##		self.columns_by_name = dict([(c['name'], c) for c in self.columns])