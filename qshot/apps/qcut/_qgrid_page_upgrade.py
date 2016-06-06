"""
We wll eventually replace the very old treeview (from 2012) with the current
version of EntityPage/Qgrid, but that will have to wait.
"""

import time
import qshot
qshot.NO_SPLASHSCREEN = True
from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.columns as qgrid_columns

class ColumnConfig(qgrid_columns.ColumnConfig):
	#__debug = register_logger(get_logname(__file__) + '.ColumnConfig').debug

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self._columns_config = [('create',             '',  'str', False, {}),
		                        ('cut_order',          '',  'str', False, {}),
		                        ('thumbnail',          '',  'str', False, {}),
		                        ('id',                 '',  'int', False, {}),
		                        ('sg',                 '',  'int', False, {}),
		                        ('name',               '',  'str', False, {}),
		                        ('name_orig',          '',  'str', False, {}),

		                        ('cut',                '',  'str', False, {}),
		                        ('cut_in',             '',  'int', False, {}),
		                        ('cut_out',            '',  'int', False, {}),
		                        ('cut_orig',           '',  'int', False, {}),
		                        ('cut_in_orig',        '',  'int', False, {}),
		                        ('cut_out_orig',       '',  'int', False, {}),

		                        ('edit',               '',  'int', False, {}),
		                        ('edit_in',            '',  'int', False, {}),
		                        ('edit_out',           '',  'int', False, {}),
		                        ('edit_in_orig',       '',  'int', False, {}),
		                        ('edit_out_orig',      '',  'int', False, {}),

		                        ('source_in',          '',  'int', False, {}),
		                        ('source_out',         '',  'int', False, {}),

		                        ('global_in',          '',  'int', False, {}),
		                        ('global_out',         '',  'int', False, {}),

		                        ('duration',           '',  'int', False, {}),
		                        ('duration_orig',      '',  'int', False, {}),

		                        ('seconds',            '',  'str', False, {}),
		                        ('duration_summary',   '',  'str', False, {}),

		                        ('audio_offset',       '',  'int', False, {}),
		                        ('audio_in',           '',  'int', False, {}),
		                        ('audio_out',          '',  'int', False, {}),

		                        ('head/tail',          '',  'int', False, {}),
		                        ('head_in',            '',  'int', False, {}),
		                        ('tail_out',           '',  'int', False, {}),

		                        ('xml',                '',  'str', False, {}),

		                        ('gap',                '',  'int', False, {}),
		                        ('gap_before',         '',  'int', False, {}),
		                        ('gap_after',          '',  'int', False, {}),

		                        ('messages',           '',  'str', False, {}),
		                        ('transition',         '',  'str', False, {}),
		                        ('mute',               '',  'str', False, {}),
		                        ('extra',              '',  'str', False, {}),
		                        ('audio',              '',  'str', False, {}),
		                        ('clip',               '',  'str', False, {}),
		                        ('clip_orig',          '',  'str', False, {}),
		                        ('imseq',              '',  'str', False, {}),
		                        ('zero_offset',        '',  'str', False, {})]

		self.args = {
	                'gridConfig': {},
	                'no_grouping': [],

	                'defaultColumnWidths':  {'gap_after': 70, 'edit_in': 43, 'clip': 162, 'duration': 54,
		                                     'gap_before': 87, 'messages': 60, 'edit_out': 55, 'source_out': 66,
		                                     'id': 82, 'xml': 221, 'create': 30, 'mute': 37, 'file_info': 80, 'audio_offset': 75,
		                                     'edit_out_orig': 77, 'name_orig': 93, 'clip_orig': 81, 'zero_offset': 31,
		                                     'thumbnail': 77, 'extra': 36, 'cut_out_orig': 74, 'cut_in': 43, 'imseq': 313,
		                                     'cut_in_orig': 65, 'name': 96, 'transition': 60, 'cut_order': 61,
		                                     'edit_in_orig': 71, 'source_in': 61, 'cut_out': 50, 'sg': 39},
		            'tooltips': {}
	            }
		columns_show = ('create thumbnail name cut_in cut_out edit_in edit_out duration '
		                'seconds audio_offset gap_before gap_after clip imseq').split(' ')
		self.args['hideColumns2016'] = [k[0] for k in self._columns_config if k[0] not in columns_show]
		self.args['hideColumns2016'].extend([k[0] for k in self._columns_config if '_orig' in k[0]])

		self.do_that_thing()

	def getColumnWidths(self):
		return {' ': 30}



class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'FcpCutList'
	_config_overrides = {
	    'classes': {
	        #'GridContextMenuX': projectfile_menu.ViewContextMenu,
	        #'GridContextMenuX_module': projectfile_menu,
	        'columns': ColumnConfig
	        },
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_viewButtons': False,
	        'has_sidebar': False,
	        'has_subtabs': False,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	def load(self, projectfile):
		raise Exception('sljksdksldlskldksldlk')


def standalone(parent, config_global):
	from qshot.config import default_projects as _default_projects
	class App:
		__id__ = ('qScripts', 'FcpCutList')
		PAGES = {}

	APP = App()

	if not config_global:
		from qshot.gui.main_config import GuiConfig
		config_global = GuiConfig(parent, APP=APP)

	page = Page(parent,
	            MEGA = APP,
                #app_id = ('qScripts', 'FcpCutList'),
                project = _default_projects['no_project'],
                projectname = _default_projects['no_project']['code'],
                config_global = config_global)
	page.build()
	page.toolBar.view_buttons.hide()
	page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
	page.toolBar.view_buttons_menuButton.hide()
	page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	return page


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	page = standalone(None, None)
	page.GRID.view().show()
	page.widget.show()
	qapp.exec_()
