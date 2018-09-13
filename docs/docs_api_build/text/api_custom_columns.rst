Custom Columns
**************************

.. contents::
    :local:


Testing Setup
=========================

Set up a testing environment that uses an Sqlite database, rather than
the standard Qshot database. This is so we can create database records
and do whatever we like without messing up the real database
Note that this must be done *before* importing any qshot scripts. ::

  >>> import os
  ... os.environ['QSHOT_SQLITE'] = 'True'
  ... os.environ['RUNNING_UNITTEST'] = 'True'
  ...
  ... import _qshot_bootstrap
  ... _qshot_bootstrap.create_unittest_user()

The rest of the code is the same whether we're running with a test
database or the real thing. ::

  >>> import qshot.api as api
  ... import qshot.sql.model as m
  ... import qshot.api.properties as col
  sqlite session: 0x0000000004D85898


Creating Schema
----------------------------------------

Create a few entities for testing: ::

   >>> PROJECT = api.create_project('my_movie', status='active')
   ... SEQ = api.create_sequence('seq1', PROJECT)
   ... SHOTS = [
   ...     api.create_shot('shot1', PROJECT, SEQ),
   ...     api.create_shot('shot2', PROJECT, SEQ),
   ...     api.create_shot('shot3', PROJECT, SEQ)
   ... ]
   ...
   >>> PROJECT
   Project(name='my_movie', code='my_movie', id=1)
   >>> SHOTS
   [Shot(code='shot1', id=1), Shot(code='shot2', id=2), Shot(code='shot3', id=3)]

Create a custom column schema named ``shading_look``. If it already exists,
the existing schema is returned instead. ::

   >>> SCHEMA = api.get_custom_column_schema(link_type = 'Shot',
   ...                                       project = PROJECT,
   ...                                       code = 'shading_look',
   ...                                       datatype = 'str',
   ...                                       name = 'Shading Look',
   ...                                       create_missing = True)
   >>> SCHEMA
   ColumnSchema('my_movie/Shot/shading_look', id=1)

Setting column values (api)
----------------------------------

Once we've created a schema, it will act just like any other database column
when we use the api.

First, fetch the shots we created above. Since no custom column values have been
set yet, we just get the default value when accessing them :

  >>> shotlist = api.find('Shot', projectname='my_movie')
  >>> shotlist.fetch_custom_columns()
  >>> shotlist[0].shading_look
  u''

Set custom column values on the first two shots: ::

   >>> shotlist[0].setattr('shading_look', 'dirty')
   ... shotlist[1].setattr('shading_look', 'wet')

Make sure you call commit on any of the shot entities (doesn't matter which one),
so that your changes are saved to the database. Note that commit returns quite a
lot of data, which you normally wont need. ::

   >>> shotlist[0].commit()
   {'changed': [{'custom_column': CustomColumn('my_movie/Shot/shading_look'='dirty'),
                 'code': u'shot1',
                 'columns': {'shading_look': {'new_value': 'dirty',
                                              'old_value': None}},
                 'entity_type': 'Shot',
                 'id': 1,
                 'record': Shot(code='shot1', id=1)},
                {'custom_column': CustomColumn('my_movie/Shot/shading_look'='wet'),
                 'code': u'shot2',
                 'columns': {'shading_look': {'new_value': 'wet',
                                              'old_value': None}},
                 'entity_type': 'Shot',
                 'id': 2,
                 'record': Shot(code='shot2', id=2)}],
    'unchanged': []}

That's pretty much it. To sum it all up

 * Create a CustomColumnSchema using ``api.get_custom_column_schema()``.
 * Fetch entities from the database using ``api.find()``.
 * Set custom column values using ``Shot.setattr()``.
 * Commit the changes.


Complete Example
.........................

 Here's the above code as a single script that you can copy/paste and run: ::

   # Set up a testing environment
   import os
   os.environ['QSHOT_SQLITE'] = 'True'
   os.environ['RUNNING_UNITTEST'] = 'True'

   import _qshot_bootstrap
   _qshot_bootstrap.create_unittest_user()
   # -----------------------------------------------------------------------------

   import qshot.api as api
   import qshot.sql.model as m
   import qshot.api.properties as col

   # Create a few entities for testing
   PROJECT = api.create_project('my_movie', status='active')
   SEQ = api.create_sequence('seq1', PROJECT)
   SHOTS = [
       api.create_shot('shot1', PROJECT, SEQ),
       api.create_shot('shot2', PROJECT, SEQ),
       api.create_shot('shot3', PROJECT, SEQ)
   ]

   # Create a custom column schema named shading_look. If it already exists,
   # the existing schema is returned instead
   SCHEMA = api.get_custom_column_schema(link_type = 'Shot',
                                         project = PROJECT,
                                         code = 'shading_look',
                                         datatype = 'str',
                                         name = 'Shading Look',
                                         create_missing = True)

   # Fetch an EntityList instance using api.find()
   shotlist = api.find('Shot', projectname='my_movie')
   shotlist.fetch_custom_columns()
   shotlist[0].setattr('shading_look', 'dirty')
   shotlist[1].setattr('shading_look', 'wet')
   shotlist[0].commit()

   for s in shotlist:
   	print "%s - shading_look='%s'" % (s.code, s.shading_look)


Using SqlAlchemy
...................

This is a but more complex. If you don't know SqlAlchemy, just skip this.

Assuming that we've already created the shots and the ``shading_look`` schema... ::

   >>> col.set_data(SHOTS[0], SCHEMA, 'dirty')
   ... col.set_data(SHOTS[1], SCHEMA, 'wet')
   ...
   >>> SHOTS[0].customcolumns
   [CustomColumn('my_movie/Shot/shading_look'='dirty')]
   >>> SHOTS[1].customcolumns
   [CustomColumn('my_movie/Shot/shading_look'='wet')]
   >>> SHOTS[0].customcolumns[0].id
   1
   >>> SHOTS[0].customcolumns[0].schema
   ColumnSchema('my_movie/Shot/shading_look', id=1)
   >>> SHOTS[0].customcolumns[0].value
   u'dirty'
   >>> SHOTS[0].customcolumns[0].shot
   Shot(code='shot1', id=1)
   >>> col.set_data(SHOTS[0], SCHEMA, 'clean')
   CustomColumn('my_movie/Shot/shading_look'='clean')
   >>> SHOTS[0].customcolumns
   [CustomColumn('my_movie/Shot/shading_look'='clean')]
   >>> SHOTS[0].customcolumns[0].id
   1