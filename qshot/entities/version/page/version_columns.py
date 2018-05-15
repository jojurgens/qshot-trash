import time
import qshot
import qshot.gui.columns.status
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.gui.columns.icon_columns as icon_columns
from qshot.entities.version.page.version_cell import VersionErrorsColumn, EntityCell, VersionMasterDelegate
import qshot.entities.version.page.version_cell as version_cell
import qshot.gui.columns.editorial_columns as editorial_columns
import qshot.qgrid2.delegates as qgrid_delegates
from qshot.qt.color import Color2
import qshot.configg.layers as cnf_layers
import qshot.gui.tagEditor2 as tagEditor
import qshot.gui.columns.editorial_columns as editorial_columns
from qshot import Path

import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.delegates as qgrid_delegates

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
DEV = qshot.USERNAME == 'jo'
LAYERS_CACHE = {}

def get_layers(parent, option, index):
	project = index.internalPointer().itemRowSourceData['project']
	return cnf_layers.get_layer_names(project['path_root'],
	                                  project['technique'])


class ColumnConfig(qgrid_columns.ColumnConfig):#import qshot.qgrid_entities.grid_delegate as delegate
	__debug = qshot.loggers.register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.__debug('')

		_columns_config = [
		    # code            name     type         edit    config
		    ('thumbnail',       '',    'filmstrip', False,  {'width':20}),
		    ('id',              '',    'id',        False,  {'hidden': True, 'textColor': Color2('grey'), 'columnGroup':'Auditing'}),
		    ('shot_id',         '',    'id',        True,   {'hidden': True, 'textColor': Color2('grey'), 'columnGroup':'Auditing'}),
		    ('sequence_id',     '',    'id',        True,   {'hidden': True, 'textColor': Color2('grey'), 'columnGroup':'Auditing'}),
		    ('project_id',      '',    'id',        True,   {'hidden': True, 'textColor': Color2('grey'), 'columnGroup':'Auditing'}),
		    ('current',         '',    'bool',      False,  {'hidden': True, 'private': not DEV, 'columnGroup':'Private'}),
		    ('_thumbnail',      '',    'str',       False,  {'hidden': True, 'private': not DEV, 'columnGroup':'Private'}),
		    ('age_difference',  '',    'int',       False,  {'hidden': True, 'private': not DEV, 'columnGroup':'Private'}),
		    ('_id_passes',      '',    'str',       False,  {'hidden': True, 'private': not DEV, 'columnGroup':'Private'}),
		    ('days',            '',    'int',       False,  {'hidden': True, 'private': not DEV, 'columnGroup':'Private'}),

		    ('master',          '',    'bool',      True,   { 'cellDelegateClass':  VersionMasterDelegate,
		                                                      'width': 22,
		                                                      'offsetLeft': 2,
		                                                               'offsetTop': 5}),

		    qshot.gui.columns.status.StatusColumn(gridConfig=gridConfig,
												  cellProgressBar=False),

		    ('seqname',         'Sequence',            'str',    True,     {'hidden': True,'wordwrap': True}),
		    ('shotname',        'Shot',             'str',    False,    {'hidden': True, 'wordwrap': True, 'cellClass':EntityCell}),

		    ('step',            '',                'str',    True,     {'hidden': True, 'wordwrap': True}),
		    ('layer',           'Layer',      'str',  True, {
		        'cellDelegateClass': qgrid_delegates.ComboDelegate,
		        'validateColumn': layerValidator,
		        'cellDelegateArgs': {
		            'listGetter': get_layers,
		            'allow_custom': False,
		            'whatsThisThing': 'Asset Type',
		            #'after_delegate_setvalue': invalidate_layer_cache,
		            'listWidth': 80
		        }
		    }),

		    ('name',           'Name',            'str',    True,     {'hidden': True,'wordwrap': True}),
		    ('code',           'Code',            'str',    True,     {'html': True, 'dataSetter': dataSetter_code}),
		    ('comment',        '',                'str',    True,     {'wordwrap': True,
					                                                   'hidden': False,
					                                                   'lineBreaks': True}),
		    version_cell.VersionErrorsColumn('errors', 'Errors', columnGroup='Files'),

		    ('_html_summary_dates', 'Dates',      'str',    False,    {'html': True}),
		    ('_html_summary_frames','Frames',     'str',    False,    {'html': True}),

		    ('source_in',       '',              'int',     True,    {'cellClass': qgrid_entities.IntCell, 'columnGroup': 'Editorial'}),
		    ('source_out',      '',              'int',     True,    {'cellClass': qgrid_entities.IntCell, 'columnGroup': 'Editorial'}),
		    editorial_columns.TimeCodeColumn('source_in_tc',  editable=False, hidden=True, columnGroup = 'Editorial'),
		    editorial_columns.TimeCodeColumn('source_out_tc', editable=False, hidden=True, columnGroup = 'Editorial'),


		    ('length',          '',                'int',    False,    {'hidden': True,
		                                                               'cellClass': qgrid_entities.IntCell,
		                                                               'columnGroup': 'Editorial'}),
		    ('rotate',          '',                'int',    True,     {'hidden': True}),

		    ('oldest',         'Oldest frame',     'datetime', DEV, {'hidden': False, 'columnGroup': 'Files'}),
		    ('newest',         'Newest frame',     'datetime', DEV, {'hidden': False, 'columnGroup': 'Files'}),

		    ('size',           'Size',            'int',    False,    {'hidden': True,
		                                                               'dataSetter': version_cell._versionSizeSetter,
		                                                               'columnGroup': 'Files'}),
		    ('_render_passes', 'Render Passes',   'str',    False,    {'hidden': True, 'columnGroup': 'Files'}),
		    ('_filetypes',     'File Types',      'str',    False,    {'hidden': True, 'columnGroup': 'Files'}),
		    ('missing_frameranges', 'Missing',  'str',      DEV,    {'hidden': True, 'private': not DEV, 'columnGroup': 'Files'}),
		    #('equal_length',  'Equal Length',    'str',    False,    {'hidden': True}),
		    #('overshoot',     'Overshoot',       'str',    False,    {'hidden': True}),
		    ('audio_offset',   '',                'int',    True,     {'wordwrap': True, 'hidden': True}),
		    ('audio',          '',                'str',    True,     {'wordwrap': True, 'hidden': True}),
		    tagEditor.TagColumn(),
		    ('path_root',      '',                'str',    True,     {'wordwrap': False, 'hidden': True,  'columnGroup': 'Paths', 'showCellTooltip': True}),
		    ('path_base',      '',                'str',    True,     {'wordwrap': True,  'hidden': False, 'columnGroup': 'Paths', 'showCellTooltip': True}),
		    #('path_fullres',   '',                'str',    True,     {'wordwrap': True,  'hidden': False, 'columnGroup': 'Paths', 'showCellTooltip': True}),
		    #('path_proxy',     '',                'str',    True,     {'wordwrap': True,  'hidden': False, 'columnGroup': 'Paths', 'showCellTooltip': True}),
		    #('path_2',         '',                'str',    True,     {'wordwrap': True,  'hidden': False, 'columnGroup': 'Paths', 'showCellTooltip': True,
		    #                                                           'cellDelegateClass': PathTestDelegate}),
		    ('movie_path',     '',                'str',    True,     {'wordwrap': True,  'hidden': False, 'columnGroup': 'Paths', 'showCellTooltip': True}),
		]

		columns_width = {'_html_summary_dates': 108,
		                 '_html_summary_frames': 115,
		                 '_render_passes': 75,
		                 'audio': 143,
		                 'audio_offset': 43,
		                 'code': 228,
		                 'comment': 75,
		                 'days': 45,
		                 'errors': 134,
		                 'hack': 0,
		                 'id': 30,
		                 'layer': 70,
		                 'length': 45,
		                 'master': 27,
		                 'missing_frameranges': 153,
		                 'name': 53,
		                 'newest': 113,
		                 'oldest': 113,
		                 'path_base': 279,
		                 'path_root': 67,
		                 'shotname': 87,
		                 'size': 70,
		                 'source_in': 50,
		                 'source_out': 50,
		                 'source_in_tc': 65,
		                 'source_out_tc': 65,
		                 'status': 43,
		                 'step': 43,
		                 #'updated_at': 70,
		                 'thumbnail': 70}

		no_grouping = ['_html_summary_dates','_html_summary_frames','missing_frameranges']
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
				    'width':    columns_width.get(code, 50),
				    'hidden':   config.get('hidden', False),
				    #'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				self.columns.append(col)
			else:
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				self.columns.append(entry)
				entry.width = columns_width.get(entry.code, 0)

		self._add_auditing_columns(None, {}, {})
		self.columns_by_name = dict([(c['code'], c) for c in self.columns])
		self.set_colors()

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

	def set_colors(self):
		import qshot._compat.qgrid_compat as compat
		compat.setColumnColors(self)

# this belongs somewhere else in 3.0:
import qshot.lib.helpers as h
import qshot.ui.icons.qrc
def SummaryCell_setDATA(self):
	#def tr(k, v):
	#	return '<tr><td><b>%s:</b></td><td>%s</td></tr>' % (k, v)
	data = self._rowSourceData.copy()
	data.update({'date':'?', 'ext': '?', 'age': '?'})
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
	self.value = data['code']
	self.value_display = text
	self.value_sort = '{type}{name}'.format(**data)
	return text


# slate: A056 take: C016 date: 160331 R10R
# A056C016_160331_R10R
def TAKE_CODE_setDATA(self):
	key = self._columnConfig.code
	code = self._rowSourceData[key]
	tokens = code.split('_')
	if self._rowSourceData['projectname'] == 'knerten4':
		if ' - ' in code and self._rowSourceData['status'] in('ip','rej'):
			seq, code = code.split(' - ')
			text = ('<font color=grey>seq {seq} - <font color=lightblue>{slate}</font>'
				    '<font color=#3c6> {take}</font> '
				    '<font color=#cf6>{date}</font> {whatev}').format(seq=seq,
			                                                          slate=code[:4],
			                                                          take=code[4:8],
			                                                          date=code[9:15],
			                                                          whatev=code[16:])
		else:
			text = ('<font color=grey><font color=lightblue>{slate}</font>'
				    '<font color=#3c6> {take}</font> '
				    '<font color=#cf6>{date}</font> {whatev}').format(slate=code[:4],
				                                                     take=code[4:8],
				                                                     date=code[9:15],
				                                                     whatev=code[16:])
	elif len(tokens)==4:
		seq, shot, layer, take = tokens
		text = ('<font color=grey><font color=lightblue>{seq}_<b>{shot}</b></font>_'
			    '<font color=#3c6>{layer}</font>_'
			    '<font color=#cf6>{take}</font>').format(**locals())
	##         '<font color=#e589ea>{exposure}</font>').format(**locals())
	else:
		try:
			if tokens[0][0]+tokens[0][4] + tokens[1][0]+tokens[1][4]==u'q.s.':
				text = ('<font color=lightblue>{0}_<b>{1}</b></font><font color=#cf6>_{2}</font>'
				        .format(tokens[0], tokens[1], '_'.join(tokens[2:])))
			else:
				text = code
		except:
			text = code

	self.value_display = text
	self.value_sort = code
	return text


def dataSetter_code(item, rowObject, colConfig, rowData):
	import qshot.entities.version.page.version_columns as col
	reload(col)
	return col.dingdangdong(item, rowObject, colConfig, rowData)

def layerValidator(widget, rowData, value):
	valid, message = cnf_layers.validate_layer_name(
                                    rowData['project'], value)
	if not valid:
		question = (message+'\n\nDo you want to ignore all the rules and just'
		            ' rename the bloody layer?')

		qmsg = QtGui.QMessageBox
		reply = qmsg.question(widget, 'Edit name', question,
		                      qmsg.Ok | qmsg.Cancel, qmsg.Ok)
		if reply==qmsg.Cancel:
			return False, None, ''
	return True, value, ''

def dingdangdong(item, rowObject, colConfig, rowData):
	data = rowData
	result = {'value': data['code'],
	          'sort': data['code']}
	value = data['code']


	# 2.37 CutPage
	##if rowData['entity_type'] == 'Cut':
	##	if 'Black Video' in data['code']:
	##		result['display'] = '<font color=orange>Black Video</font>'
	##		return result
	##	shotname = data['shotname']
	##	version  = data['version']
	##else:
	#shotname = data['shot']['code']
	# temp hack while we're lazy loading shots
	layer = data['layer']
	step  = data['step']

	if 'shot' not in data:
		shotname = data['code'].split('_'+step)[0]
	else:
		shotname = data['shot']['code']


	text = value
	#text = '<FONTCOLOR=grey>'+self.value+'</font>'

	# --------------------------------------------------------------------------
	# highlight shotname
	if (shotname not in text
	    and len(text)>12 and (text[0],text[4],text[6:8],text[11]) == ('q', '.', '_s', '.')):
		shotname = text[:13]# @SHOTNAME_FAIL

	if text == shotname:
		result['display'] = '<font color=lightblue>%s</font>' % text
		return result

	elif shotname and shotname in text:
		splat = text.split(shotname)
		if len(splat) != 2:
			result['display'] = text
			return result

		x, text = text.split(shotname)
		#text =
		#text = text.replace(shotname, '<FONTCOLOR=[LITEBLUE]>%s</font>'%shotname)
		if 's00' in shotname:
			shotname = ('<FONTCOLOR=[LITEBLUE]>%s<b>%s</b>'
			            '<FONTCOLOR=[LITEBLUE]>%s</font>') % (shotname[:10], shotname[10:12], shotname[12:])
		elif 's0' in shotname:
			shotname = ('<FONTCOLOR=[LITEBLUE]>%s<b>%s</b>'
			            '<FONTCOLOR=[LITEBLUE]>%s</font>') % (shotname[:9], shotname[9:12], shotname[12:])
		else:
			shotname = ('<FONTCOLOR=[LITEBLUE]>%s<b>%s</b>'
			            '<FONTCOLOR=[LITEBLUE]>%s</font>') % (shotname[:8], shotname[8:12], shotname[12:])
		text = shotname + text

	# --------------------------------------------------------------------------
	# highlight step
	animatic = False
	for x in ('animatic1','animatic2','animatic35','animatic3',
	          'animatic4','animatic5','animatic5'):
		if x in text:
			animatic = True
			text.replace(x, '<FONTCOLOR=#3c6>%s</font>' % x)

	if not animatic:
		if step and step in text:
			text = text.replace(step, '<FONTCOLOR=#3c6>%s</font>'%step)
		else:
			for k in ('animatic','layout','block','anim','light','vfx','render','comp'):
				text = text.replace(k, '<FONTCOLOR=#3c6>%s</font>'%k)
		for k in ('test','Test','TEST'):
			text = text.replace(k, '<FONTCOLOR=red>%s</font>'%k)
	# --------------------------------------------------------------------------

	##if rowData['entity_type'] == 'Cut'
	##	text = text.replace('.mov', '<FONTCOLOR=grey>.mov</font>')

	for spelling in ('volumetrics','volumetric','VolumeLight','volumeLight','Volume','volumes','Vol',):
		if spelling in text:
			text = text.replace(spelling, '<FONTCOLOR=#fc6>%s</font>'%spelling)
			break
	if layer and '_'+layer in text:
		text = text.replace('_'+layer, '_<FONTCOLOR=#fc6>%s</font>'%layer)
	elif layer:
		for prefix in ('custom_','fix_','fx_'):
			layershort = layer.replace(prefix,'')
			if layershort in text:
				text = text.replace(layershort, '<FONTCOLOR=#fc6>%s</font>'%layershort)

	##if rowData['entity_type'] == 'Cut' and version and version in text:
	##	text = text.replace(version, '<FONTCOLOR=#cf6>%s</font>'%version)
	# Add version to code, not to grouping value
	result['group'] = text
	if text[-5:-2] == '-v0':
		result['group'] = text[:-5]
		text = text[:-5] + '-<FONTCOLOR=#cf6>' + text[-4:] + '</font>'
	elif text[-5:-2] == '_v0':
		result['group'] = text[:-5]
		text = text[:-5] + '_<FONTCOLOR=#cf6>' + text[-4:] + '</font>'
	elif '-v0' in text:
		splat = text.split('-v0')
		if len(splat)==2:
			splot = splat[1].split('_')
			if len(splot)==2:
				result['group'] = splat[0]
				text = '%s_<FONTCOLOR=#cf6>v0%s</font>_%s' % (splat[0], splot[0],splot[1])
##			else:
##				splot = splat[1].split('-')
##				if len(splot)==2:
##					text = '%s_<FONTCOLOR=#cf6>v0%s</font>-%s' % (splat[0], splot[0],splot[1])


	if '_main-' in text and layer!='main':
		text = text.replace('_main-', '_<FONTCOLOR=#B6B6B4>main</font>-') # gray cloud
		result['group'] = result['group'].replace('_main-', '_<FONTCOLOR=#B6B6B4>main</font>-')
	elif '_main_' in text and layer!='main':
		result['group'] = result['group'].replace('_main_', '_<FONTCOLOR=#B6B6B4>main</font>_')
		text = text.replace('_main_', '_<FONTCOLOR=#B6B6B4>main</font>_')

	result['group'] = result['group'].replace('FONTCOLOR', 'font color')\
	                                 .replace('[LITEBLUE]', 'lightblue')

	text = text.replace('FONTCOLOR', 'font color')\
	           .replace('[LITEBLUE]', 'lightblue')

	result['display'] = text
	return result


from qshot.qt import QtGui
class PathTestDelegate(qgrid_delegates.BaseDelegate):

	def getColors(self, painter, option, index, cell=None, alternatingRowColors=-1, hover=-1):
		fontColor, backgroundColor = super(PathTestDelegate, self)\
		    .getColors(painter, option, index, cell, alternatingRowColors, hover)
		rowdata = cell._rowSourceData
		if rowdata['path_2'] != rowdata['path_proxy']:
			if rowdata['path_2'] != rowdata['path_fullres']:
				fontColor = QtGui.QColor('orange')
			else:
				fontColor = QtGui.QColor('yellow')
		else:
			fontColor = QtGui.QColor('grey')
		return fontColor, backgroundColor
