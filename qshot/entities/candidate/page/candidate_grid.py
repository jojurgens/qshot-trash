import time
import qshot.sql.helpers as sqh
import qshot.gui.pages.entity_grid

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOAD_LOGGING = False


class PageGrid(qshot.gui.pages.entity_grid.PageGrid):
	__debug = register_logger(_LOGNAME+'.PageGrid').debug

	def GET_FUCKSHIT(self, filters, load_id=None, limit='NOT IMPLEMENTED'):
		self.__debug('')
		import qshot.entities.candidate.form.candidate_form_scratch as scratch
		reload(scratch)
		return scratch.FIND(self, filters)