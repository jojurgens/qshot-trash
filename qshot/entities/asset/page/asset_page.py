from qshot.qt import QtGui, QtCore, Qt
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.asset.page.asset_menu as asset_menu

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

##class Page(EntityPage):
##	page_type = 'Asset'
##	_config_overrides = {
##	    'classes': {
##	        'GridContextMenuX': asset_menu.ViewContextMenu,
##	        'GridContextMenuX_module': asset_menu
##	    },
##	    'config': {
##	        'gridConfig': {
##	            'defaultGrouping': 'type'
##	        }
##	        #'main_area_tabs': 'current' not in __file__,
##	        #'gridConfig': {
##	        #    'enableDrag': True,
##	        #   'enableDrop': True
##	        #}
##	    }
##	}
class Page(entity_page.EntityPage):
	page_type = 'Asset'
	_refactor_page_constructor = True

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': asset_menu.ViewContextMenu,
	        'GridContextMenuX_module': asset_menu
	    },
	    #'pageConfig2017': {
	    #    'sidebar_width': 280
	    #},
	    'gridConfig2017': {
	        'thumbnailRatio': 1,
	        'defaultGrouping': 'category'
	    }
	}
	__log = register_logger(_LOGNAME)


	def getPageFilters(self, caller='?'):
		filters = super(Page, self).getPageFilters(caller)
		if self.projectname=='qvisten_assets':
			IGNORE = ['assetlib_demo', 'kutoppen_tv', 'pelle2_animatic1', 'solan',
			          'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
			          'solan', 'solan2', 'solan3', 'hakkebakke', 'dmt', 'DELETE',
			          'hakkebakke_pilot', 'mayarigs', 'matrevolusjon',
			          'elias_filmkam','elias_island']
			filters['conditions'] = {'operator': 'all',
			                         'conditions': [['projectname', 'is_not', IGNORE],
			                                        ['tagstr', 'is_not', 'char'],
			                                        ]}
		elif self.projectname=='qvisten_characters':
			IGNORE =  ['assetlib_demo', 'kutoppen_tv', 'pelle2_animatic1', 'solan',
			           'big_buck_bunny', 'pelle1_KILL', 'sintel', 'test_project',
			           'solan', 'solan2', 'solan3', 'hakkebakke', 'dmt', 'DELETE',
			           'hakkebakke_pilot', 'mayarigs', 'matrevolusjon']
			filters['conditions'] = {'operator': 'all',
			                         'conditions': [['projectname', 'is_not', IGNORE],
			                                        ['tagstr', 'is', 'char'],
			                                        ]}
		elif self.projectname=='qvisten_stopmotion':
			filters['conditions'] = {'operator': 'all',
			                         'conditions': [['projectname', 'is', ['solan','solan2','solan3','hakkebakke']]]}

		if filters in ({}, {'custom_search_filter': False}):
			filters['conditions'] = {'operator': 'all',
			                         'conditions': [['project_id', 'is', self.project['id']]]}

		return filters


if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.asset(has_sidebar=False,
	                                    has_notes=False,
	                                    has_movie=False,
	                                    auto_load=False,
	                                    has_subtabs=False,
	                                    debugButtonInToolbar = True)
