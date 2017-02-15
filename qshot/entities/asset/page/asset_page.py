from qshot.qt import QtGui, QtCore, Qt
from qshot.gui.pages.entity_page import EntityPage
import qshot.gui.menus
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Page(EntityPage):
	page_type = 'Asset'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_details': False,
	        'has_sidebar': True,
	        'sidebar_width': 280,
	        'has_subtabs': True,
	        'gridConfig': {
	            'defaultGrouping': 'type'
	        }
	        #'main_area_tabs': 'current' not in __file__,
	        #'gridConfig': {
	        #    'enableDrag': True,
	        #   'enableDrop': True
	        #}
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
		return filters

