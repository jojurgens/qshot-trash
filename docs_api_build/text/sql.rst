SQL
**************************

Introduction
================================================================================
This article covers working directly with qShot's SqlAlchemy package. It assumes that you are already familiar with how SqlAlchemy works. For normal usage, it is recomended that you use the API.

A note about SqlALchemy
--------------------------------------------------------------------------------
SqlAlchemy allows us to write SQL quries in an object oriented manner. While this makes life a lot easier for a developer, it is also many times slower than using raw SQL queries. So you may find that it's better to query the database directory in some caes. 

However, modifying records directly may cause inconsistencies. qShot's SqlAlchemy classes perform a lot of "magic" when creating and updating records. For example, the EventLog depends on all changes being made through SqlALchemy. There are also a few "cache" columns - such as ``Sequence.shot_count``, ``Task.note_count`` that are set automatically. 

Using SqlLite for testing
--------------------------------------------------------------------------------

By default, qshot will use a MySql server, but you can also use it with an in-memory SqLite database. SqLite comes bundled with Python, so you can start testing the database functionality straight away without having to install anything.

Usually the connection to the MySql server is established the moment you import  :module:qshot.sql.model. To set up an in-memory SqLite database, just import ``qshot.sql.examples.model_sqlite`` instead of ``qshot.sql.model``. Once you've done that, you'll have a database that's ready for testing, but with no data in it. ::

   >>> from qshot.sql.examples.import *
   >>> # get  a list of the main tables 
   >>> #(excluding those that are used behind the scenes for relations)
   >>> TABLES
   {'Asset': <class 'qshot.sql.model.Asset'>,
    'Element': <class 'qshot.sql.model.Element'>,
    'Note': <class 'qshot.sql.model.Note'>,
    'Project': <class 'qshot.sql.model.Project'>,
    'Recipient': <class 'qshot.sql.model.Recipient'>,
    'Reply': <class 'qshot.sql.model.Reply'>,
    'Scene': <class 'qshot.sql.model.Scene'> ...
   ... etc

   >>> # This database has no data:
   >>> Project.find()
   []

Once you've imported ``model_sqlite``, you can start creating entities: ::

   >>> prj = Project('test')
   >>> prj
   Project(code='test', id=None)
   >>> shots = [Shot('s1'), Shot('s2')] 
   >>> shots
   [Shot(code='s1', id=None), Shot(code='s2', id=None)]
   >>> assets = [Asset('a1'), Asset('a2')] 
   >>> prj.shots = shots
   >>> prj.assets = assets
   >>> shots[0].assets = assets
 
Finally, you need to save the entities to the database. In order to do this, they must first be added to the session. In this case, adding the project to the session is enough, since the shots and assets are connected to the project. ::

   >>> prj.add_to_session()
   >>> prj.commit()

Note that when you access the entities now, they exist in the database and so have have been assigned database ids.::

   >>> prj
   Project(code='test', id=1)
   >>> shots
   [Shot(code='s1', id=1), Shot(code='s2', id=2)]
   >>> assets
   [Asset(code='a1', id=1), Asset(code='a2', id=2)]

If you want to, you can access the database using raw SQL: ::

   >>> from qshot.sql.helpers import execute
   >>> execute('SELECT code, id FROM Project')
   [{u'code': u'test', u'id': 1}]
   >>> execute('SELECT code, id FROM Shot WHERE id=1')
   [{u'code': u's1', u'id': 1}]

Although normally, you would want to do this using either qShot's API, or standard SqlAlchemy queries: ::

   >>> Project.find()
   [Project(code='test', id=1)]
   >>> Shot.find(Shot.id==1)
   [Shot(code='s1', id=1)]

Using SqlAlchemy objets also have the advantage of relations being resolved automatically. So instead of writing... ::

   SELECT * FROM Shot INNER LEFT JON LALALA WHERE Project.id=Shot.project_id

You can simply write: ::

   >>> prj.shots
   [Shot(code='s1', id=1), Shot(code='s2', id=2)]
   >>> prj.assets
   [Asset(code='a1', id=1), Asset(code='a2', id=2)]
   >>> shots[0].project
   Project(code='test', id=1)
   >>> prj.shots[0].assets
   [Asset(code='a1', id=1), Asset(code='a2', id=2)]
   >>> prj.shots[0].assets[0].project
   Project(code='test', id=1)

And so on

So... To sum everything up, here's a complete script for setting up a new project and adding a few shots and assets to it. ::

  from qshot.sql.examples.model_sqlite import *
  
  prj = Project('test')
  sequence = Sequence('q1')
  shots = [Shot('s1', project=prj, sequence=sequence), 
           Shot('s2', project=prj, sequence=sequence)] 
  assets = [Asset('a1', project=prj), 
            Asset('a2', project=prj)] 
  shots[0].assets = assets
  shots[1].assets = assets[0]
  prj.assets = assets
  
  prj.add_to_session()
  prj.commit()


    
Querying
================================================================================


Session query methods
--------------------------------------------------------------------------------
The qShot SqlAlchemy session provides a couple of helper classes to make writing queries easier: 

 **query()**

 Returns an SqlAlchemy ``Query`` instance. This function takes the same arguments as the standard query method, but in addition it takes: 

 * ``scoped``
   Opens a separate session to execute the query in. This is off by default. Use it when doing shit in threads.
 * ``retired``
   Include retired records in query result
 * ``joined_load``
   List of relation columns to include.
 * ``lazy_load``
   Whatever
 * ``order_by``
   Adds an ``order_by`` clause to the query

 **find()**

 Behaves just like the ``query`` method, but also extracts the result set by issuing ``all()`` on the query.

 **find_one()**

 Same as ``find``, but raises an exception if the result isn't extctly one reciord.


 **find_columns()**
 Lalala ::

    >>> Q = Sequence
    >>> Q.find_columns(Q.code,
    ...                Q.projectname=='big_buck_bunny')
    ... 
    [u'08_a-team', u'09_tree_trunk']
    ... 
    >>> Q.find_columns([Q.code, Q.title],
    ...                [Q.projectname=='big_buck_bunny', 
                        Q.code.like('%08%')])
    ... 
    [{'code': u'08_a-team', 'title': None}]
    
    
Svette baller
-----------------------

Straight SQL: ::
   
   SELECT * FROM users WHERE description='animator'  ORDER BY name

SqlALchemy Standard ::

   session.query(User).filter(User.description=='animator').order_by(User.name)

qShot Model ::

   User.find(User.description=='animator', order_by=['name'])

or, using the session: ::
   
   User.query().filter(User.description=='animator')

And finally, using the api ::

   find_user(description='animator')
   # or
   find('User', description='animator')


Common Filter Operators
-----------------------

Here's a rundown of some of the most common operators used by the find and filter methods

* equals::

    User.find(User.name == 'ed')
    find_user(name='ed')

* not equals::

    User.find(User.name != 'ed')
    find_user(['name', 'is not', 'Ed'])
    find_user('name!=Ed')

* LIKE::

    User.find(User.name.like('%ed%'))
    find_user(['name', 'like', '*ed*'])

* IN::

    User.find(User.name.in_(['ed', 'wendy', 'jack']))
    find_user(['name', 'in', ['ed', 'wendy', 'jack']])

    # works with query objects too:
    User.find(User.name.in_(
            User.query(User.name).filter(User.name.like('%ed%'))
    ))

* NOT IN::

    User.find(~User.name.in_(['ed', 'wendy', 'jack']))
    find_user(['name', 'not in', ['ed', 'wendy', 'jack']])

* IS NULL::

    User.find(User.name == None)
    find_user(name='None') # or 'none', 'NULL', 'null'

* IS NOT NULL::

    User.find(User.name != None)
    find_user(['name', 'is not', None])  # or 'None', 'none', 'NULL', 'null'

* AND::

    # use and_()
    from qshot.sql.model import and_
    User.find(and_(User.name == 'ed', User.fullname == 'Ed Jones'))
    find_user(name='ed', fullname='ed jones')
    find_user(['name', 'is', 'ed'], ['fullname', 'is not', 'Ed Jones'])
    

    # or send multiple expressions to .filter()
    User.find(User.name == 'ed', User.fullname == 'Ed Jones')

    # or chain multiple filter()/filter_by() calls
    User.query().filter(User.name == 'ed').filter(User.fullname == 'Ed Jones')

* OR::

    from qshot.sql.model import or_
    User.find(or_(User.name == 'ed', User.name == 'wendy'))
    find_user(['or', [['name', 'is', 'ed'], ['name', 'is', 'wendy']])
    fuck_user(['or', ['name=ed', 'name=wendy'])
    fuck_user(['or', 'name=ed, name=wendy'])
    # later, gater

* match::

    User.find(User.name.match('wendy'))


Loading
================================================================================

Lazy loading
--------------------------------------------------------------------------------
By default, all relationships (except ``project``) are lazy loading. The attribute associated with a relationship - such as ``Project.shots``, ``Shot.tasks``, etc - contains a trigger which fires the first time the attribute is accessed. This issues a SQL call in order to load the related object or objects:

This makes loading data much faster, but has one major pitfall - since the related records are fetched when they're first acessed, you may end up sending hundreds of database calls if you do things like acessing the lazy attributes inside a loop.

For example: ::

   shots = Shot.find(Shot.project=='my_project')
   for s in shots:
       print s.assets

will make SqlAlchemy fetch the assets for one shot at at time.

To specify what related columns to load, pass a list of attributes to fetch data for: ::

    shots = Shot.find(Shot.project=='my_project', 
                      joinedload=['assets'])

**TODO:** Or pass ``eager_load=True`` to feth *all* relations in one go.
 
**TODO:** You can also load relations that are more than one level deep. The following will load all assets on the returned shots, as well as the tasks on each asset. :: 

    shots = Shot.find(Shot.project=='my_project', 
                      joinedload=['assets', 'assets.tasks'])

 
http://docs.sqlalchemy.org/en/rel_0_9/orm/loading.html



Advanced
=============================================




Introspection
--------------------------------------------------------------------------------
The qShot model classes provide basic introspection through the ``get_metadata`` helper method on each table class. :: 

	>>> m.Asset.get_metadata('code')
	{'name': 'code', 'type': 'String'}
	...
	>>> m.Asset.get_metadata('description')
	{'name': 'description', 'type': 'Unicode'}
	...
	>>> m.Asset.get_metadata('shots')
	{'name': 'shots',
	 'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
	 'type': 'many_to_many'}
	...
	>>> m.Asset.get_metadata('shots', detailed=True)
	{'collection': 'list',
	 'default': None,
	 'many_to_many': True,
	 'name': 'shots',
	 'nullable': False,
	 'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
	 'type': 'RelationshipProperty',
	 'uselist': True}

Flushing the session
--------------------------------------------------------------------------------
The following is a lot of shit:


SqlAlchemy keeps previously fetched records in memory and reuses them whenever they're accessed later. Unfortunately, this means that we may not get the latest data from the database, if other users have made changes to those records. Use session.commit() - *OR IS IT flush()?* - before fetching data where you must be certain that you have the latest version of each record.
 
This isn't on by default, as there are a lot of situation where auto committing will result in hundreds or thousands of database queries being issued when looping through a previously fetched result set.
