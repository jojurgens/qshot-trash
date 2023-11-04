# -*- coding: utf-8-*-

"""
SqLite QuickStart
-----------------------------
To get started with Qshot right away, without setting up any database - or even
reading the rest of this explanation, run the following command:

    python manage.py -sqlite -create_default_user -run

This creates an in-memory database that is lost the moment you quit Qshot. To save the database any andy changes made to it, pass `-sqlite_file <path to db file>` instead of just `-sqlite`

    python manage.py -sqlite_file /stuff/QSHOT.db  -create_default_user -run

From then on, start Qshot by calling

    python manage.py -run -sqlite_file /stuff/QSHOT.db


Setting up the database
-----------------------------
Install MariaDb or MySql (MariaDb preferred).
Create the actual database by command line or an SQL editor. Once it  is ready, you need to call manage.py in order to create all the Qshot database tables.

      manage.py -createdb

But first, you need to tell QShot where the database is. This can be done in several ways:

Passing database url as a **command line argument**:

    python manage.py -createdb -database mysql://root:a@localhost:3306/qshot
    python manage.py -run -database mysql://root:a@localhost:3306/qshot

Using an **environment variable**:

    $set QSHOT_MYSQL_URL=mysql://root:a@localhost:3306/qshot
    python manage.py -createdb
    python manage.py -run

Using a **credentials file**:

Create a file that contains the following...

	DATABASE_SETTINGS = {
		'hostname': '1.2.3.4',
		'user': 'user',
		'password': 'pzzwrd',
		'port': 3306,
		'db_name': 'qshot4
	}
Then point to this file with an environment variable...

    $set QSHOT_CREDENTIALS_FILE=/foo/mega_secret_password_hide_in_a_safe_place.py
    python manage.py -createdb

or by passing `-credentials`

    python manage.py -createdb -create_default_user -create_project "My First Movie!" -create_demo_project -credentials C:\qvisten_pipeline\mega_secret_password_hide_in_a_safe_place.py
	python manage.py -credentials C:\qvisten_pipeline\mega_secret_password_hide_in_a_safe_place.py -run


BLA BL AB :AB ALA:L
-------
You can use `manage.py` to create a default user, and - optionally - a demo project:

    python manage.py -create_default_user -create_project "My First Movie!" -create_demo_project

Creating a credentials file
The above does the following:

* Creates the database tables
* Creates an empty project
* Creates the default Qshot user+
* Starts the gui
"""
#  -create_default_user -create_demo_project

import os, sys
import argparse
import qshot.startup

##import time
##tm = time.time()
##import qshot
##import qshot.core
##import qshot.startup
##print('Imported main banana: {0:.2f}'.format(time.time()-tm))
##print(qshot.startup)

from qshot.qsix import unicode

parser = argparse.ArgumentParser()

if __name__=='__main__':
	gr = parser.add_argument_group('Database')

	gr.add_argument(
		'-createdb',
		action = 'store_true',
		help = ("Create all database tables. An empty database must"
				" be created manually first in MySQL. If this has"
				" already been run and the database tables exist,"
				" any NEW table will be added, whereas new columns"
				" on existing tables must be added manually")
	)

	#gr.add_argument('-add_default_data',
	#				action = 'store_true')

	gr.add_argument('-database',
					default = '',
					help = ("Specify database url - eg mysql://user:password@server:3306/databasename"))

	gr.add_argument('-credentials',
					default = '',
					help = ("Path to Python script containing the database credentials."))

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
		#args.add_default_data = True
		args.create_default_user = True

	#if args.add_default_data: # not tested!
	#	from qshot.api import execute_query
	#	execute_query("INSERT INTO Config (`code`, `value`, `datatype`, `retired`)"
	#				  " VALUES ('project_statuses', 'Pitch,Active,On Hold,Done,Cleanup,Ready to Archive,Archive,Test', 'list', '0')")
	#	execute_query("INSERT INTO Config (`code`, `value`, `datatype`, `retired`)"
	#				  " VALUES ('project_types', 'Commercial,Design,Feature Film,Illustration,Misc,Music Video,Short Film,Promotion,Reversioning,Stills,Tv Series,Web/App', 'list', '0')")
	#	execute_query("INSERT INTO Config (`code`, `value`, `datatype`, `retired`)"
	#				  " VALUES ('asset_types', 'Char,Prop,Set', 'list', '0')")
	#	execute_query("INSERT INTO Config (`code`, `value`, `datatype`, `retired`)"
	#				  " VALUES ('project_techniques', '3d,2d Digital,2d hand Drawn,Editorial,Misc,Stop Motion', 'list', '0')")

	if args.create_default_user:
		qshot.startup.create_default_user()

	project = None
	if args.create_demo_project:
		project = qshot.startup.create_demo_project()

	if args.create_project:
		project = qshot.startup.create_empty_project(args.create_project)

	if args.run:
		from qshot.qt.QtGui import QApplication
		qapp = QApplication([])
		import qshot.gui.manage

		if args.create_project or args.create_demo_project:
			page = 'Overview'
		else:
			page = 'Asset'

		projectname = project.code if project else ''
		app, gui = qshot.gui.manage.launch(page=page, projectname=projectname)
		qapp.exec_()




if __name__ == '__main__':
	from qshot.api.project import create
	create.create_project('skdsk', playitems=[333])
	create.create_project('skdsk', playitems=[333])
