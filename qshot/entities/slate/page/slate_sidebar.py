from qshot import odict
from qshot import constants as c
import qshot.api.requests as requests
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.entities.shot.page.shot_sidebar as shot_sidebar # @import_error_wtf 2019-10-10
import qshot.config.tasks as config_tasks
import qshot.loggers2 as loggers
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.entities.slate.page.slate_sidebox_slatedata as slate_sidebox_slatedata


class SideBar(shot_sidebar.SideBar):
	page_type = 'Slate'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Movie)')
	_searchTextTip = """<p>Search for slates or shots belonging to slates. (Control+F)
	<br>Type any of the following...
<ul>
  <li><b>slate_0001:</b>   Search for slates by complete name.</li>
  <li><b>slate_00*:</b>     Search for slates matching wildcard text.</li>
  <li><b>57:</b>            Search for <i>slate_0057</i>.</li>
  <li><b>50-60:</b>         Search for slates in range of numbers, eg <i>slate_00507</i> to <i>slate_0060</i>.</li>
  <li><b>q001.0_s001.0:</b> Search for slates with this shot assigned.</li>
  <li><b>q001*s005*:</b>    Search for shots matching wildcard.</li>
</ul></p>
"""


	def _boxConfig2018(self):
		self._debug2('')
		pageConf = self.config_page

		bx18 = odict()

		bx18['seqlist'] = {'boxClass': Box_SlateSeqList,
		                   'boxTitle': 'Sequences'}

		statuses = config_tasks.get_statuses('Slate', '')
		statuses = [(st.name, st.icon) for st in statuses]

		bx18['status'] = {
		    'boxClass': Box_Status,
		    'boxTitle': 'Status',
		    'objectName': self.objectName()+'/box/status',
		    'values': statuses,
		    'boxSuper': 'ListFilterBox'
		}
		bx18[c.sb_date2] = {
		    'boxClass': sidebar_datebox.SlateDateBox,
		    'boxTitle': 'Date',
		    'what': c.sb_date2,
		    'APPX': self.app18
		}
		bx18['slatedata'] = {
			'boxClass': slate_sidebox_slatedata.Box_SlateData,
			'boxTitle': "Angel's Box"
		}

		tags = requests._sidebar_get_stuff('Slate', 'tagstr', self._projectname)
		bx18['tagstr'] = {
		    'boxClass': sidebar_box2.TagFilterBox,
		    'objectName': self.objectName()+'/box/tags',
		    'values': tags,
		    'maximumHeight': 150,
		    'boxTitle': 'Tags',
		    'boxSuper': 'ListFilterBox'
		}

		boxCollapse = self.sideBarPrefs.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return bx18

	def _makeCondition(self, clauses):
		if clauses:
			return {
				'operator': 'all',
				'hello': '30e3j30-'+str(self),
				'conditions':  clauses}
		return {}

	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		conditionGroups = []
		text = filters.get('text_search', '').replace(',', ' ').replace('  ', ' ').strip()
		if text:
			if ' ' in text:
				clauses = []
				for token in text.split(' '):
					clauses.extend([['code', 'contains', token],
					                ['shotnames', 'contains', token]])
			else:
				clauses = [['code', 'contains', text],
				           ['shotnames', 'contains', text]]
			conditionGroups.append({
				'operator': 'any',
				'hello': 'd39ej30-'+str(self),
				'conditions':  clauses
			})
			del filters['text_search'], clauses, text

		# ugly seq hack: Must use names - for some reason
		sequences = self.boxes['seqlist'].getBoxFilters()
		if sequences:
			conditionGroups.append(self._makeCondition(sequences))

		# Date filters
		dates = self.boxes[c.sb_date2].getCondition()
		if dates:
			conditionGroups.append(dates)

		# Status filters
		statuses = self.boxes['status'].get_selected()
		if statuses:
			conditionGroups.append(
			    self._makeCondition([['status','is',statuses]]))

		# Tag filters
		for tagBox in ('tagstr', 'slatedata'):
			if self.boxes[tagBox].hasFilters():
				cond = self.boxes[tagBox].getCondition()
				if cond['conditions'][0]=='focal_length':
					value = map(int, cond['conditions'][2])
					cond['conditions'][2] = value
				elif cond['conditions'][0]=='moco':
					value = [{'Yes': True, 'No': False}[cond['conditions'][2][0]]]
					cond['conditions'][2] = value
				conditionGroups.append(cond)

		# Final filters
		filters = {}
		if conditionGroups:
			_project_id = self.config_page['project']['id']
			cond = self._makeCondition([['project_id','is',[_project_id]]])
			conditionGroups.append(cond)
			filters['conditions'] = self._makeCondition(conditionGroups)
		return filters


class Box_SlateSeqList(sidebar_seqlist.Box_SeqList):
	def getBoxFilters(self): # kind'a redundant
		slected = self.getGuiValues()['selected']
		if slected:
			return [['seqnames', 'contains', [x['code'] for x in slected]]]
		return []

class Box_Status(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Status')

	def get_selected(self):
		statuses = self.listWidget.selectedItems()
		statuses = [config_tasks.STATUSES.get(x.text()) for x in statuses]
		statuses = [x.code for x in statuses]
		return statuses

class Box_Lens(sidebar_box2.ListFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Layer')

	def get_selected(self):
		slected = self.listWidget.selectedItems()
		return  [x.text() for x in slected]


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )
