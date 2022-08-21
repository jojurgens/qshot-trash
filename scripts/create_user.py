from __future__ import print_function

import os, sys
import pprint
from qshot.qsix import raw_input

try:
	sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
	import qshot
except ImportError:
	sys.path.pop(0)
	sys.path.insert(0, os.path.dirname(os.getcwd()))

##print('SCRIPTS/CREATE_USER.py')
##print(sys.argv)
from  qshot.api.user import create_user, _commit_user

# qshot create_user --firstname bobby --lastname bang --email bobby.bang@qvisten.no --description "Junior animator and CEO" --fm 123
if __name__ == '__main__':
	if 'gui' in sys.argv:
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

		args = sys.argv[1:]
		if len(args)==1 and args[0] in ('-h', '-help', '--help'):
			args = ['--', '--help']
		elif '--commit' not in args:
			args.extend(['--commit', '0'])
		record = fire.Fire(create_user, args)

		print('-'*100)
		print('Creating user...')
		printdata = record.extract()
		printdata.pop('_HASH', '')
		pprint.pprint(printdata)
		print('-'*100)

		raw_input('\nPress Enter to save to database, or close this window...\n')

		_commit_user(record)
