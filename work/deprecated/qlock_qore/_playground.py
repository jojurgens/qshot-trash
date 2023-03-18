


class App(object):
	def __init__(self, window):
		window.foo.connect(self.bar)

	def bar(self):
		pass

	def foo_barf(self):
		pass


class Window(QtGui.QMainWindow):
	foo = QtCore.Signal()
	def __init__(self):
		super(Window, self).__init__()
		button1 = QtGui.QPushButton()
		button1.clicked.connet(self.foo)

		button2 = MyButton()

class MyButton(QtGui.QPushButton):
	def __init__(self):
		super(MyButton, self).__init__()
		self.clicked.connect(self.onClick)
	def onClick(self):
		app = qshot.get_app(self)
		app.foo_barf()



class App(object):
	def __init__(self, window):
		self.children = []
		self.props = {'value': 'foo'}

	def comnect(self, child):
		self.children.append(child)

	def props_changed(self):
		for child in self.children:
			if hasattr(child, 'props_changed'):
				child.props_changed(self.props)

	def set_value(self, value):
		self.props['value'] = value
		self.props_changed()


class Child(QtGui.QLabel):
	def __init__(self):
		app = qshot.get_app(self)
		app.connect(self)
		self.setText('')

	def props_changed(self, props):
		self.setText(props['value'])


