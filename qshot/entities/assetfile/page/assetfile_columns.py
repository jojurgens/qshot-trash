import sys, time
_MAYA = False#'maya' in sys.executable

import qshot
import qshot.config_tasks as config_tasks
from qshot.qt.color import Color2
import qshot.lib.helpers as h
import qshot.ui.icons.qrc
import qshot.gui.columns.status as stepstatus_columns
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.data as qgrid_data
import qshot.entities.task.page.task_menu as task_menu
import qshot.entities.task.page.task_cell as task_cell
from qshot.gui.columns.status import StatusColumn

edit = True


class ColumnConfig(object):
	def __init__(self, projectname='', gridConfig=None,  **swallow):
		_audit_column = {'hidden': True,
		                 'textColor': Color2('grey'),
		                 'columnGroup': 'Auditing'}

		_audit_column_wordwrap = {'hidden': True, 'columnGroup': 'Auditing', 'wordwrap':True}

		_columns_config = [
			('hack',          '.',          'str',      False,  {'width':15, 'private':True}),
			('thumbnail',     '',           'thumbnail',False,  {}),
			('id',            '',           'id',       False,  {}),

		    ('code',          '',          'str',       True ,  {}),
		    ('summary',       '',          'str',       False,  {'html': True, 'dataSetter': dataSetter_summary}),
		    ('render',        '',          'str',       False,  {'html': True, 'dataSetter': dataSetter_render}),
		    ('comment',       '',          'str',       True ,  {'wordwrap': True, 'lineBreaks': True}),
		    ('name',          '',          'str',       True ,  {}),
		    ('type',          '',          'str',       True ,  {}),
		    stepstatus_columns.StepColumn(),
		    ('version',       '',          'str',       True ,  {'private':projectname!='knutsen'}),
		    LinkColumn('link'),
		    LinkColumn('asset'),
		    LinkColumn('sequence'),
		    LinkColumn('shot'),
		    LinkColumn('task'),
		    ('status',        '',          'str',       False,  {}),
		    ('status_changed','',          'datetime',  False,  {}),
		    ('format',        '',          'str',       True ,  {}),
		    ('file_modified', 'Modified',  'datetime',  False,  {}),
		    ('file_size_pretty', 'Size',   'str',       False,  {}),
		    ('created_at',  'Date Added',  'datetime',  False,  {}),
		    ('created_by_str', 'Added By', 'str',       False,  {}),
		    ('path_origin',    'Path',     'str',       False,  {'wordwrap': 1}),
		    ('path',           'Path Qshot Cache','str',False,  {'hidden': True, 'wordwrap': 1}),

			('projectname',    'Project',   'str',      False, _audit_column),
			('created_at',     '',          'date',     False, _audit_column),
			('created_by_id',  '',          'str',      False, _audit_column),
			('created_by_str', '',          'str',      False, _audit_column),
			('updated_at',     '',          'date',     False, _audit_column),
			('updated_by_id',  '',          'str',      False, _audit_column),
			('updated_by_str', '',          'str',      False, _audit_column),
			('project_id',     '',          'int',      False, _audit_column),
			('asset_id',       '',          'int',      False, _audit_column),
			('sequence_id',    '',          'int',      False, _audit_column),
			('shot_id',        '',          'int',      False, _audit_column),
			('take_id',        '',          'int',      False, _audit_column),
			('task_id',        '',          'int',      False, _audit_column),
			('file_created',   '',          'date',     False, _audit_column),
			('frame',          '',          'str',      False, _audit_column),
			('link_code',      '',          'str',      False, _audit_column),
			('link_type',      '',          'str',      False, _audit_column),
			('file_size',      '',          'str',      False, _audit_column),
			('show_in_project_gallery','',  'bool',     True , _audit_column),
		    ('_thumbnail',     'Thumbnail Text','str',  True , _audit_column_wordwrap),
		]
		_widths = {'code': 244,
		           'comment': 278,
		           'created_at': 111,
		           'created_by_str': 50,
		           'file_modified': 65,
		           'file_size_pretty': 84,
		           'format': 50,
		           'id': 30,
		           'name': 231,
		           'path': 0,
		           'path_origin': 10,
		           'render': 111,
		           'status': 50,
		           'summary': 237,
		           'thumbnail': 142,
		           'type': 73,
		           'version': 85}

		self.columns = []
		columnconfig = []
		visibleColumns = ['thumbnail','summary','link','path_origin']
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					'grouping': code not in ('hack','thumbnail','id','frame','_thumbnail','summary','render'),
				    'width':    _widths.get(code, 50),
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   code not in visibleColumns,
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

##				if code in columns_width:
##					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				self.columns.append(entry)
				if entry.code in _widths:
					entry.width = _widths[entry.code]
				entry.hidden not in visibleColumns

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

import qshot.entities.task.page.task_cell as task_cell
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.columns.entity_columns as entity_columns
import qshot.icons2 as qicons

class LinkColumn(StatusColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = {
			'cellDelegateClass': icon_columns.IconTextDelegate
		}
		super(LinkColumn, self).__init__(*args, **kwargs)
		self._pixmaps = {
		        'Asset': qicons.shotgun.Asset.QPixmap,
		        'Shot': qicons.shotgun.Shot.QPixmap,
		        'Sequence': qicons.qshot.Sequence.QPixmap
		    }

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		value = rowDataX[self.code]
		if not value:
			return qgrid_columns.EMPTY_CELL

		icon = None
		if value[qshot.C.HASH_TYPE]=='Task':
			#return super(LinkColumn, self).dataSetter(itemX, rowObjectX, colConfigX, rowDataX)
			status = [x for x in self.entries() if x.code==value['status']]
			if status:
				icon = status[0].icon.getQPixmap() if status[0].icon else None
		else:
			icon = self._pixmaps.get(value['entity_type'])

		result = {
			'value': value,
			'display': value['code'],
			'pixmap': icon,
			'sort': '{entity_type}/{code}'.format(**value),
			'hello': '303jedk'
		}
		if value['entity_type']=='Asset' and 'asset_type' in value:
			result['display'] += ' (%s)' % value['asset_type']
		return result

def dataSetter_summary(item, rowObject, colConfig, rowData):
	data = dict((k, rowData[k]) for k in ('file_modified', 'path_origin', 'path', 'status', 'name',
	                                      'version', 'step', 'type', 'code', 'created_by_str'))
	data.update({'date':'?', 'ext': ' ?', 'age': '?'})

	if data['file_modified']:
		data['date'] = str(data['file_modified']).split(' ')[0]
	data['age'] = h.time_ago(data['file_modified'])
	if data['path_origin']:
		data['ext']  = data['path_origin'].split('.')[-1]
	elif data['path']:
		data['ext']  = data['path'].split('.')[-1]

	data['f'] = '<b><font color=#999999>'
	data['ff'] = '<font></b>'
	text = ' '
	if data['status']:
		text = ' <img src=":/status/{status}"> '.format(**data)
	text += '<b><font color="lightBlue">%s<font></b><br>' % data['name']
	if data['version']:
		text += '{f}Version:{ff} {version}<br>'.format(**data)
	if data['step']:
		data['Step'] = data['step'].capitalize()
	if data['step'] and data['type']:
		if  data['type'].lower()==data['step'].lower():
			text += '{f}Step/Type:{ff} <img src=":/step/{step}">{Step}<br>'.format(**data)
		else:
			text += ('{f}Step:{ff} <img src=":/step/{step}"> {Step} '
			         '{f}Type:{ff} {type}<br>').format(**data)
	elif data['step']:
		text += '{f}Step:{ff} <img src=":/step/{step}"> {Step} <br>'.format(**data)
	elif data['type']:
		text += '{f}Type:{ff} {type}<br>'.format(**data)

	text += ('{f}Date:{ff} {date} ({age})<br>'
	         '{f}Added By:{ff} {created_by_str}<br>').format(**data)

	return {'value':   data,
	        'display': text,
	        'sort':    '{type}{name}'.format(**data)}
	return text

def dataSetter_render(item, rowObject, colConfig, rowData):
	assert isinstance(rowData, dict)
	data = rowData.copy()
	#def tr(k, v):
	#	return '<tr><td><b>%s:</b></td><td>%s</td></tr>' % (k, v)
	if not rowData['data']:
		return qgrid_columns.EMPTY_CELL

	data = rowData['data'].copy()

	data['f'] = '<b><font color=grey>'
	data['ff'] = '<font></b>'

	#data['time'] = h.time_pretty(data['duration']['total'],shortnames=True, s=False)
	data['time2'] = data['duration']['total']
	data['highest'] =  data['memory']['highest']
	if data['highest']:
		data['highest'] = '%s mb' % data['highest']
	else:
		data['highest'] = ''
	data['sampling'] =  data['package']['arnold_flags'].get('antialias','')

	text = ('{f}Time:{ff} {time2}<br>'
	        '{f}Memory:{ff} {highest}<br>'
	        '{f}Sampling:{ff} {sampling}<br>'
	        '{f}Qube id: {ff}{id}').format(**data)

	return {'value':   text,
	        'display': text,
	        'sort':    data['time2']}