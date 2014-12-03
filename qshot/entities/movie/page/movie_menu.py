from qshot.entities.shot.page.shot_menu import *


class ViewContextMenu(ViewContextMenu):
	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn