import qshot.gui.pages.entity_grid as grid
import qshot._config as CONFIG
import qshot.api.find as api_find
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

class Grid(grid.Grid):
    __debug = loggers.register_logger(_LOGNAME+'.Grid').debug
    __info = loggers.register_logger(_LOGNAME+'.Grid').info
    __critical = loggers.register_logger(_LOGNAME+'.Grid').critical
    __signal = loggers.register_logger(_LOGNAME+'.Grid.signals').warn
    __error = loggers.register_logger(_LOGNAME+'.Grid').error

    def GET_FUCKSHIT(self, filters, joinedload=None, limit=CONFIG.TASK_TOTAL,
                     caller='', reader_call_balooba=''):
        import qshot.entities.hakketasks.page.hakketasks_read as read
        reload(read)
        return read.read()

    def add_view(self):
        super(Grid, self).add_view()
        self.CONTROLLER.setGroupingNEW('link')#not gonna fix this bug
