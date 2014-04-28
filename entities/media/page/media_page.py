import qshot.gui.pages.entity_page
import qshot.entities.media.page.media_columns

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Media'

##	__critical = loggers.register_logger(_LOGNAME+'.Page').critical
##	#_column_config = qshot.entities.media.page.media_columns.MediaColumns()
##
####	def __init__(self, *args, **kwargs):
####		self.__critical('')
####		super(Page, self).__init__(*args, **kwargs)
##
####	def build(self):
####		return self.build_old()
##
##	def load(self, data):
##		if not data:
##			self.__critical('no data; abort')
##			self.clear()
##			return
##		self.__critical('%i data entries'%len(data))
##
##		data = [d.extract() for d in data]
##		self.CONTROLLER.updateView(data, emit_layout_changed = True)