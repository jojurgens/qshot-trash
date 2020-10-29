from qshot import odict
from qshot import constants as c
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.loggers2 as loggers

class SideBar(sidebar.SideBar):
	page_type = 'SmLightSetup'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Movie)')

	def _boxConfig2018(self):
		self._debug2('')
		pageConf = self.config_page

		bx18 = odict()

		bx18['seqlist'] = {'boxClass': Box_LightSetup_SeqList,
		                   'boxTitle': 'Sequence'}
		return bx18

	def getSidebarFilters(self, caller='?'):
		return []
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters
		def make_condition(clauses):
			if clauses:
				return {
				    'operator': 'all',
				    'hello': '30e3j30-'+str(self),
				    'conditions':  clauses}
			return {}

		condition_groups = []

		# ugly seq hack: Must use names - for some reason
		sequences = self.boxes['seqlist'].content.selectedEntities()
		sequences = [x['code'] for x in sequences]
		if sequences:
			condition_groups.append(
			    make_condition([['seqname', 'is', sequences]]))

		statuses = self.boxes['status'].get_selected()
		if statuses:
			condition_groups.append(
			    make_condition([['status','is',statuses]]))

		steps = self.boxes['step'].get_selected()
		if steps:
			condition_groups.append(
			    make_condition([['step','is',steps]]))

		filters = {}
		if condition_groups:
			_project_id = self.config_page['project']['id']
			cond = make_condition([['project_id','is',[_project_id]]])
			condition_groups.append(cond)
			filters['conditions'] = make_condition(condition_groups)
		return filters


class Box_LightSetup_SeqList(sidebar_seqlist.Box_SeqList):

	def getBoxFilters(self): # kind'a redundant
		slected = self.getGuiValues()['selected']
		if slected:
			return [['seqnames', 'contains', [x['code'] for x in slected]]]
		return []