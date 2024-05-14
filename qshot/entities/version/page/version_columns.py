import qshot
from qshot import qgrid
import qshot.gui.columns.status
from qshot.entities.version.page.version_cell import (EntityCell,
                                                      VersionMasterDelegate)
##import qshot.entities.version.page.version_cell as version_cell
import qshot.entities.version.page.version_metadata as vcell
##import _extract_metadata, dataSetter_playblast, dataSetter_date, dataSetter_versionMetaData

import qshot.gui.columns.editorial_columns as editorial_columns
from qshot.qt.color import Color2
import qshot.qt.style as qtstyle
import qshot.config.layers as cnf_layers
import qshot.gui.widgets.tagEditor as tagEditor


from qshot import loggers
DEV = qshot.DEBUGMODE
LAYERS_CACHE = {}

_EDIT = qshot.USERNAME.lower() in ('arnfinn.moseng','jo.jurgens') # dbconfig


def get_layers(parent, option, index):
	project = index.internalPointer().itemRowSourceData['project']
	return cnf_layers.get_layer_names(project['path_root'],
	                                  project['technique'])


class ColumnConfig(qgrid.columns.ColumnConfig):
	_log = loggers.getLogger(__name__ + '.ColumnConfig')
	_insertCustomColumnsAfter = 'tagstr'

	def _stupidMovColumn(self, datatype='str', **kwargs):
		if datatype=='datetime':
			kwargs.setdefault('dataSetter', vcell.dataSetter_date)
		elif datatype=='str':
			kwargs.setdefault('wordwrap', True)
		kwargs.setdefault('hidden', True)
		kwargs.setdefault('columnGroup', 'Mov')
		kwargs['private'] = True
		return kwargs

	def __init__(self, project, gridConfig):
		self._log.debug('')
		_audit_column = {
			'hidden': True,
			'textColor': Color2('grey'),
			'columnGroup': 'Auditing'
		}
		_editorialColumn = {
			'columnGroup': 'Editorial',
			'colorRefactor2023': True,
			'backgroundColor': qtstyle.colors.editSummary.gridBackground
		}

		_columns_config = [
		    # code              name      type       edit    config
		    ('thumbnail',       '',       'filmstrip', False,  {'width':20}),
		    ('id',              '',       'id',        False,  {'hidden': True, 'textColor': Color2('grey')}),

		    ('shot_id',         '',       'id',         True,  _audit_column),
		    ('sequence_id',     '',       'id',         True,  _audit_column),
		    ('project_id',      '',       'id',         _EDIT,  _audit_column),
			('projectname',    'Project', 'str',        _EDIT,  ({'alwaysVisible': True}
																 if project['code']=='all_versions'
																 else _audit_column)),
		    ##('current',         '',    'bool',      False,  {'hidden': True, 'private': not DEV, 'columnGroup':'Private'}),
		    ##('days',            '',    'int',       False,  {'hidden': True, 'private': not DEV, 'columnGroup':'Private'}),
            ##
		    ('master',          '',    'bool',      True,   {'cellDelegateClass':  VersionMasterDelegate,
		                                                     'width': 22,
		                                                     'offsetLeft': 2,
		                                                     'offsetTop': 5}),

		    qshot.gui.columns.status.StatusColumn(gridConfig=gridConfig,
												  cellProgressBar=False),

		    ('seqname',         'Sequence',         'str',    True,     {'hidden': True,'wordwrap': True}),
		    ('shotname',        'Shot',             'str',    False,    {'hidden': True, 'wordwrap': True, 'cellClass':EntityCell}),
		    ('step',            '',                 'str',    True,     {'hidden': True, 'wordwrap': True}),
		    ('layer',           'Layer',            'str',  True, {
		        'cellDelegateClass': qgrid.delegates.ComboDelegate,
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
		    tagEditor.TagColumn1(),
		    ('comment',        '',                'str',    True,     {'wordwrap': True,
					                                                   'hidden': True,
					                                                   'lineBreaks': True}),
		    ##vcell.VersionErrorsColumn('errors', 'Errors', columnGroup='Files', hidden=True),

		    ('_html_summary_dates', 'Dates',      'str',    False,    {'html': True}),
		    ('_html_summary_frames','Frames',     'str',    False,    {'html': True}),

		    ('source_in',       '',              'int',     True,     _editorialColumn),
		    ('source_out',      '',              'int',     True,     _editorialColumn),
		    editorial_columns.TimeCodeColumn('source_in_tc',  editable=False, **_editorialColumn),
		    editorial_columns.TimeCodeColumn('source_out_tc', editable=False, **_editorialColumn),
		    ('head',            '',             'int',      True,     _editorialColumn),
		    ('tail',            '',             'int',      True,     _editorialColumn),

		    ('length',          '',             'int',      False,    {'hidden': True,
																	   'columnGroup': 'Editorial',
																	   'colorRefactor2023': True,
																	   'backgroundColor': qtstyle.colors.editSummary.gridBackground}),
		    ('rotate',          '',             'int',      True,     {'hidden': True}),

			('_metadata',      'MetaData',      'str',      _EDIT,    {'hidden': True,
																	   'html': True,
																	   'dataSetter': vcell.dataSetter_versionMetaData,
																	   'textColor': Color2('lightgrey')}),

		    ('oldest',         'Oldest frame',  'datetime', DEV,      {'hidden': False, 'columnGroup': 'Files'}),
		    ('newest',         'Newest frame',  'datetime', DEV,      {'hidden': False, 'columnGroup': 'Files'}),

		    ('size',           'Size',          'int',      False,    {'hidden': True,
																	   'dataSetter': vcell.dataSetter_versionSize,
																	   'columnGroup': 'Files'}),
		    ('_render_passes', 'Render Passes', 'str',      False,    {'hidden': True, 'columnGroup': 'Files'}),
		    ('_filetypes',     'File Types',    'str',      False,    {'hidden': True, 'columnGroup': 'Files'}),
		    ('width',          '',              'int',      False,    {'hidden': True, 'columnGroup': 'Files'}),
		    ('height',         '',              'int',      False,    {'hidden': True, 'columnGroup': 'Files'}),
		    ('deep',           '',              'bool',     False,    {'hidden': True, 'columnGroup': 'Files'}),

		    ('missing_frameranges', 'Missing',  'str',      DEV,      {'hidden': True, 'private': not DEV, 'columnGroup': 'Files'}),
		    ('path_root',      '',              'str',      True,     {'wordwrap': False, 'hidden': True,  'columnGroup': 'Files', 'showCellTooltip': True}),
		    ('path_base',      'Path',          'str',      True,     {'wordwrap': True,  'hidden': False, 'columnGroup': 'Files', 'showCellTooltip': True}),
		    ('path_movie',     'Movie',         'str',      True,     self._stupidMovColumn(showCellToolTip=True)),

		    ('movie_date',      '',             'datetime', True,     self._stupidMovColumn('datetime')),
		    ('date_proxy',      '',             'datetime', True,     self._stupidMovColumn('datetime')),
		    ('date_dnxhd',      '',             'datetime', True,     self._stupidMovColumn('datetime')),
		    ('date_h264',       '',             'datetime', True,     self._stupidMovColumn('datetime')),
		    ('has_dnxhd',       '',             'bool',     True,     self._stupidMovColumn('bool')),
		    ('has_h264',        '',             'bool',     True,     self._stupidMovColumn('bool')),

		    #('movie_outdated',  '',               'datetime',True,    {'wordwrap': True,  'hidden': False, 'columnGroup': 'Files', 'showCellTooltip': True}),
		    ('has_movie',       'Has Movie (old)','bool',    False,   self._stupidMovColumn('bool')),


		    ('has_proxy',       'Has Jpg/Png',    'bool',    False,    self._stupidMovColumn('bool')),
		    ('has_fullres',     'Has Exr',        'bool',    False,    self._stupidMovColumn('bool')),
		    ('audio_offset',   '',                'int',    True,     {'hidden': True, 'columnGroup': 'Editorial'}),
		    ('audio',          '',                'str',    True,     {'wordwrap': True, 'hidden': True, 'columnGroup': 'Editorial'}),
		   #('path_resolved',  '',                'str',    False,     {'wordwrap': True, 'private': not qshot.DEV,
		   #                                                            'dataSetter': dataSetter_pathResolved,
		   #                                                            'columnGroup': 'Paths', 'showCellTooltip': True}),
		   #('path_fullres',   '',                'str',    True,     {'wordwrap': True, 'private': not qshot.DEV,'columnGroup': 'Paths', 'showTooltip': True}),
		   #('path_proxy',     '',                'str',    True,     {'wordwrap': True, 'private': not qshot.DEV,'columnGroup': 'Paths', 'showTooltip': True}),
		   #('movie_path',     '',                'str',    True,     {'wordwrap': True,  'hidden': False, 'columnGroup': 'Paths', 'showCellTooltip': True}),

			('blast.machine'     , 'Plb machine'     , 'str',       False, {'columnGroup': 'Playblast'}),
			('blast.started'     , 'Plb started'     , 'str',       False, {'columnGroup': 'Playblast'}),
			('blast.time'        , 'Plb time'        , 'datetime',  False, {'columnGroup': 'Playblast'}),
			('blast.codec'       , 'Plb codec'       , 'str',       False, {'columnGroup': 'Playblast'}),
			('blast.username'    , 'Plb username'    , 'str',       False, {'columnGroup': 'Playblast'}),
			('camera.filmFit'    , 'Plb filmFit'     , 'int',       False, {'columnGroup': 'Playblast'}),
			('camera.focalLength', 'Plb focalLength' , 'int',       False, {'columnGroup': 'Playblast'}),
			('camera.overscan'   , 'Plb overscan'    , 'float',     False, {'columnGroup': 'Playblast'}),
			('camera.aspectRatio', 'Plb aspectRatio' , 'float',     False, {'columnGroup': 'Playblast'}),
			('dimensions'        , 'Plb w/h'         , 'str',       False, {'columnGroup': 'Playblast'}),
			('maya_version'      , 'Plb mayaVersion' , 'float',     False, {'columnGroup': 'Playblast'}),
			('maya_scene'        , 'Plb mayaScene'   , 'str',       False, {'columnGroup': 'Playblast'}),
			('version_number'    , ''                , 'int',       True,  {'hidden': True}),
			('blast_version'     , ''                , 'int',       True,  {'hidden': True, 'columnGroup': 'Auditing'}),
		]
		for col in _columns_config:
			if isinstance(col, tuple) and col[-1].get('columnGroup')=='Playblast':
				col[-1].update({
					'hidden': True,
					'dataSetter': vcell.dataSetter_playblast,
					'backgroundColor': Color2((49, 55, 58))})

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
		                 'thumbnail': 70,

		                 'blast.codec': 50,
		                 'blast.machine': 86,
		                 'blast.started': 116,
		                 'blast.time': 48,
		                 'blast.username': 57,
		                 'camera.aspectRatio': 50,
		                 'camera.filmFit': 64,
		                 'camera.focalLength': 50,
		                 'camera.overscan': 56,
		                 'dimensions': 61,
		                 'maya_scene': 584,
		                 'maya_version': 58

						 }

		no_grouping = ['_html_summary_dates','_html_summary_frames','missing_frameranges']
		self.columns = []

		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				if config.get('private') and not qgrid.columns._SHOW_PRIVATE_COLUMNS:
					continue

				col = {
				    'code':     code,
				    'name':     code,
				    'grouping': code not in  no_grouping,
				    'nicename': name or self.get_nicename('', code),
				    'datatype': datatype,
				    'editable': editable,
				    'width':    columns_width.get(code, 50),
				    'hidden':   config.get('hidden', False),
				}
				if config:
					col.update(config)

				self.columns.append(col)
			else:
				if not isinstance(entry, qgrid.columns.Column):
					raise TypeError(str(entry))
				self.columns.append(entry)
				entry.width = columns_width.get(entry.code, 0)

		self._add_auditing_columns(None, {}, {})
		self.columns_by_name = dict([(c['code'], c) for c in self.columns])
		self.setColumnColors()

	def setColumnColors(self):
		##import qshot.entities.shot.page.shot_columns as shot_columns
		##shot_columns.setColumnColors(self)
		# same as shot_columns function, but got a strange circular import problem here
		named = self.columns_by_name

		for cn in ('edit_in edit_out edit_in_tc edit_out_tc'
	               ' edit_in edit_out edit_in_tc edit_out_tc').split(' '):
			if cn in named:
				named[cn]['textColor'] = Color2('lightBlue')

		for cn in ('cut_in cut_out source_in source_out'
	               ' cut_in_tc cut_out_tc source_in_tc source_out_tc').split(' '):
			if cn in named:
				named[cn]['textColor'] = Color2('#99ff99')

		for cn in ('cut_duration seconds length_xsheet length_real').split(' '):
			if cn in named:
				named[cn]['textColor'] = Color2('orange')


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

def dataSetter_code(item, rowObject, colConfig, rowData):
	#if rowData['']
	if (rowData['project']['path_template'] or 0) < 2023:
		return dataSetter_code_legacy(item, rowObject, colConfig, rowData)

	data = rowData
	result = {'value': data['code'], 'sort': data['code']}
	value = data['code']
	if 'animatic' in data['code']:
		shotname, step, version = data['code'].split('-')
		layer = ''
	else:
		try:
			shotname, step, layer, version = data['code'].split('-')
		except:
			try:
				shotname, step, layer = data['code'].split('-')
				version = 'foo'
			except:
				result['display'] = '<font color=lightblue>%s</font>' % data['code']
				return result

	# highlight shot number -only the none-padding part
	if 's00' in shotname:
		a, b, c = shotname[:10], shotname[10:12], shotname[12:]
	elif 's0' in shotname:
		a, b, c = shotname[:9], shotname[9:12], shotname[12:]
	else:
		a, b, c = shotname[:8], shotname[8:12], shotname[12:]

	shotname_formatted = (
		'<font color=lightblue>{a}<b>{b}</b>'
		'<font color=lightblue>{c}</font>'
		).format(**locals())

	if 'animatic' in data['code']:
		result['display'] =  (
			'{shotname_formatted}'
			'-<font color=lightgreen>{step}</font>'
			'-<font color=#cf6>{version}</font>'
			.format(**locals())
		)
	else:
		if step and layer:
			result['display'] =  (
				'{shotname_formatted}'
				'-<font color=lightgreen>{step}</font>'
				'-<font color=#fc6>{layer}</font>'
				'-<font color=#cf6>{version}</font>'
				.format(**locals())
			)
		else:
			result['display'] = shotname_formatted
	return result


def dataSetter_code_legacy(item, rowObject, colConfig, rowData):
	data = rowData
	result = {'value': data['code'],
	          'sort': data['code']}
	value = data['code']

	# temp hack while we're lazy loading shots
	layer = data['layer']
	step  = data['step']

	if 'shot' not in data:
		shotname = data['code'].split('_'+step)[0]
	else:
		shotname = data['shot']['code']

	text = value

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
	          'animatic4','animatic5','animatic5',
			  'animatic01','animatic02','animatic03', 'animatic05'):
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

	# Add version to code, not to grouping value
	# NO, bad idea! This makes it impossible to find versions with duplicate code
	# Should proibably use Version.name for this or somnething?
	result['group'] = text
	"""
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
	"""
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


import qshot.filesys.version_path as vpath
def dataSetter_pathResolved(item, rowObject, colConfig, rowData):
	path = vpath.get_path(rowData)
	return {
	    'value': path,
	    'display': path
	}
