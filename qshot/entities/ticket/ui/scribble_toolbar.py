from qshot.qt import QtGui, QtCore
from qshot.qt.launch import launch
from qshot.entities.note.ui import scribble_toolbar_ui


class ToolBar(QtGui.QWidget):
	colors = [
		    ('black',  (0, 0, 0), 'red'),
		    ('white',  (255, 255, 255), 'red'),
		    ('red',    (255, 0, 0), 'yellow'),
		    ('yellow', (255, 255, 0), 'red'),
		    ('green',  (0, 255, 0), 'red'),
		    ('lightBlue', (85, 255, 255), 'red'),
		    ('blue',   (0, 0, 255), 'red')
	]
	def __init__(self, parent):
		super(ToolBar, self).__init__(parent)
		#form = QtGui.QWidget()
		#self.setCentralWidget(form)
		self.gui = scribble_toolbar_ui.Ui_Form()
		self.gui.setupUi(self)
		
		for name, color, border in self.colors:
			butt = self.gui.__dict__[name]
			butt.clicked[bool].connect(lambda x, n=name: self.onChecked(n))
		self.onChecked('blue')
			
	def onChecked(self, which):
		for name, color, border in self.colors:
			butt = self.gui.__dict__[name]
			if name==which:
				css = ('background-color: rgb(%i, %i, %i); '
				       'border: 1px solid %s;')\
				    % (color[0],color[1],color[2], border)
			else:
				css = ('background-color: rgb(%i, %i, %i)'\
				       % (color[0],color[1],color[2]))
				
			print css
			butt.setStyleSheet(css)
		
		
if __name__=='__main__':
	launch(gaga, dark=True)
	