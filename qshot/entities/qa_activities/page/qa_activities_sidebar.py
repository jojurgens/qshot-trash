from qshot.qsix import *
from qshot import odict, loggers, api
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox

class SideBar(sidebar.SideBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar(TaskWork)')

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()

		bx18['qs_projectname'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Qshot Project',
		    'values': self._getColumnValues('qs_projectname'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['fm_projectname'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Qore Project',
		    'values': self._getColumnValues('fm_projectname'),
		    'boxSuper': 'ListFilterBox'
		}
		bx18['category_label'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Category Label',
		    'values': self._getColumnValues('category_label'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['Name'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Name',
		    'values': self._getColumnValues('Name'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['label'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Activity Label',
		    'values': self._getColumnValues('label'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['qs_entity_type'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Entity Type',
		    'values': self._getColumnValues('qs_entity_type'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['qs_asset_type'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Asset Type',
		    'values': self._getColumnValues('qs_asset_type'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['qs_step'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Entity Type',
		    'values': self._getColumnValues('qs_step'),
		    'boxSuper': 'ListFilterBox'
		}
		return bx18

	def _getColumnValues(self, colname):
		stuff = api.execute_query('SELECT %s FROM Qa_activities' % colname)
		return sorted(set([x[colname] for x in stuff]))