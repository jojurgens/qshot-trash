from qshot.entities.shot.page.shot_columns import *

class ColumnConfig(ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname

		self._columns_config = [
			('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			#FilmStripColumn(gridConfig=gridConfig, width=128),
			#ThumbnailColumn(width=180),
			('id',            'id',        'id',       False,   {'hidden': True}),

			('code',          'Name',      'str',      False   , {'wordwrap': True, 'delegate': 'shot'}),

			#('title',          '',         'str',      True   , {'hidden': not SOLAN12, 'wordwrap': 1}),
			#('location',       '',         'str',      True   , {'hidden': not SOLAN}),
##		    ('int_ext',        'Int Ext',  'str',      True   , {'hidden': True}),
##			('time_of_day',    'Time of Day','str',    True   , {'hidden': not SOLAN}),
			('description',    '',         'str',      edit   , {'lineBreaks': True,
		                                                         'width':50,
		                                                         'showCellTooltip': True}),
##			('priority',       '',         'int',      edit   , {'hidden': projectname!='solan2_animatic2',
##		                                                         'private': projectname!='solan2_animatic2',
##				                                                 'width':50,
##		                                                         'showCellTooltip': True,
##				                                                 'cellDelegateClass': PriorityColorDelegate}),
##			('cut_in',        'Cut In',    'int',      edit   , {'hidden': not _MAYA}),
##			('cut_out',       'Cut Out',   'int',      edit   , {'hidden': not _MAYA}),
##
##			('edit_in',       'Edit In',   'int',      edit   , {'hidden': not _MAYA}),
##			('edit_out',      'Edit Out',  'int',      edit   , {'hidden': not _MAYA}),
##
##			('cut_duration',  'Frames',    'int',      False,   {'align': 'right'}),
##			('seconds',       'Seconds',   'str',      False,   {'align': 'right', 'hidden': False,     'wordwrap': True}),
##			('movie_date',    '',          'str',      False,   {'align': 'right', 'hidden': not SOLAN, 'wordwrap': True}),
##			('fps',           '',          'int',      False,   {'align': 'right', 'hidden': True,      'wordwrap': True}),

			('projectname',    'Project',   'str',     False,   {'hidden': True}),
		    ('seqname',        'Sequence',  'str',     False,   {'hidden': True}),
		    #('shots',          '',          'str',     False,   {'cellClass': ShotListCell}),
##			('scenename',      'Scene',     'str',     False,   {'hidden': not _MAYA, 'wordwrap': True}),
##
##			('screenplay',      '',         'str',     edit,    {'hidden':  'solan2_animatic2' not in projectname,
##		                                                         'private': 'solan2_animatic2' not in projectname,
##		                                                         'width':250,
##		                                                         'lineBreaks': True,
##		                                                         'showCellTooltip': True}),

##		    ('audio',         'Audio',         'str',  True,    {'wordwrap': 1, 'hidden':True, 'showCellTooltip': True}),
##		    ('audio_offset',  'Audio Offset',  'int',  True,    {'hidden':True}),
##		    ('has_dialogue',  '',              'bool',  True,   {'hidden': not SOLAN2}),

		    ('created_by_str', 'Created by',   'str',      False, {'hidden': True, 'auditing':True}),
			('created_at',     'Created on',   'date',     False, {'hidden': True, 'auditing':True}),
			('updated_by_str', 'Updated by',   'str',      False, {'hidden': True, 'auditing':True}),
			('updated_at',     'Updated on',   'date',     False, {'hidden': True, 'auditing':True}),

		    ('path_root',      'Root Folder',   'str',      False, {}),
		    ('path_base',      'Maya File',     'str',      False, {})
		]


		self.args = {
	                'gridConfig': gridConfig or {},
	                'no_grouping': ['projectname', 'seqname', 'scenename',
				                    'shotname', 'seconds','cut_in', 'cut_out', 'edit_in',
				                    'edit_out', 'cut_duration'],
	                'defaultColumnWidths': {},
	            'columns_hide': {},
		        'tooltips': {
		                    'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		                }
	            }
		self.insert_task_columns(insert_after='seqname')
		self.do_that_thing()