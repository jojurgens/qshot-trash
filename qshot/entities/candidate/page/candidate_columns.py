
from qshot.qgrid.columns import Column
import qshot.qgrid.columns as qgrid_columns
from qshot.loggers import register_logger
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
import qshot.gui.tagEditor2 as tagEditor2

_LOGNAME = 'qshot.entities.user.page.user_columns'


IS_DEV = False
class ColumnConfig(qgrid_columns.ColumnConfig):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, gridConfig=None, **swallow):
		self.__debug('')

		_columns_config = [
		    # code            name           type     editable  hidden   html   config
			('hack',              '.',                'str',  False,  {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',                'Database id',      'id',   False,  {'hidden': True, }),
		    ('code',              '',                 'str',  True,   {'hidden': True, 'multiEdit':False}),
			('name',              '',                 'str',  True,   {                'multiEdit':False}),
			('email',             '',                 'str',  True,   {'hidden': True, 'multiEdit':False}),
			('phone',             '',                 'str',  True,   {'hidden': True, 'multiEdit':False}),
			('nationality',       '',                 'str',  True,   {                'multiEdit':True}),
			('language',          '',                 'str',  True,   {'hidden': True, 'multiEdit':True}),
			('city',              '',                 'str',  True,   {                'multiEdit':True}),
			('work_permit_nor',   'Norw Work Permit', 'bool', True,   {                'multiEdit':True}),
			('work_permit_eu',    'Eu Work Permit',   'bool', True,   {                'multiEdit':True}),
			('submitted',         '',                 'str',  False,  {                'multiEdit':False}),
			('position',          '',                 'str',  True,   {                'multiEdit':True}),
			('job_ad',            'Job Ad Text',      'str',  True,   {                'multiEdit':True}),
			('from_when',         'Available From',   'str',  False,  {'hidden': True, 'multiEdit':True}),
		    ('category',          '',                 'str',  True,   {'multiEdit':True,
		                                                               'radioValues': ['NA',
		                                                                               'Student',
		                                                                               'Professional',
		                                                                               'Qvisten',
		                                                                               'Company',
		                                                                               'India',
		                                                                               'Rejected']}),
		    tagEditor2.Column(),
		    #tagEditor2.Column(code='position_tags',  nicename='COCKSHIT'),
		    #tagEditor2.Column(code='worked_at_tags', nicename='FUCKYOU'),
			('additional_info',   '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('strengths',         '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('years_experience',  '',               'int',  True,   {'hidden': True, 'multiEdit':True}),
		    ('comment',           '',               'str',  True,   {                'multiEdit':True}),
		    ('sent_mail',         '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('assign_to',         '',               'str',  True,   {'hidden': True, 'multiEdit':True}),
		    ('main_text',         '',               'str',  True,   {                'multiEdit':True, 'wordwrap': True}),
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



##	work_permit_nor   = sq.Column(sq.Boolean)
##	work_permit_eu    = sq.Column(sq.Boolean)
##	language          = sq.Column(sq.String(256),    default='')
##	years_experience  = sq.Column(sq.Integer,        default=0)
##	imdb              = sq.Column(sq.String(256),    default='')
##	selfie            = sq.Column(sq.String(256),    default='')

		columns_width = {'path_cv': 50, 'code': 35, 'updated_at': 50, 'hack': 0, 'id': 35,
		                 'additional_info': 82, ' ': 30, 'current_positions': 107, 'url_showreel': 66,
		                 'updated_by_str': 50, 'path_folder': 50, 'how_find': 266, 'from_when': 82,
		                 'strengths': 217, 'main_text': 217, 'thumbnail': 42,
		                 'showreel_password': 59, 'tagstr': 118, 'city': 93, 'phone': 101,
		                 'nationality': 71, 'url_cv': 164, 'created_by_str': 50, 'name': 142,
		                 'created_at': 50, 'submitted': 82, 'email': 164, 'path_showreel': 104}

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


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])