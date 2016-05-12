import qshot.gui.pages.details
import qshot.entities.project.page.ui.project_details_ui as project_details_ui

_LOGNAME = 'qshot.entities.user.page.user_details'

class Details(qshot.gui.pages.details.Details):
	page_type = 'User'
	_thumbnail_format = 'square'
	__debug = qshot.loggers.register_logger(_LOGNAME).debug

	def __init__(self, parent, gui):
		self.__debug('')
		super(Details, self).__init__(parent, project_details_ui)




if __name__=='__main__':
	qapp = QtGui.QApplication([])

	import qshot.entities.user.page.ui.user_page_ui as ui
	hidden_widget = QtGui.QWidget(None)
	project_gui = ui.Ui_Form()
	project_gui.setupUi(hidden_widget)

	gui = Details(None, project_gui)
	hidden_widget.show()
	qapp.exec_()