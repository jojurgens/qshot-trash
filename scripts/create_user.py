import os, sys
try:
	sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
	import qshot
except ImportError:
	sys.path.pop(0)
	sys.path.insert(0, os.path.dirname(os.getcwd()))

from  qshot.api.user import create_user


if __name__ == '__main__':
	if 'gui' in sys.argv or '-gui' in sys.argv or '--gui' in sys.argv:
		from qshot.qt import QtGui
		from qshot.gui import create_entities

		app = QtGui.QApplication([])
		widget = create_entities.DialogWrapper(None, None, 'User', project='kutoppen2')
		widget.show()
		sys.exit(app.exec_())
	else:
		try:
			import fire
		except:
			os.system('pip install fire')
			import fire		
		##create_user('Billy', 'Bang', shortname='billy', email='billy.bang@qvisten.no', commit=False)
		print('-'*100)
		fire.Fire(create_user)
