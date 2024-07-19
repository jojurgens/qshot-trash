"""
usage: main.py [-h] [-project PROJECT] [-page PAGE] [-entity ENTITY]
               [-style {dark,light}] [-qt {pyqt4,pyqt5,pyside,pyside2}]
               [-database DATABASE] [-testdb] [-postgres] [-sqlite]
               [-sqlite_file SQLITE_FILE] [-create_demo_project]
               [-create_project CREATE_PROJECT] [-log_broadcast] [-log_prints]
               [-log_to_stdout] [-logwindow]
               [-loglevel {NAG2,NAG,DEBUG,INFO,WARN}] [-logfile LOGFILE]
               [-print_imports] [-coverage] [-instances INSTANCES] [-mac]
               [-linux]

options:
  -h, --help            show this help message and exit
  -project PROJECT
  -page PAGE
  -entity ENTITY

QShot Gui:
  -style {dark,light}   Gui only. What Qt style to use.
  -qt {pyqt4,pyqt5,pyside,pyside2}
                        Gui only, Choose which Qt wrapper to use. Qshot will
                        select PySide2 automatically when running in Maya,
                        Nuke, Rv, etc. If PyQt4 can't be found, it will fall
                        back to PySide2, then PyQt5

Database:
  -database DATABASE    Specify database url - eg
                        mysql://user:password@server:3306/databasename
  -testdb               Use the standard test database - currently qshot4_dev
  -postgres             Testing schmesting
  -sqlite               Run Qshot with Sqlite. By default, this uses an in-
                        memory database, unless -sqlite_file is passed as
                        well.
  -sqlite_file SQLITE_FILE
                        Path to an Sqlite file to use when -sqlite is passed
                        as well.' If '.', use default db file in Qshot root
                        folder.'' If file does not exist, it will be created
                        and the schema will be initialized.

Project Setup:
  -create_demo_project
  -create_project CREATE_PROJECT
                        Create an empty project with given name

Logging:
  -log_broadcast        Emit log statements over TCP/IP
  -log_prints           Print log statements
  -log_to_stdout        Redirect prints to logging
  -logwindow
  -loglevel {NAG2,NAG,DEBUG,INFO,WARN}
  -logfile LOGFILE      Path to logfile. Automatically generated when this
                        isn't specified
  -print_imports
  -coverage             Run with Coverage. Output is saved to main Qshot
                        folder unless -coverage_path is given. Note that this
                        must be implemented manually in each script that wants
                        to use Coverage.
  -instances INSTANCES  Launch n number of Qshot windows simultaneously
  -mac                  Pretend that Qshot is running on Mac, even when it's not
  -linux                Pretend that Qshot is running on Linux, even when it's not
"""
# pyright: reportGeneralTypeIssues=false

from __future__ import absolute_import
import os, sys

LOG_TO_FILE = '' #r"C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\logs\qshot-dev.log"


if __name__=='__main__':
	def _showSplashScreen():
		import _qshot_bootstrap
		from _init_qt import show_qshot_splashscreen
		qapp, splashScreen = show_qshot_splashscreen(applyStyle=_qshot_bootstrap.GUI_STYLE)
		return qapp, splashScreen

	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	# Various args that should be passed on commandline to decide logging setup etc.
	# Ususally QShot will be started from qshot_main.pyw, in which case this isn't hit,
	# so leave it on by default
	sys.argv.extend([
		'-log_broadcast',
		# '-testdb',
		'-log_prints',
		#'-log_to_stdout',
		'-loglevel', 'DEBUG',
		'-logwindow'
	])

	# _qshot_bootstrap must be imported AFTER modding sys.argv,
	# since logging is set up on first import:
	import _qshot_bootstrap

	args = _qshot_bootstrap.global_argparse().parse_known_args()[0]
	if args.logfile:
		_LOGFILE = args.logfile
	if LOG_TO_FILE:
		sys.argv.append('-log_prints')

	# Init QApplication and show splashscreen
	_QAPP, _SPLASHSCREEN = _showSplashScreen()
else:
	_QAPP, _SPLASHSCREEN = None, None

import qshot
from _qshot_bootstrap import MAC, FAKE_MAC

if MAC or FAKE_MAC:
	qshot.REST = True
	qshot.REST_NO_SQLA = True

if __name__=='__main__':
	if LOG_TO_FILE:
		# FIXME: Test if this still works! Should just be a sys.argv, I guess
		from _qshot_bootstrap import setup_logging_output
		setup_logging_output(logfile=LOG_TO_FILE)

	from qshot.gui.manage import launch
	app, gui = launch(None, _SPLASHSCREEN)
	sys.exit(_QAPP.exec_())

# -sqlite_file . -log_to_stdout  -loglevel DEBUG  -create_demo_project

# The gui can be started with sqlite as data source, and optionally with a
# default project already created. The Sqlite database will be an in-memory
# database unless path to ``sqlite_file`` is given (use . for the Qshot root folder).

# -sqlite -sqlite_file . -create_demo_project
# -sqlite -sqlite_file C:\qvisten_pipeline\QSHOT.db -create_demo_project

# Override which database to connect to by providing a different MySQL url
# -database mysql://qshot_user:password@10.1.0.42:3306/qshot5_dev
# -database mysql://root:a@localhost:3306/qshot4 -log_prints -loglevel DEBUG

# Use the test database (currently qshot4_dev)
# -testdb

# run with logging enabled, broadcast log and show LogWindow
# -log_broadcast -loglevel DEBUG -logwindow -print_imports

# -log_prints -loglevel DEBUG
