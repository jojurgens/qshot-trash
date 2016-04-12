# -*- coding: utf-8 -*-

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

import qshot.gui.pages.sidebar as sidebar

class SideBar(sidebar.SideBar):
	page_type = 'Playlist'
	__debug = loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = (loggers.register_logger(_LOGNAME+'.SideBar').info \
	            if loggers.annoying_logging['SideBar'] else lambda *x: x)
	__critical = loggers.register_logger(_LOGNAME+'SideBar').critical

	def add_items(self):
		self.boxes['playlist'] = PlayListBox(self, 'playlist',
		                                 objectName = self._WIDGETNAMEX+'/box/playlist',
		                                 values = ['a','b','c'],
		                                 height = 130)
		self.accordions['playlist'] = self.accordion_widget.addItem(
		    'playlist', 'PlayLists', self.boxes['playlist'], False)

		self.boxes['playlist'].load([{'code': 'a', 'name': 'A', 'id': 1},
		                             {'code': 'b', 'name': 'B', 'id': 2},
		                             {'code': 'c', 'name': 'C', 'id': 3},
		                             {'code': 'e', 'name': 'E', 'id': 3}])


	def get_filters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.pop('custom_search_filter', None):
			return filters

		def make_condition(clauses):
			if clauses:
				return {
				    'operator': 'all',
				    'hello': '2fo22-'+str(self),
				    'conditions':  clauses}
			return {}

		playlist_ids = [x['id'] for x in
		                self.boxes['playlist'].listWidget.selectedShitBang()]
		_project_id = self.config_page['project']['id']
		if playlist_ids:
			filters['conditions'] = make_condition([
			    ['project_id','is',[_project_id]],
			    ['playlist_id', 'is', playlist_ids]])
			filters['HACK-playlist_id'] = playlist_ids[0]
		else:
			return []
		return filters

	def _emit_filters_changed(self, *x, **xx):
		self.__debug('')
		self.set_accordion_clearButton()
		self.sidebar_filters_changed.emit()


class PlayListBox(sidebar.FilterBox):
	pass

if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'knutsen',
	                        'project': {'code':'knutsen','id':409},
	                        'name':'knutsen',
	                        'page_type':'Playlist'},
	              )