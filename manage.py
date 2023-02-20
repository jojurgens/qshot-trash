# -*- coding: utf-8-*-

"""
To get started with Qshot right away, without setting up any database - or even
reading the rest of this explanation, run the following command:

    python manage.py -createdb -sqlite -sqlite_file ./qshot.db -create_default_user -create_demo_project -run

Examples: ::

   python manage.py -createdb
   python manage.py -create_default_user -create_project "My First Movie!"

* Creates the database tables
* Creates an empty project
* Creates the default Qshot user

Set the database config in qshot.sql.database, or pass a custom MySQL url ::

   python manage.py -database mysql://root:a@localhost:3306/qshit -createdb

You can also create an SqLite database for testing

   python manage.py -createdb -sqlite

If -sqlite_file is provided, he database will be persisted to disk.
Otherwise, it only exists in memory, and all changes are lost the moment you
close Qshot. ::

    python manage.py -run -sqlite_file /stuff/QSHOT.db
    python manage.py -run -sqlite_file ./qshot.db
    python manage.py -run -sqlite_file .
"""

import os, sys
import argparse
import qshot.startup
from qshot.qsix import unicode

parser = argparse.ArgumentParser()

if __name__=='__main__':
	gr = parser.add_argument_group('Database')

	gr.add_argument('-createdb',
					action = 'store_true',
					help = ("Create all database tables. An empty database must"
							" be created manually first in MySQL. If this has"
							" already been run and the database tables exist,"
							" any NEW table will be added, whereas new columns"
							" on existing tables must be added manually"))

	gr.add_argument('-add_default_data',
					action = 'store_true')

	gr.add_argument('-database',
					default = '',
					help = ("Specify database url - eg mysql://user:password@server:3306/databasename"))

	gr.add_argument('-testdb', action='store_true',
					help = "Use the standard test database - currently qshot4_dev")

	gr.add_argument('-sqlite',
					action = 'store_true',
					help = ("Run Qshot with Sqlite. By default, this uses an "
							"in-memory database, unless -sqlite_file is passed as well."))

	gr.add_argument('-sqlite_file',
				default = '',
				help = ("Path to an Sqlite file to use when -sqlite is passed as well.'"
						" If '.', use default db file in Qshot root folder.'"
						"' If file does not exist, it will be created and the schema will be initialized."))

	gr = parser.add_argument_group('Project Setup')
	gr.add_argument('-create_demo_project',
					action = 'store_true')

	gr.add_argument('-create_default_user',
					action = 'store_true')

	gr.add_argument('-create_project', type=unicode, default='',
					help='Create an empty project with given name')

	gr.add_argument('-run',
					action = 'store_true',
					help='Launch Qt Gui')

	args = parser.parse_args()

	# --------------------------------------------------------------------------

	if args.createdb:
		from qshot.sql.util import create_db
		create_db.init()

	if args.add_default_data: # not tested!
		from qshot.api import execute_query
		execute_query("INSERT INTO Config (`code`, `value`, `datatype`, `retired`)"
					  " VALUES ('project_statuses', 'Pitch,Active,On Hold,Done,Cleanup,Ready to Archive,Archive,Test', 'list', '0')")
		execute_query("INSERT INTO Config (`code`, `value`, `datatype`, `retired`)"
					  " VALUES ('project_types', 'Commercial,Design,Feature Film,Illustration,Misc,Music Video,Short Film,Promotion,Reversioning,Stills,Tv Series,Web/App', 'list', '0')")
		execute_query("INSERT INTO Config (`code`, `value`, `datatype`, `retired`)"
					  " VALUES ('asset_types', 'Char,Prop,Set', 'list', '0')")
		execute_query("INSERT INTO Config (`code`, `value`, `datatype`, `retired`)"
					  " VALUES ('project_techniques', '3d,2d Digital,2d hand Drawn,Editorial,Misc,Stop Motion', 'list', '0')")

	if args.create_default_user:
		qshot.startup.create_default_user(os.getenv('USERNAME', os.getenv('USER')))

	if args.create_demo_project:
		qshot.startup.create_demo_project()

	if args.create_project:
		qshot.startup.create_empty_project(args.create_project)

	if args.run:
		from qshot.qt.QtGui import QApplication
		qapp = QApplication([])
		import qshot.gui.manage
		app, gui = qshot.gui.manage.launch()
		qapp.exec_()