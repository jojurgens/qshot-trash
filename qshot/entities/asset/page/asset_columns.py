import time, sys
_MAYA = False#'maya' in sys.executable
import qshot.config_tasks as config_tasks
import qshot.api.requests as requests
import qshot.qgrid.delegates
import qshot.qgrid.data
import qshot.qgrid.columns as qgrid_columns
import qshot.api.asset as api_asset
import qshot.entities.qgrid as qgrid
import qshot.gui.tagEditor2 as tagEditor2
from qshot.gui.columns.entity_columns import PriorityDelegate
from qshot.entities.task.page.task_summary import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
import qshot.gui.columns.path_columns as path_columns
from qshot.configg.gui import COLORS

IS_DEV = False
EDIT = True



def get_types(parent, option, index, projectname=None):
	projectname = projectname or index.internalPointer()._sourceData_['projectname']
	return get_types_query(projectname)

def get_types_query(projectname): # mov this to AssetCache
	types = requests.select('Asset', 'type',
	                        'type!="" AND projectname="%s" AND retired=0' % projectname,
	                        'type', 'type')
	types = [x['type'].capitalize() for x in types]
	#for x in  ['Char', 'Prop', 'Set', 'Setdress', 'Vehicle']:
	#	if x not in types:
	#		types.append(x)
	return sorted(set(types))

def get_subtypes(parent, option, index):
	pid = index.internalPointer()._sourceData_['project_id']
	return api_asset.AssetCache().get_subtypes(project_id=pid)

def get_techniques(parent, option, index):
	return api_asset.AssetCache().get_techniques()

def invalidate_assetType_cache(view, value):
	types = get_types(None,None,None, view.topLevelWidget().current_page().projectname)
	view.topLevelWidget().current_page().sidebar.boxes['assetType2'].load(types)
	cc = api_asset.AssetCache()
	if cc._subtypes and value not in cc._subtypes:
		api_asset.AssetCache()._subtypes = None

def refresh_sidebar_after_adding_new_asset_type(page):
	types = get_types_query(page.projectname)
	page.sidebar.boxes['assetType2'].load(types)

def invalidate_assetType_cache(view, value):
	view.topLevelWidget().current_page().sidebar.boxes['assetType2'].load(
	    get_types(None,None,None,view.topLevelWidget().current_page().projectname))
	cc = api_asset.AssetCache()
	if cc._subtypes and value not in cc._subtypes:
		api_asset.AssetCache()._subtypes = None

def invalidate_asset_subtypes_cache(value):
	cc = api_asset.AssetCache()
	if cc._subtypes and value not in cc._subtypes:
		api_asset.AssetCache()._subtypes = None

def invalidate_asset_techniques_cache(value):
	cc = api_asset.AssetCache()
	if cc._techniques and value not in cc._techniques:
		api_asset.AssetCache()._techniques = None

def afterTagsChanged(view, value):
	view.topLevelWidget().current_page().sidebar.boxes['tags'].load()


class AssetCell(qshot.qgrid.data.Cell):
	# almost identical to shotform_assetboxes.Cell

	def set_data(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		names = []
		text = self.value
		asstype = self._rowSourceData['type'].lower()
		if asstype == 'char':
			text = '<font color=%s>%s</font>' % (COLORS.asset.char, text)
		elif 'morten' in asstype or 'bakery' in asstype: # hackebakke
			text = '<font color=%s>%s</font>' % (COLORS.asset.prop_morten, text)
		elif 'bakery' in asstype: # hackebakke
			text = '<font color=%s>%s</font>' % (COLORS.asset.prop_bakery, text)
		elif asstype.startswith('prop'):
			text = '<font color=%s>%s</font>' % (COLORS.asset.prop, text)
		elif 'set' in asstype:
			text = '<font color=%s>%s</font>' % (COLORS.asset.set, text)
		else:
			text = '<font color=lightgrey>%s</font>' % text

		self.value_display = text
		self.value_sort = self.value or 'zzzzzz'

class ScreenTimeCell(qshot.qgrid.data.Cell):
	def set_data(self):
		frames = self._rowSourceData.get('screen_time') or ''
		if frames:
			self.value = frames

			if frames > 3600:
				self.value_display = '{0:.1f} min'.format((float(frames) / 24) / 60)
			else:
				self.value_display = '{0:01d} sec'.format(frames / 24)
			self.value_sort = self.value or 'zzzZZZzzz'
		else:
			self.value_display = ''

class CountCell(qshot.qgrid.data.Cell):
	def set_data(self):
		frames = self._rowSourceData.get('screen_time') or ''
		if frames:
			self.value = frames
			self.value_display = self._rowSourceData['shotcount_text']
			self.value_sort = frames
		else:
			self.value_display = ''


class ColumnConfig(qgrid_columns.ColumnConfig):
	def __init__(self, projectname='', gridConfig=None, **swallow):
		SM = projectname in ('hakkebakke','solan3')
		SM_ODD = projectname in ('hakkebakke','odd','solan3')
		SHOW_SHOTCOUNT = (projectname in ('elias','knutsen','odd','sabeltann') or SM)
		SEQ_SHOT_STR = 'Seq' if projectname in ('elias','knutsen') else 'Shot'

		_columns_config = [
			('hack',          '.',         'str',      False, {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',       False, {'hidden': not IS_DEV}),
			('projectname',   'Project',   'str',      False, {'wordwrap': True, 'hidden': projectname != 'All'}),

			('code',          'Name',       'str',      True,  {'cellClass': AssetCell,
		                                                        'html':True,
		                                                        'wordwrap': True}),
			('shortname',     'Short Name', 'str',      True,  {'hidden':not SM}),
		    #                                                    'cellDelegateClass': EntityCodeDelegate}),
		    #('status',        '',          'str',      True,   {'hidden': not SM}),
		    qgrid.StatusColumn(gridConfig=gridConfig,
		                       progressBar=False,
		                       hidden=not SM_ODD),

		    ('type', 'Type', 'str',  True, {
		        #'cellClass': AssetCell,
		        'cellDelegateClass': qshot.qgrid.delegates.CompleterDelegate,
		        'html': True,
		        'wordwrap': True,
		        'cellDelegateArgs': {
		            'listGetter': get_types,
		            'allow_custom': True,
		            'whatsThisThing': 'Asset Type',
		            'after_delegate_setvalue': invalidate_assetType_cache,
		            'listWidth': 80
		        }
		    }),

		    ('subtype', 'SubType', 'str',  True, {
		        #'cellClass': AssetCell,
		        'cellDelegateClass': qshot.qgrid.delegates.CompleterDelegate,
		        'html': True,
		        'wordwrap': True,
		        'cellDelegateArgs': {
		            'listGetter': get_subtypes,
		            'allow_custom': True,
		            'whatsThisThing': 'Asset SubType',
		            'after_delegate_setvalue': invalidate_assetType_cache,
		            'listWidth': 150
		        }
		    }),
##		    ('subtype', 'SubType', 'str',  True, {
##		        'cellDelegateClass': qshot.qgrid.delegates.CompleterDelegate,
##		        'cellDelegateArgs': {
##		            'listGetter': get_subtypes,
##		            'allow_custom': True,
##		            'whatsThisThing': 'Asset SubType',
##		            'listWidth': 200
##		        },
##		        'hidden': projectname not in api_asset.AssetCache().get_projects_with_subtypes()
##		    }),
		   #('subtype',  'SubType',  'str', True,  {'hidden':True}),
			('description',   '',           'str',      True,  {'hidden': not SM}),
			('animatable',    '',           'str',      True,  {'hidden': not SM, 'private': not SM}),

		    tagEditor2.Column(),

		    ('shotcount_text', SEQ_SHOT_STR+' Count/Length', 'str',    False, {'align':'right', 'private': not SHOW_SHOTCOUNT, 'cellClass': CountCell}),
			('screen_time',    SEQ_SHOT_STR+' Length',       'float',  True,  {'hidden': True,  'private': not SHOW_SHOTCOUNT, 'cellClass': ScreenTimeCell}),
			('shotcount',      SEQ_SHOT_STR+' Count',        'int',    True,  {'hidden': True,  'private': not SHOW_SHOTCOUNT}),


		    ('technique', 'Technique', 'str',  True, {
		        'cellDelegateClass': qshot.qgrid.delegates.CompleterDelegate,
		        'cellDelegateArgs': {
		            'listGetter': get_techniques,
		            'allow_custom': True,
		            'whatsThisThing': 'Asset Technique',
		            'after_delegate_setvalue': invalidate_asset_techniques_cache,
		            'listWidth': 300
		        },
		        'hidden': True
		    }),

##			('tag_str',       'Tags',        'str',        EDIT , {'wordwrap': True, 'hidden': not IS_DEV}),
##			('sequences',     '',            'entitylist', EDIT , {'wordwrap': True, 'hidden': not IS_DEV}),
##		    ('scenes',        '',            'entitylist', EDIT , {'wordwrap': True, 'hidden': not IS_DEV}),
##			('shots',         '',            'entitylist', EDIT , {'wordwrap': True, 'hidden': not IS_DEV}),

		]


		if projectname=='solan3':
			import qconfig.naming as qname
			for q in [u'q001.0', u'q003.0', u'q004.0', u'q005.0', u'q006.0', u'q007.0', u'q008.0', u'q009.0', u'q010.0', u'q011.0', u'q012.0', u'q013.0', u'q014.0', u'q015.0', u'q016.0', u'q017.0', u'q018.0', u'q019.0', u'q020.0', u'q021.0', u'q022.0', u'q024.0', u'q025.0', u'q026.0']:
				seqnum = qname._seqshot_num('Sequence',q, False)
				from qshot.qt.color import Color2
				_columns_config.append(('shotcount_seq_'+q, str(seqnum),  'int', False,
				                        {'columnGroup':'Sequences',
				                         'cellClass':  AssetSeqCountCell,
				                         'textColor': Color2([160,160,160]),
				                         'saveWidth': False,
				                         'hidden': not SHOW_SHOTCOUNT,
				                         'width':      20}))


		_columns_config.extend([
		    ('path_root',     'Root Folder', 'str',        True,  {'wordwrap': True,
		                                                           'html':True,
		                                                           'cellContextMenu': path_columns.AssetPathMenu,
		                                                           'cellClass': path_columns.AssetPathCell}),

			('path_ref',      'Master File', 'str',        True,  {'wordwrap': True,
		                                                           'html':True,
		                                                           'isFileName': True,
		                                                           #'cellContextMenu': AssetPathMenu,
		                                                           'cellClass': path_columns.AssetPathCell}),

			('_path_meta',      'Path Metadata', 'str',    True,  {'wordwrap': True,
		                                                           'html':True,
		                                                           'hidden': True,
		                                                           #'cellContextMenu': AssetPathMenu,
		                                                           'cellClass': path_columns.AssetPathCell}),
			('url',           'Web Page',    'str',        True,  {'wordwrap': True,
		                                                           'html':True,
		                                                           'hidden':True}),

			#('default_sort',  '',          'str',        False, {'wordwrap': True, 'hidden': not IS_DEV}),
		])
		steps3 = config_tasks.get_steps3('Asset', projectname)

		# find index of column after which we'll insert the task columns
		insert = [i for i,x in enumerate(_columns_config) \
		          if isinstance(x, (list, tuple)) and x[0]=='path_root'][0]

		for y, step in enumerate(steps3):
			if step.icon:
				headerIcon = step.icon.getQPixmap()
			task_column = TaskSummaryColumn('task:'+step.code,
			                                step.name,
			                                editable = False,
			                                width = 30,
			                                step = step.code,
			                                columnGroup = 'Tasks',
			                                gridConfig = gridConfig,
			                                headerIcon = headerIcon)
			if projectname=='elias' and step.code=='fur':
				task_column.hidden = True
			_columns_config.insert(insert+y, task_column)


		tooltips = {
		    'path_root': ("""The Asset's root folder. <br><br>If the path is shown in
		    grey, that means the asset folder couldn't be found on disk, and the path
		    shown is simply the default one. <br><br>

		    If the path is red, that means the folder is supposed to exist, but is
		    missing. <br><br>

		    To refresh the list of which folders that exist, shake your fist in the
		    air"""),

		    'path_ref': ("""The main Asset file that is used for referencing
		    into animation scenes.

		    <br><br>If the path is shown in grey, that means the file couldn't be
		    found on disk, and the path shown is simply the default one. <br><br>

		    If the path is red, that means the file is supposed to exist, but is
		    missing. <br><br>

		    To refresh the list of which files that exist, shake your fist in the
		    air""") }
		self._clean_tooltips(tooltips)

		no_grouping = ['thumbnail','id','hack']
		columns_width = {'code': 126,
				         'description': 196,
				         'hack': 0,
				         'id': 30,
				         'path_ref': 184,
				         'path_root': 165,
				         'scenes': 70,
				         'scenes': 50,
				         'sequences': 56,
				         'shots': 50,
				         'subtype': 50,
				         'tag_str': 72,
				         'url': 72,
				         'technique': 50,
				         'thumbnail': 49,
				         'type': 50}
		columns_hide = {}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry

				col = {
					'code':     code,
					'name':     code,
					'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
				    'width':    columns_width.get(code, 50),
					#'hidden':   config.get('hidden', False),
					'tooltip':  tooltips.get(code, '')
				}
				if config:
					col.update(config)
				self.columns.append(col)
			else:
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				self.columns.append(entry)
				if code in columns_width:
					entry.width = columns_width[code]

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self._add_auditing_columns()

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])


	def _clean_tooltips(self, tooltips):
		for k, v in tooltips.items():
			v = v.replace('\n',' ').replace('\t', ' ')
			while '  ' in v:
				v = v.replace('  ', ' ')
			tooltips[k] = v
		return tooltips

class AssetSeqCountCell(qshot.qgrid.data.Cell):
	def get_tooltip(self):
		return self._column.code