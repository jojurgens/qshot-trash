qshot.sql
=========


.. automodule:: qshot.sql.__init__
    :members:

**Modules:**

.. toctree::
   :maxdepth: 1

   ../modules/qshot.sql.base
   ../modules/qshot.sql.events
   ../modules/qshot.sql.helpers
   ../modules/qshot.sql.schema
   ../modules/qshot.sql.session




base
----


.. automodule:: qshot.sql.base
    :members:
    :undoc-members:
    :show-inheritance:


events
------


.. automodule:: qshot.sql.events
    :members:
    :undoc-members:
    :show-inheritance:


helpers
-------


.. automodule:: qshot.sql.helpers
    :members:
    :undoc-members:
    :show-inheritance:


schema
------

Auto generated dict with all the stuff you want to know. Run qshot.sql.util.introspect to update it.

Example... ::

 'Shot': {'_cache_parent_child': {'default': '',
                                  'length': 1024,
                                  'name': '_cache_parent_child',
                                  'type': 'String'},
          '_thumbnail': {'length': 1500,
                         'name': '_thumbnail',
                         'type': 'VARCHAR'},
          'assets': {'name': 'assets',
                     'nullable': False,
                     'relationship': {'back_populates': 'shots',
                                      'primaryjoin': [['Shot', 'id'],
                                                      ['x_Shot_Asset',
                                                       'Shot_id']],
                                      'primaryjoin_str': 'Shot.id>x_Shot_Asset.Shot_id',
                                      'secondary': 'x_Shot_Asset',
                                      'uselist': True},
                     'relationship_type': 'm2m',
                     'type': 'RelationshipProperty'},
          ...
          'children': {'name': 'children',
                       'nullable': False,
                       'relationship': {'back_populates': 'parent',
                                        'primaryjoin': [['Shot', 'id'],
                                                        ['Shot', 'id']],
                                        'primaryjoin_str': 'Shot.id>Shot.id',
                                        'uselist': True},
                       'relationship_type': 'o2m',
                       'type': 'RelationshipProperty'},
          ...
          'created_by': {'name': 'created_by',
                         'relationship': {'primaryjoin': [['Shot',
                                                           'created_by_id'],
                                                          ['User', 'id']],
                                          'primaryjoin_str': 'Shot.created_by_id>User.id',
                                          'uselist': False},
                         'relationship_type': 'one_sided',
                         'type': 'RelationshipProperty'},

And so on



session
-------

Sitty old SqlAlchemy sessions system. This is being replaced. Goodbye and good riddance


.. automodule:: qshot.sql.session
    :members:
    :undoc-members:
    :show-inheritance:

