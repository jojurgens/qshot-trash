import time
import qshot.sql.helpers as sqh
import qshot.gui.pages.entity_grid

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOAD_LOGGING = False


class PageGrid(qshot.gui.pages.entity_grid.PageGrid):
	__debug = register_logger(_LOGNAME+'.PageGrid').debug

	def _afterLoad(self, entitylist, *args, **kwargs):  # this should be some kind of hook!
		import qshot.entities.candidate.form.candidate_form_scratch as scratch
		reload(scratch)
		entitylist = scratch.afterLoad(entitylist)
		super(Grid, self)._afterLoad(entitylist, *args, **kwargs)
##		self.__debug('')
##		result = super(Grid, self).
##		import qshot.entities.candidate.form.candidate_form_scratch as scratch
##		reload(scratch)
##		return scratch.FIND(self, filters)