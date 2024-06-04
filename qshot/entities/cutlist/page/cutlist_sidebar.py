# -*- coding: utf-8 -
import datetime as dt
from qshot import loggers

import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
if 'dev' in __file__.lower():
	import qshot.gui.sidebar.sidebar_seqlist2 as sidebar_seqlist
else:
	import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist

class SideBar(sidebar.SideBar):
	page_type = 'VaginaMonokkel' # do we need this?
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(PlayItem)')

	def _boxConfig2018(self):
		bx18 = qshot.odict()

		bx18[c.sbrev_playlists] = {
			'boxClass': Box_PlayLists,
			'boxTitle': 'PlayLists'
		}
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