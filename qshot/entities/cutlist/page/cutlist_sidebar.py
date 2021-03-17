# -*- coding: utf-8 -
import datetime as dt
import qshot.loggers2 as loggers
_LOGNAME = loggers.getLogName(__file__)

import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2

class SideBar(sidebar.SideBar):
	page_type = 'VaginaMonokkel' # do we need this?
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(PlayItem)')

	def _boxConfig2018(self):
		bx18 = qshot.odict()

		bx18[c.sbrev_playlists] = {'boxClass': Box_PlayLists,
		                           'boxTitle': 'PlayLists'}

		#statuses = config_tasks.get_statuses('Version', self.config_page['projectname'])
		#statuses = [(st.name, st.icon) for st in statuses]
		#self._boxConfig2018
		#bx18[c.sbrev_status] = {
		#    'boxClass': StatusBox,
		#    'boxCode': c.sbrev_status,
		#    'boxTitle': 'Status',
		#    'values': statuses,
		#    'boxSuper': 'ListFilterBox'
		#}
		self.setBoxDefaults(bx18)
		return bx18

	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		listWidget = self.boxes[c.sbrev_playlists].content
		isinstance(listWidget, PlayListWidget)
		playlist_ids = [x['id'] for x in listWidget.selectedEntities()]

		if playlist_ids:
			filters['conditions'] = self.makeCondition([['cutlist_id', 'is', playlist_ids]])
		else:
			return {}
		return filters

	def makeCondition(self, clauses):
		if clauses:
			return {
		        'operator': 'all',
		        'hello': '2fo22-'+str(self),
		        'conditions':  clauses}
		return {}


class StatusBox(sidebar_box2.ListFilterBox):

	def buildBox(self):
		super(StatusBox, self).buildBox()
		self.hidePurgedCheckbox = QtGui.QCheckBox('Hide purge/omit')
		self.mainLayout.addWidget(self.hidePurgedCheckbox)
		self.hidePurgedCheckbox.clicked.connect(
		    lambda *x: self.signal_box_changed_2015.emit())

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		statuses = [config_tasks.STATUSES.get(x.text()).code \
			        for x in self.listWidget.selectedItems()]
		if statuses:
			#23796 OMT OMIT
			for i, st in enumerate(statuses):
				if st == 'Omit':
					statuses[i] = 'omt'
			if statuses:
				return ['status','is', statuses]
			elif not statuses and hasattr(self, 'hidePurgedCheckbox')\
			   and self.hidePurgedCheckbox.isChecked():
				return ['status','is_not', ['purge','purged']]

	def saveBoxSettings(self, caller=''): # version.Status
		settings = {'hide_purged': self.hidePurgedCheckbox.isChecked()}
		super(StatusBox, self).saveBoxSettings(caller='StatusBox.saveBoxSettings',
		                                       settings=settings)
	@qshot.swallow
	def applyBoxSettings(self): # version.Status
		super(StatusBox, self).applyBoxSettings()
		qshot.RAISE_HELL('applyBoxSettings')
		settings = self.boxSettings()
		if 'hide_purged' in settings:
			qth.setValue(self.hidePurgedCheckbox, settings['hide_purged'], True)


class PlayListWidget(sidebar_seqlist.SeqListWidget):
	sidebar_seqlist.SeqListWidget.fetchEntities # ide shortcut

	def fetchEntities(self, *swallow, **discard):
		import qshot.api as api
		self.data = api._gui_find('Cutlist',
		                          project_id = self.config_page['project']['id'],
		                          order_by = 'edl_date',
		                          map_entity = False)
		self.data.execute()
		self.data._raw.reverse()
		return self.data

	def displayText(self, ent):
		try:
			return '{2}: {0} ({1})'.format(ent.get('name', ent['code']),
			                               ent['edl_date'].strftime('%b %d, %Y'),
			                               ent['entity_type'])
		except:
			return ent.get('name', ent['code'])


class Box_PlayLists(sidebar_seqlist.Box_SeqList):
	listWidgetClass = PlayListWidget