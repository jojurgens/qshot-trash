Custom Columns
**************************

2018-12-16

.. Warning::
 Read the page on :ref:`my-reference-label`, or you may DESTROY Qshot.

.. contents::
 :local:

Creating Schema
----------------------------------------

Create a few entities for testing: ::

  >>> import _qshot_bootstrap
  ... _qshot_bootstrap.setup_test_environment()
  ...
  ... import qshot.api as api
  ... import qshot.api.properties as col
  ...
  >>> PROJECT = api.create_project('my_movie', status='active')
  ... SEQ = api.create_sequence('seq1', PROJECT)
  ... SHOTS = [
  ...     api.create_shot('shot1', PROJECT, SEQ),
  ...     api.create_shot('shot2', PROJECT, SEQ),
  ...     api.create_shot('shot3', PROJECT, SEQ)
  ... ]
  >>> PROJECT
  Project(name='my_movie', code='my_movie', id=2)
  >>> SHOTS
  [Shot(code='shot1', id=4), Shot(code='shot2', id=5), Shot(code='shot3', id=6)]

Create a custom column schema named *shading_look*. If it already exists,
the existing schema is returned instead. The default value is 'default_look',
which will be used on all entities that don't have an actual entry for this. ::

  >>> SCHEMA = api.get_custom_column_schema(link_type = 'Shot',
  ...                                       project = PROJECT,
  ...                                       code = 'shading_look',
  ...                                       datatype = 'str',
  ...                                       name = 'Shading Look',
  ...                                       default_value = 'default_look',
  ...                                       create_missing = True)
  >>> SCHEMA
  <CachedEntity (ColumnSchema/my_movie/Shot/shading_look/1) at 0x6213da0>


Setting column values (api)
----------------------------------

Once we've created a schema, it will act just like any other database column
when we use the api.

First, fetch the shots we created above. Since no custom column values have been
set yet, we just get the default value when accessing them :

  >>> shotlist = api.find('Shot', projectname='my_movie')
  >>> shotlist[0].shading_look
  u'default_look'

Set custom column values on the first two shots. ::

  >>> shotlist[0].setattr('shading_look', 'dirty')
  >>> shotlist[1].setattr('shading_look', 'wet')

Make sure you call commit on any of the shot entities (doesn't matter which one),
so that your changes are saved to the database. ``commit`` returns quite a
lot of data, which you normally wont need. ::

  >>> shotlist[0].commit()
  {'changed': [{'code': u'shot1',
                'columns': {'shading_look': {'new_value': 'dirty',
                                             'old_value': None}},
                'custom_column': CustomColumn('my_movie/Shot/shading_look'='dirty'),
                'entity_type': 'Shot',
                'id': 1,
                'record': Shot(code='shot1', id=1)},
               {'code': u'shot2',
                'columns': {'shading_look': {'new_value': 'wet',
                                             'old_value': None}},
                'custom_column': CustomColumn('my_movie/Shot/shading_look'='wet'),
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
----------------------------------

 Here's the above code as a single script: ::

  import _qshot_bootstrap
  _qshot_bootstrap.setup_test_environment()

  import qshot.api as api
  import qshot.sql.model as m
  import qshot.api.properties as custcol

  # Create a few entities for testing
  PROJECT = api.create_project('my_movie', status='active')
  SEQ = api.create_sequence('seq1', PROJECT)
  SHOTS = [
      api.create_shot('shot1', PROJECT, SEQ),
      api.create_shot('shot2', PROJECT, SEQ),
      api.create_shot('shot3', PROJECT, SEQ)
  ]

  # Create a custom column schema named shading_look
  SCHEMA = api.get_custom_column_schema(link_type = 'Shot',
                                        project = PROJECT,
                                        code = 'shading_look',
                                        datatype = 'str',
                                        name = 'Shading Look',
                                        default_value = 'default_look',
                                        create_missing = True)

  # Fetch the shots we created above as api.entities.
  shotlist = api.find('Shot', projectname='my_movie')

  # Set custom column values on the first two shots
  shotlist[0].setattr('shading_look', 'dirty')
  shotlist[1].setattr('shading_look', 'wet')

  for s in shotlist:
      print "%s - shading_look='%s'" % (s.code, s.shading_look)

  # You can also set values directly
  custcol.set_data(shotlist[2], SCHEMA, 'slimy')

  # Note that values set by ``custcol.set_data`` don't show up on the
  # shotlist entities right away - only after running api.find() again
  shotlist = api.find('Shot')
  assert shotlist[2].shading_look == 'slimy'