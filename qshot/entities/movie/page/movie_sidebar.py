from qshot.entities.shot.page.shot_sidebar import *
import qshot.config_tasks as cnf_tasks

import qshot.config as CONFIG
_LOGNAME = qshot.loggers.get_logname(__file__)

# Shot
class SideBar(SideBar):
	page_type = 'Movie'

	__debug = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = qshot.loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = qshot.loggers.register_logger(_LOGNAME+'SideBar.signals').warn


	def add_items(self, seqlist_height=120):
		self.__debug2('')

		self._settings = self.get_saved_settings()

		from qshot.lib.dicts import odict
		self.boxes = odict()

		self.boxes.seqlist = ('seqlist', 'Sequence')
		self._add_box('seqlist', 'Sequence')