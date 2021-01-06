import PyQt5.QtWidgets as QtWidgets

if __name__=='__main__':
	for w in dir(QtWidgets):
		widget = getattr(QtWidgets, w)
		for x in dir(widget):
			if x.startswith('set'):
				getter = x[3].lower()+x[4:]
				if hasattr(widget, getter):
					print w+'.'+getter