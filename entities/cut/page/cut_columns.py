from qshot.qt.color import Color2
import qshot.qt.icons as qicons
from qshot.entities.task.page.task_cell import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn


class ColumnConfig(object):
	columns = [
	    {'name': 'id',              'nicename': '\nid',            'datatype': 'int'},
	    ThumbnailColumn(width=20),
	    {'name': 'seqname',         'nicename': '\nSeq',           'datatype': 'str', 'hidden':True},
	    {'name': 'shotname',        'nicename': '\nShot',          'datatype': 'str', 'editable':True},
	    {'name': 'clip_name',       'nicename': '\nClip Name',     'datatype': 'str', 'editable':True, 'wordwrap': True},

	    TaskSummaryColumn('task:render',    'Render',   editable=False,   **{'hidden':True, 'width':33, 'step':'render',   'headerIcon':qicons.tasks.comp_12.getQPixmap()}),
	    TaskSummaryColumn('task:comp',      'Comp',     editable=False,   **{'hidden':0, 'width':33, 'step':'comp',   'headerIcon':qicons.tasks.comp_12.getQPixmap()}),

	    {'name': 'errors',          'nicename': 'Footage\nErrors','datatype': 'str', 'hidden': True},
	    {'name': 'rendered',        'nicename': '\nRendered',     'datatype': 'str', 'align':'right', 'hidden': True},


	    #VersionCountColumn('version_count', 'Version\nCount'),
	    VersionColumn('version_latest',  'Latest\nVersion'),
	    #VersionErrorsColumn('version_errors',  'Render Errors'),

	    {'name': 'uses',            'nicename': 'Clip\nUsed ',     'datatype': 'int', 'hidden':True},
	    {'name': 'status',          'nicename': '\nStatus',        'datatype': 'str'},
	    {'name': 'm2',              'nicename': 'Speed\nChange',   'datatype': 'str'},
	     {'name': 'edit_in_tc',      'nicename': 'Reel In\nTimeCode', 'datatype': 'str', 'html': True, 'editable':True},
	    {'name': 'edit_out_tc',     'nicename': 'Reel Out\nTimeCode', 'datatype': 'str', 'html': True, 'editable':True},

	    {'name': 'edit_in',         'nicename': 'Reel\nIn',        'datatype': 'str', 'editable':True},
	    {'name': 'edit_out',        'nicename': 'Reel\nOut',       'datatype': 'str', 'editable':True},
	    {'name': 'edit_source_in',  'nicename': 'Cut\nIn',         'datatype': 'int'},
	    {'name': 'edit_source_out', 'nicename': 'Cut\nOut',        'datatype': 'int'},
	    {'name': 'length_edit',     'nicename': 'Cut\nLength',     'datatype': 'int'},

	    {'name': 'shot_cut_in',     'nicename': 'qShot\nIn',       'datatype': 'int', 'hidden':False},
	    {'name': 'shot_cut_out',    'nicename': 'qShot\nOut',      'datatype': 'int', 'hidden':False},
	    {'name': 'length_shot',     'nicename': 'Shot\nLength',    'datatype': 'int', 'hidden':False},

	    {'name': 'version_in',      'nicename': 'Render\nIn',      'datatype': 'int'},
	    {'name': 'version_out',     'nicename': 'Render\nOut',   'datatype': 'int'},
	    {'name': 'length_version',  'nicename': 'Render\nLength','datatype': 'int'},

	    {'name': 'snip_head',       'nicename': 'Snip\nHead',     'datatype': 'int'},
	    {'name': 'snip_tail',       'nicename': 'Snip\nTail',     'datatype': 'int'},

	    {'name': 'comments',        'nicename': 'Editorial\nComments','datatype': 'str', 'hidden':True},
	    {'name': 'media',           'nicename': '\nMedia',        'datatype': 'str',  'editable':True, 'wordwrap':True, 'hidden': False},
	]

	_column_widths = {'clip_name': 80,
	                  'uses': 33,
	                  'comments': 100,
	                  'edit_in': 47,
	                  'edit_out': 47,
	                  'edit_in_tc': 70,
	                  'edit_out_tc': 70,
	                  'edit_source_in': 30,
	                  'edit_source_out': 32,
	                  'shot_cut_in': 40,
	                  'shot_cut_out': 40,
	                  'status': 50,
	                  'id': 30,
	                  'length_edit': 47,
	                  'length_shot': 45,
	                  'length_version': 47,
	                  'version_latest': 250,
	                  'media': 524,
	                  'seqname': 50,
	                  'shotname': 81,
	                  'snip_head': 37,
	                  'snip_tail': 36,
	                  'version_in': 49,
	                  'task:comp': 55,
	                  'task:render': 30,
	                  'version_out': 45}
	for c in columns:
		c['width'] = _column_widths.get(c['name'], 80)
		#c['html'] = True
	del(_column_widths, c)

	def __init__(self, projectname='', **swallow):
		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self.set_colors()

		for k in 'edit_in_tc edit_out_tc edit_in edit_out'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'Reel edit position (from Premiere)'

		for k in 'edit_source_in edit_source_out edit_in edit_out'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'Individual cut in/out (in Premiere), relative to each Quicktime\'s start frame'


		for k in 'shot_cut_in shot_cut_out length_shot'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'qShot frame numbers'

		for k in 'version_in version_out length_version'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'Rendered image sequence frame numbers'

		for k in 'snip_head snip_tail'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'Editorial changes (when rendeed footage is longer than cut. Double check these in Hiero'

	def set_colors(self):
		# background colors
		named = self.columns_by_name

		# edit_in_tc edit_out_tc
		for cn in 'edit_in edit_out edit_source_in edit_source_out length_edit'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  Color2((36,50,38))#((36,42,51))

		for cn in 'shot_cut_in shot_cut_out length_shot'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  Color2((50,36,48))

		for cn in 'version_in version_out length_version'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  Color2((36,42,51))
##						             [(228, 228, 240), (36,42,51)],
##						             # dark row > windows theme / maya theme
##						             [(222, 222, 240), (31,37,44)])
##
##		if 'edit_in' in named:
##			for cn in ('edit_in', 'edit_out'):
##				named[cn]['backgroundColor'] = (
##					                     [(242, 227, 225), (36,50,38)],
##					                     [(237, 219, 216), (33,45,32)])
##
##		for cn in ('cut_duration', 'seconds'):
##			named[cn]['backgroundColor'] = (
##					                 [(228,242,225), (50,36,48)],
##					                 [(219,237,216), (44,32,45)])