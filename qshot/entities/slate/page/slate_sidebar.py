from qshot import odict
from qshot import constants as c
import qshot.api.requests as requests
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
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
		if 'dev' in __file__.lower():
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

##		import qshot.api.requests as requests
##		values = requests._sidebar_get_stuff('Slate', 'moco', self._projectname)
##		bx18['moco'] = {
##		    'boxClass': sidebar_box2.TagFilterBox,
##		    'objectName': self.objectName()+'/box/moco',
##			'showNadaBox': False,
##			'values': ('Yes', 'No'),
##		    'boxHeight': 20,
##		    'boxTitle': 'Moco',
##		    'boxSuper': 'ListFilterBox'
##		}
##
##		bx18['focal_length'] = {
##		    'boxClass': sidebar_box2.TagFilterBox,
##			'showNadaBox': False,
##		    'objectName': self.objectName()+'/box/focal_length',
##		    'values': map(str, [14, 18, 20, 24, 28, 35, 45, 50, 55, 85, 105, 135]),
##		    'boxHeight': 50,
##		    'boxTitle': 'focal_length',
##		    'boxSuper': 'ListFilterBox'
##		}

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
		text = filters.get('text_search')
		if text:
			text = text.replace(',', ' ')
			if ' ' in text:
				predicates = []
				for token in text.split(' '):
					if token:
						predicate = self._textSearchCondition(token)
						assert predicate
						predicates.append(predicate)
				if len(predicates)==1:
					conditionGroups.append(self._makeCondition(predicates))
				elif predicates:
					conditionGroups.append({
						'operator': 'any',
						'hello': 'dqwed2df',
						'conditions': predicates})
			else:
				cond = self._textSearchCondition(text)
				if cond:
					conditionGroups.append(cond)
			del filters['text_search']

		# ugly seq hack: Must use names - for some reason
		sequences = self.boxes['seqlist'].getBoxFilters()
		if sequences:
			conditionGroups.append(self._makeCondition(sequences))

		statuses = self.boxes['status'].get_selected()
		if statuses:
			conditionGroups.append(
			    self._makeCondition([['status','is',statuses]]))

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

		filters = {}
		if conditionGroups:
			_project_id = self.config_page['project']['id']
			cond = self._makeCondition([['project_id','is',[_project_id]]])
			conditionGroups.append(cond)
			filters['conditions'] = self._makeCondition(conditionGroups)
		return filters

	def _textSearchCondition(self, text):
		chars = list('1234568900.-*')
		if all([x in chars for x in text]) and '*' in text:
			singleclause = ['code', 'contains', text]
		elif all([x in chars for x in text]) and '-' in text:
			start, end = text.split('-')
			slateRange = range(int(start), int(end)+1)
			names = ['slate_%04d' % i for i in slateRange]
			singleclause = ['code', 'contains', names]
		elif all([x in chars for x in text]):
			if '.' in text:
				x = text.split('.')
				singleclause = ['code', 'is',
						  'slate_%s.%s' % (x[0].zfill(4), x[1])]
			else:
				singleclause = ['code', 'is', 'slate_%s' % x[0].zfill(4)]

		elif text.startswith('slate_'):
			if '*' in text:
				singleclause = ['code', 'contains', text]
			else:
				singleclause = ['code', 'is', text]
		elif text.startswith('q') or text.startswith('s'):
			singleclause = ['shotnames', 'contains', text]
		else:
			singleclause = None

		if singleclause:
			if isinstance(singleclause[2], basestring):
				singleclause[2] = singleclause[2].replace('*', '%')
			return singleclause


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
