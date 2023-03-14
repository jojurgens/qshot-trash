import time
from datetime import datetime
from qshot.qt import QtGui, QtCore
from qshot.qt import qtwidgets2 as qtw

    
class StopWatch(QtCore.QObject):
    started = QtCore.Signal()
    stopped = QtCore.Signal(int) # number of seconds
    tick = QtCore.Signal(int) # same
    running = False
    update_frequency = 30 # seconds
    
    def __init__(self, parent_widget=None):
        if parent_widget:
            self.gui = StopWatchWidget(parent_widget)
        else:
            self.gui = None
        self.user = self.task = self.activity = None 
        
        # query db blabla
    
    def check_state(self):
        """
        We frequently check the db stopwatch entry for current user, in case it
        has been stopped or started from another gui
        """
        if state and not self.running:
            self.restore_state(state, start_time)
        
    def restore_state(self, state, start_time):
        """
        A running stopwatch is already registered for current user in the database. 
        The Qclock gui may have been closed, or we have multiple guis running at one
        """
        do_da_da()
        
    def start(self):
        self._start_time = datetime.now() # or db whatev
        self.started.emit()
        self.__class__.running = True
        
    def stop(self):
        seconds = (datetime.now() - self._start_time).seconds
        self.stopped.emit(seconds)
        self.__class__.running = True
            
    def _set_something(self, what, value):
        setattr(self, what, value)
        if self.gui:
            self.gui.setValue(what, value)
        
    def set_user(self, user):
        self._set_something('user', user)
        
    def set_task(self, task):
        self._set_something('task', task)
        
    def set_activity(self, activity):
        self._set_something('activity', activity)
            

class StopWatchWidget(QtGui.QWidget):
    started = QtCore.Signal()
    stopped = QtCore.Signal()
    running = False
    
    def __init__(self, parent):
        super(StopWatchWidget, self).__init__(parent)
        with qtw.HBoxLayout(self) as lay:
            self.setLayout(lay)
            
            self.butt = qtw.PushButton('Go, baby', clicked=self.toggle)
            self.taskLabel = qtw.Label('task')
            self.activityLabel = qtw.Label('activity')
            self.userLabel = qtw.Label('activity')
            self.tieValue = qtw.Label('0')
            
        self.thread = TickTock(self)
        self.tick.connect(self.gui)
            
        def toggle(self):
            self
            
        def stop(self, emit=True):
            if emit:
                self.stopped.emit()
            self.__class__.running = False
            self.thread.__class__.running = False
            
            
class TickTock(QtCore.QThread):
    tick = QtCore.Signal(int)
    tickFrequency = 10 # seconds
    running = False
    
    def run(self):
        while self.running:
            time.sleep(self.tickFrequency)
            self.tick.emit()
            
    def stop(self):
        self.__class__.running = False
            