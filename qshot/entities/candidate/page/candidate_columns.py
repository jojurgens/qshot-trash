
from qshot.qgrid2.columns import Column
import qshot.qgrid2.columns as qgrid_columns
from qshot.loggers2 import getLogger
import qshot.gui.widgets.tagEditor as tagEditor2
from qshot.gui.columns.misc_columns import InterestDelegate
from qshot.api.cache import GigaCache
import qshot.entities.candidate
_LOGNAME = 'qshot.entities.user.page.user_columns'


IS_DEV = False
class ColumnConfig(qgrid_columns.ColumnConfig):#import qshot.qgrid2.grid_delegate as delegate
	__debug = getLogger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, project, gridConfig, **swallow):
		self.__debug('')

		_columns_config = [
		    # code                name               type     editable  hidden   html   config
			('hack',              '.',                'str',  False,  {'width':15, 'hidden':True, 'private':True}),
		    ('thumbnail',         '',                 'thumbnail',False,  {'width':128}),
		    ('category',          '',                 'str',  True,   {'multiEdit':True,
		                                                               'cellContextMenu': ContextMenu,
		                                                               'cellContextMenu_args': {'gigacache_refresh': True},
		                                                               'showMenuOnDoubleClick': True}),
		    ('interest',          '',                 'str',  True,   {'multiEdit':True,
		                                                               'cellContextMenu': ContextMenu,
		                                                               'cellContextMenu_args': {'values': qshot.entities.candidate.LEVEL_OF_INTEREST},
		                                                               'showMenuOnDoubleClick': True,
		                                                               'cellDelegateClass': InterestDelegate}),
		    ('position',          '',                 'str',  True,   {'multiEdit':True,
		                                                               'cellContextMenu': ContextMenu,
		                                                               'cellContextMenu_args': {'gigacache_refresh': True},
		                                                               'showMenuOnDoubleClick': True}),
			('id',                'Database id',      'int',  False,  {'hidden': True, }),
		    ('code',              '',                 'str',  True,   {'hidden': True, 'multiEdit':False}),
			('name',              '',                 'str',  True,   {                'multiEdit':False}),
			('email',             '',                 'str',  True,   {'hidden': True, 'multiEdit':False}),
			('phone',             '',                 'str',  True,   {'hidden': True, 'multiEdit':False}),
			('nationality',       '',                 'str',  True,   {'multiEdit':True,
		                                                               'cellContextMenu': ContextMenu,
		                                                               'cellContextMenu_args': {'gigacache_refresh': True},
		                                                               'showMenuOnDoubleClick': True}),
			('language',          '',                 'str',  True,   {'multiEdit':True,
		                                                               'cellContextMenu': ContextMenu,
		                                                               'cellContextMenu_args': {'gigacache_refresh': True},
		                                                               'showMenuOnDoubleClick': True}),
			('city',              '',                 'str',      True,   {                'multiEdit':True}),
			('hidden',             '',                'bool',     True,   {'hidden': True, 'multiEdit':True}),
			('work_permit_nor',   'Norw Work Permit', 'bool',     True,   {                'multiEdit':True}),
			('work_permit_eu',    'Eu Work Permit',   'bool',     True,   {                'multiEdit':True}),
		    ('submitted',         '',                 'datetime', False,  {                'multiEdit':False}),
		    ('comment',           '',                 'str',      True,   {                'multiEdit':True}),
		    ('interview',         '',                 'datetime', False,  {'hidden': True, 'multiEdit':True}),
			('job_ad',            'Job Ad Text',      'str',      True,   {                'multiEdit':True}),
			('from_when',         'Available From',   'datetime', False,  {'hidden': True, 'multiEdit':True}),

		    #tagEditor2.Column(),
		    #tagEditor2.Column(code='position_tags',  nicename='COCKSHIT'),
		    #tagEditor2.Column(code='worked_at_tags', nicename='FUCKYOU'),
			('additional_info',   '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('strengths',         '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('years_experience',  '',               'int',  True,   {'hidden': True, 'multiEdit':True}),
		    #('sent_mail',         '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    #('assign_to',         '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('main_text',         '',               'str',  True,   {                'multiEdit':True}),
			('url_cv',            '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
			('url_showreel',      '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('showreel_password', 'Reel Password',  'str',  True,   {'hidden': True, 'multiEdit':True}),
			('imdb',              '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
			('selfie',            '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('how_find',          '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('path_folder',       '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
			('path_showreel',     '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
			('path_cv',           '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		]

		columns_width = {'work_permit_nor': 50, 'comment': 50, 'code': 35, 'selfie': 50, 'sent_mail': 50, 'imdb': 50, 'hack': 0, 'path_folder': 50,
		                 'additional_info': 82, 'category': 58, ' ': 0, 'url_showreel': 66, 'updated_by_str': 44, 'id': 35, 'how_find': 266, 'from_when': 82,
		                 'strengths': 133, 'thumbnail': 42, 'showreel_password': 59, 'tagstr': 118, 'city': 54, 'work_permit_eu': 50, 'job_ad': 115,
		                 'updated_at': 81, 'phone': 100, 'nationality': 67, 'url_cv': 84, 'assign_to': 50, 'created_by_str': 36, 'path_cv': 50, 'name': 90,
		                 'language': 49, 'years_experience': 50, 'created_at': 75, 'submitted': 82, 'email': 164, 'path_showreel': 104, 'position': 70,
		                 'main_text': 290}

		wordwrap = 'category,name,position,job_ad,additional_info,strengths,comment,main_text,how_find'.split(',')
		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					#'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
				    'wordwrap': code in wordwrap,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				#if not isinstance(entry, qgrid_columns.ColumnConfig):
				#	raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self._add_auditing_columns()

import qshot.gui.menus
class ContextMenu(qshot.gui.menus.ViewContextMenu):
	def __init__(self, parent, *args, **kwargs):
		super(ContextMenu, self).__init__(parent, *args, **kwargs)

	def add_items(self):
		from qshot.api.cache import GigaCache

		code = self.first['kolumnConfig'].code
		self.makeAction(self.first.kolumnConfig.nicename, enabled=False)
		self.addSeparator()

		menuConfig = self.first.kolumnConfig.get('cellContextMenu_args',{})
		if 'values' in menuConfig:
			values = [x['code'] for x in menuConfig['values']]
		else:
			values = GigaCache.get_columnvalues('Candidate', code,
				                                refresh=menuConfig.get('gigacache_refresh'))

		for entry in values:
			callback = lambda x, value=entry:\
				self.savePopupMenuValue(code, value)
			self.makeAction(entry, callback)

		self.addSeparator()
		self.makeAction('Clear', callback = \
			            lambda *x: self.savePopupMenuValue(code, ''))
		self.addSeparator()

	def add_items_first(self):
		pass

	def savePopupMenuValue(self, colname, value):
		ids = [x.sourcedata['id'] for x in self.selected]
		self.signal_command.emit('save_multiple', {'colname':colname,
			                                       'ids':ids,
			                                       'value':value})
	# RenderMenu:
	def __renderMenu_savePopupMenuValue(self, value):
		args = {
		    'column': self.first.kolumnConfig.code,
		    'entities': qshot._entity_hash(self._menuSelectedEntities()),
		    'hello': 98987,
		    'value': value
		}
		self.signal_command.emit('save_multiple_jan2017', args)