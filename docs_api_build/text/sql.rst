Database Model
**************************

This tutorial is divided into several sections that get progressively more advanced

You can read `Using the Model`_ first if you want to get a general idea of how to use Qshot's model, but please read the `Introduction`_ carefully before you start writing any actual scripts.

Most of the examples in this tutorial assumes that you are working directly with the Qshot model. The model does some behind the scenes magic that makes using SqlAlchemy easier, so in order to create a database from scratch, you must also read the `SqlAlchemy without Qshot`_ sections.

Finally, we'll give a quick introduction of the api, to give an idea of how it works and in what ways it differs from the model.


.. contents::
    :local:

Introduction
////////////////////////////////////

Qshot offers two layers of control for interacting with the database. The top level is the api, which provides a number of functions for finding, creating and updating database records. The lower level is the database model.

The api interacts with the model, but hides most of the database related functionality from the user. It is designed to work with Qshot's gui, and is in most cases significantly faster than the model.

The model gives us much more fine grained control than the api, but requires a greater understanding of SqlAlchemy in particular, and databases design in general.

A lot of tasks are far easier to achieve with the api than with the model, but the design of the api has not been finished yet - and there are many areas that are incomplete - so it is bound to change a great deal in the near future. The model will largely remain as it is now, so ensuring forward compatibility is a lot easier with it than with the api.

In this article, we'll give a basic introduction to the model and certain parts of SqlAlchemy. SqlAchemy is a gigantic system - one of the largest and most complex ever wrtten in Python - and can be quite dificult to learn. While Qshot's model makes things a lite easier, you should still expect to spend quite a lot of time figuring out how it works. Reading the `documentation <http://docs.sqlalchemy.org/en/rel_0_9/orm/tutorial.html>`_ - which is very good and quite incomprehensible at times ;-) - is a must.




Using SqlLite for testing
================================================================================

.. WARNING::
   If you dont't read the following, you may DESTROY Qshot. Seriously. So please read it:

When using the model, by default, you are interacting directly with Qshot's official database. So any mistake you make while learning how to use SqlALchemy and Qshot could potentially lead to a lot of data being overwritten!

The solution is to either have a local install of MySQL, and work with a mirror of the Qshot database, or to simply use an in-memory SqLite database. SqLite comes bundled with Python, so you can start testing the database functionality straight away without having to install anything.

Whereas a local MySQL setup will let you interact with all the data that exists in Qshot, every time you run a script while using SqLite, it starts with an empty database. It only exists in memory, and disappears into the ether, never to be seen again, the moment the script finishes.

To switch from MySQL to SqLite, simply change the standard import statement ::

  import qshot.sql.model

to ::

  import qshot.sql.model_sqlite


SqlAlchemy Introduction
================================================================================

SQLAlchemy is an Object Relational Mapper (ORM), which lets us associate Python classes with database tables. Each table is represented by a Python class, and each column in the table has a corresponding property on the class. It includes a system that transparently synchronizes all changes in state between objects and their related rows, as well as a system for writing database queries in a more Pythonic way.

So anyway... Normally, we would access the database using some kind of system based on the standard MySQLdb Python module. This takes sytandard SQL statements and returns dicts of data

    >>> shot = my_query_function("SELECT * FROM Shot WHERE projectname='my_movie' AND code='seq1_shot1''")[0]
    >>> if shot['length'] > 800:
    ...     my_query_function("UPDATE SHOT SET description='A very long shot' WHERE id=%i" % shot['id'])

With SqlAlchemy, tables are represented by classes, and all SQL statements can be written in a much more Pythonic, object oriented way: ::

   >>> shot = Shot.find_by(projectname='my_movie', code='seq1_shot1')[0]
   >>> if shot.length > 800:
   ...     shot.description = 'A very long shot'
   ...     shot.commit()

We can use standard Python operators in queries: ::

   Shot.find(Shot.projectname='my_movie', Shot.length != 800)
   Shot.find(Shot.projectname='my_movie', Shot.length > 800)
   Shot.find(Shot.projectname='my_movie', Shot.length.in_(800, 900))

And we can explore database relationship in an object oriented manner: ::

   >>> shot.assets[0].tasks[0].users
   [User('bobby', 21), User('benny', 21)]


Qshot/SqlAlchemy differences
--------------------------------------------------

Qshot provides a few helper methods to ease writing queries. So most examples in the SqlAlchemy documentation can be written in a slightly easier way: ::

  # sqlalchemy
  session.query(User).filter(User.name=='bobby').all()

  # qshot query
  User.query().filter(User.name=='bobby').all()

  # qshot find
  users = User.find(User.name=='bobby')

The ``query`` and ``find`` methods are explained in greater detail below.

Database tables
------------------------------------------------
With standard SQL, in order to create a database table, we can run an SQL statement like this: ::

   CREATE TABLE `Project` (
      `id` int(11) NOT NULL AUTO_INCREMENT,
      `code` varchar(64),
      `status` varchar(16),
      `description` varchar(512),
   PRIMARY KEY (`id`))

This table can be represented in SqlAlchemy by writing a class such as: ::

    from qshot.sql.model_sqlite import *

    class Project(EntityBase):
        __tablename__ = 'Project'
        id = Column(Integer, primary_key=True)
        code = Column(String(64))
        status= Column(String(16))
        description = Column(String(512))

When this is run for the first time, SqlAlchemy creates a table in the database with columns for id, code and status. Once we have this class, we can then create new database records by creating instances of it, setting some property values, and commiting them to the database. We don't have to write any sql code; that is all taken care of behind the scenes.

.. NOTE::
   The above example, and many of the examples that follow, leave out a few crucial details, in order to make this tutorial easier to follow. As long as you're using Qhot's model, it already takes care of things like declarative classes, engines and sessions. Please see the standard SqlAlchemy documentation for more about those subjects: http://docs.sqlalchemy.org/en/rel_0_9/orm/tutorial.html

Sessions
------------------------------------------------
A session represents a connection between the Python SqlAlchemy model and the actual database. An instance of the above ``Project`` class doesn't do anything on its own. It is only when it is bound to a session and the session is committed, that any data is actually written to the database.

Sessions are a fairly complex subject, but most of the time, you can leave Qshot to handle it. Qshot automatically creates one the moment you import ``qshot.sql.model``. The one thing to kep in mind is that you MUST bind the instance you've created to the session before you commit it. ::

  from qshot.sql.model_sqlite import *

  project = Project(code='MyHappyProject')
  shot = Shot(code='shot1', project=project)
  project.add_to_session()
  shot.add_to_session()
  project.commit()

The database records are created the moment you call ``commit``. Note that this acts upon *all* members of the model, not just the specific instance you call it on. So in this case, both the project and the shot will be committed.


.. NOTE::
   The way that sessions curently work in Qshot has several limitations. The session system is being redesigned, but that is going to take quite a while. The most important ting to know is that by default, every single database interaction will fire a commit call. So if you create a new record and add it to the session, it will usually be  committed automatically if you - for example - search for another record that you want to link to the record you just created.



Using the model
////////////////////////////////////

Creating Records
================================================================================

Step by step
------------------------------------------------

In order to create a new database record, you need to do the following:

  1. Instance one of the model classes
  2. Set values on any of its properties
  3. Add the instance to Qshot's default session
  4. Commit the session

Here's how to do it: ::

   from qshot.sql.model_sqlite import Project
   prj = Project(code='test_project',
                 description='Our nice movie'
                 status='In Progress')
   prj.add_to_session()
   prj.commit()

is equivalent to executing this SQL statement: ::

  INSERT INTO `qshot3`.`project` (`code`, `status`, `description`)
  VALUES ('test_project', 'done', 'Our nice movie');

You can set additional properties after creating the instance. ::

   prj = Project(code='test_project')
   prj.description='Our nice movie'
   prj.status='In Progress'

When the session is committed, the record we just created is written to the database. At that point, it is automatically assigned a primary key: ::

  >>> from qshot.sql.model_sqlite import Project
  >>> prj = Project('happy_test')
  >>> prj
  Project(name='None', code='happy_test', id=None)
  >>> prj.name = 'Happy Test'
  >>> prj
  Project(name='Happy Test', code='happy_test', id=None)
  >>> prj.add_to_session()
  >>> prj.commit()
  >>> prj
  Project(name='Happy Test', code='happy_test', id=962)


Relationships
------------------------------------------------

A relationship means connecting one database record on one table to another one on another table. There are two main types of relationships: 'one to many' and 'many to many':

* **One to Many:** These are relationships where *one* record is connected to *many* other records of another type. For example, a project can have many child sequences and shots, and a sequence can have many shots. But a sequence can only be connected to *one* project and a shot can only be conneted to one sequence and one project
* **Many to Many:** These are relationships where multiple relations are possible on each side. For example, a shot can have many assets, and an asset can be assigned to many shots.

Qshot sets up a lot of standard relationships. A few examples:

=================  =====   =================  =====
Column 1           Type    Column 2           Type
=================  =====   =================  =====
Project.shots      many    Shot.project       one
Project.users      many    User.projects      many
Sequence.project   one     Project.sequences  many
Shot.project       one     Project.shots      many
Shot.versions      many    Version.shot       one
Shot.tasks         many    Task.shot          one
Task.users         many    User.tasks         many
=================  =====   =================  =====



Here are a few examples of how to create relationships between records with SqlAlchemy: ::

  myproject = Project('test_project')

  shot1 = Shot('shot1', project=myproject)

  shot2 = Shot('shot2')
  shot2.project = myproject

  shot3 = Shot('shot3')
  myproject.shots.append(shot3)

  myproject.add_to_session()
  myproject.commit()

* **shot1**: We pass the project instance to the shot's constructor (the ``__init__`` method), which is all Qshot needs to set up the relationship.
* **shot2**: We set the ``project`` property on ``shot2`` to the ``Project`` instance.
* **shot3**: Here we append the shot to ``project``'s list of shots.

These different ways all have the same result - each shot is linked to ``myproject``.

PS: Note that in this case we only add ``myproject`` to the session. All the shots are added to the session automatically, since they're all connected to ``myproject``.


Complete example
------------------------------------------------
More of the same, using what we've learned so far ::

   >>> from qshot.sql.model import Project, Shot, Asset
   >>> prj = Project('test', name='Test')
   >>> prj
   Project(name='Test', code='test', id=None)
   ...
   # Add project to session and commit
   >>> prj.add_to_session()
   >>> prj.commit()
   >>> prj
   Project(name='Test', code='test', id=962)
   ...
   # Create a few shots
   >>> shots = [Shot('s1'), Shot('s2')]
   >>> shots
   [Shot(code='s1', id=None), Shot(code='s2', id=None)]
   ...
   >>> # Add some assets
   >>> assets = [Asset('a1'), Asset('a2'), Asset('a3')]
   ...
   >>> # Link the shots and assets to the project, and then link the first
   >>> # two assets to the first shot
   >>> prj.shots = shots
   >>> prj.assets = assets
   >>> shots[0].assets = [assets[0], assets[1]]
   ...
   >>> prj.shots
   [Shot(code='s1', id=None), Shot(code='s2', id=None)]
   ...
   >>> prj.shots[0].assets
   [Asset(code='a1', id=None), Asset(code='a2', id=None)]
   ...
   >>> assets[0].shots
   [Shot(code='s1', id=23999)]
   >>> assets[1].shots
   [Shot(code='s1', id=23999)]
   >>> assets[2].shots
   []
   ...
   # Since all assets and shots are connected to a project that already has been
   # committed, we don't need to add them to the session.
   Shot.commit()
   >>> shots
   [Shot(code='s1', id=1), Shot(code='s2', id=2)]
   >>> assets
   [Asset(code='a1', id=1), Asset(code='a2', id=2), Asset(code='a3', id=3)]


Querying
================================================================================

Here are a few quick examples to give a basic idea of how querying works:

    >>> from qshot.sql.model import Project, Asset, Sequence, Shot
    >>> projects = Project.find(Project.code=='knutsen')
    >>> knutsen = projects[0]
    >>> knutsen
    Project(name='Knutsen & Ludvigsen', code='knutsen', id=408)
    ...
    >>> seqs = knutsen.sequences
    >>> # or
    >>> seqs = Sequence.find(Sequence.project==knutsen)

Did you notice that we use '==' instead of '='? This is because writing ``Sequence.project==knutsen`` is NOT the same as passing a keyword argument - as in ``project=knutsen``. It creates a single ``BinaryExpression`` which is passed as a positional argument. Gettit?

You can use standard keyword arguments with the ``find_by`` method. The following will give the same results - all shots with a frame length of 100: ::

  Shot.find(Shot.cut_duration==100)
  Shot.find_by(cut_duration=100)

However, using ``find`` allows you to do a lot of advanced operations that are impossible to write with standard keyword arguments: ::

  Shot.find(Shot.cut_duration < 100) # Shots that are *less than* 100 frames
  Shot.find(Shot.cut_duration > 100) # More than 100 frames
  Shot.find(Shot.cut_duration != 100)# More than 100 frames
  Shot.find(Shot.cut_duration.in_(100,200,300))# Shots that are 100, 200 or 300 frames
  Shot.find(Shot.cut_duration.notin_(100,200,300))# Shots that are NOT 100, 200 or 300 frames


And/or
-----------------------

::

   from qshot.sql.model_sqlite import Task, and_, or_
   Task.find(Task.projectname=='knutsen',
             and_(and_(Task.step=='render',
                       Task.status.notin_(['fin','omt'])),
                  and_(Task.step=='comp', Task.status == 'ip')))


Common Filter Operators
-----------------------

Here's a rundown of some of the most common operators used by the find and filter methods

**equals**
::

    User.find(User.name == 'ed')
    find_user(name='ed')

**not equals** ::

    User.find(User.name != 'ed')
    find_user(['name', 'is not', 'Ed'])
    find_user('name!=Ed')

**LIKE** ::

    User.find(User.name.like('%ed%'))
    find_user(['name', 'like', '*ed*'])

**IN** ::

    User.find(User.name.in_(['ed', 'wendy', 'jack']))
    find_user(['name', 'in', ['ed', 'wendy', 'jack']])

    # works with query objects too:
    User.find(User.name.in_(
            User.query(User.name).filter(User.name.like('%ed%'))
    ))

**NOT IN** ::

    User.find(~User.name.in_(['ed', 'wendy', 'jack']))
    find_user(['name', 'not in', ['ed', 'wendy', 'jack']])

**IS NULL** ::

    User.find(User.name == None)
    find_user(name='None') # or 'none', 'NULL', 'null'

**IS NOT NULL** ::

    User.find(User.name != None)
    find_user(['name', 'is not', None])  # or 'None', 'none', 'NULL', 'null'

**IS NULL or =""** ::

    User.find(or_(User.name == None, User.name==''))
    find_user(name='None') # or 'none', 'NULL', 'null'

**IS NOT NULL and !=""** ::

    User.find(User.name != None, User.name != '')
    find_user(['name', 'is not', None])  # or 'None', 'none', 'NULL', 'null'

**AND** ::

    from qshot.sql.model import and_
    User.find(and_(User.name == 'ed', User.fullname == 'Ed Jones'))
    find_user(name='ed', fullname='ed jones')
    find_user(['name', 'is', 'ed'], ['fullname', 'is not', 'Ed Jones'])

    # or send multiple expressions to .filter()
    User.find(User.name == 'ed', User.fullname == 'Ed Jones')

    # or chain multiple filter()/filter_by() calls
    User.query().filter(User.name == 'ed').filter(User.fullname == 'Ed Jones')

**OR** ::

    from qshot.sql.model import or_
    User.find(or_(User.name == 'ed', User.name == 'wendy'))
    find_user(['or', [['name', 'is', 'ed'], ['name', 'is', 'wendy']])
    fuck_user(['or', ['name=ed', 'name=wendy'])
    fuck_user(['or', 'name=ed, name=wendy'])
    # later, gater

**match** ::

    Project.find(Project.name.match('bunny'))


Relational queries
-----------------------------------

These are painful. Gonna write more later. ::

   # model:
    Shot.query(Shot).filter(Shot.projectname=='knutsen',
                            Task.shot_id==Shot.id,
                            Task.step=='comp',
                            Task.status=='ip')

   # sql
   SELECT `Shot`.id, `Shot`.code, ...
    FROM `Shot`, `Task`
    WHERE `Shot`.retired = 0
        AND `Shot`.projectname = 'knutsen'
        AND `Task`.shot_id = `Shot`.id
        AND `Task`.step = 'comp'
        AND `Task`.status = 'ip'


Session query methods
--------------------------------------------------------------------------------

The Qshot SqlAlchemy session provides a couple of helper classes to make writing queries easier:

By default, the way to do a query in SqlAlchemy is to create a query object and then apply filters to it. The database isn\t hit until you call ``all()`` or ``one()`` on the query object: ::

   query = Shot.query(Shot, joinedload=['assets']).filter(Shot.projectname=='knutsen',
                                                          Shot.seqname=='q001.0')
   query = query.filter(Shot.cut_duration < 10)
   shots = query.all()

The ``find()`` method simply wraps this in a single function call, with no need to call ``all()``: ::

   shots = Shot.find(Shot.projectname=='knutsen',
                     Shot.seqname=='q001.0',
                     Shot.cut_duration < 10)

If you need more control over how the query is constructed, you should use ``query()``, while most of the time, ``find()`` should be enough.

``find()`` and ``query()`` take a couple of arguments:

* **joined_load** - Fetch related records. Described below.
* **order_by** - Adds an ``order_by`` clause to the query.
* **retired** - Include retired records in the result set

**find_one()**
 Same as ``find``, but raises an exception if the result isn't exactly one record.

**find_by()**
 Similar to ``find()``, but takes keyword arguments instead of positional arguments: ::

   shots = Shot.find_by(projectname='knutsen', seqname=='q001.0')



**find_columns()**
 Specify which database columns to return. Result is a dict, rather than a comlete record instance::

    >>> Q = Sequence
    >>> Q.find_columns(Q.code,
    >>>                Q.projectname=='big_buck_bunny')
    >>>
    [u'08_a-team', u'09_tree_trunk']
    >>>
    >>> Q.find_columns([Q.code, Q.title],
    >>>                [Q.projectname=='big_buck_bunny',
                        Q.code.like('%08%')])
    >>>
    [{'code': u'08_a-team', 'title': None}]


Lazy loading
--------------------------------------------------------------------------------
By default, all relationships (except ``project``) are lazy loading. The attribute associated with a relationship - such as ``Project.shots``, ``Shot.tasks``, etc - contains a trigger which fires the first time the attribute is accessed. This issues a SQL call in order to load the related object or objects:

This makes loading data much faster, but has one major pitfall - since the related records are fetched when they're first acessed, you may end up sending hundreds of database calls if you do things like acessing the lazy attributes inside a loop.

For example, when looping over a bunch of shots: ::

   shots = Shot.find(Shot.project=='my_project')
   for s in shots:
       print s.assets

When you make the initial query, the assets that are linked to each shot are not loaded. So when accessing them inside the loop, SqlAlchemy issue a new database query for every single loop interation. This can make things quite slow when looping through possibly several hundred or even thousands of shots.

To specify what related columns to load, pass a list of attributes to fetch data for: ::

    shots = Shot.find(Shot.project=='my_project',
                      joinedload=['assets'])

http://docs.sqlalchemy.org/en/rel_0_9/orm/loading.html


SqlAlchemy
////////////////////////////////////

This section repeats some of the subjects described above, but in greater detail and with more SqlALchem spcific information.



Creating Data
================================================================================

Creating Tables
--------------------------------------------------------------------------------
::

    from sqlalchemy import Column, Integer, String, Date
    from qshot.sql.base EntityBase

    class Project(EntityBase):
        __tablename__ = 'Project'
        project_type = Column(String(16))
        start_date = Column(Date)

Each Qshot table class inherits from ``EntityBase``. This adds certain default columns to each table - including *code*, *id* (the primary key) and a few columns that track when each record was created or updated and by who.

When the model is executed the first time, all the database tables are created in the database. The above example is more or less similar to the following sql statement:
::

   CREATE TABLE `project` (
     `id` int(11) NOT NULL AUTO_INCREMENT,
     `code` varchar(256) DEFAULT NULL,
     `created_at` datetime DEFAULT NULL,
     `updated_at` datetime DEFAULT NULL,
     `updated_by_id` int(11) DEFAULT NULL,
     `created_by_id` int(11) DEFAULT NULL,
     `retired` tinyint(1) NOT NULL,
     `project_type ` varchar(16) DEFAULT NULL
     PRIMARY KEY (`id`),
     KEY `Project.updated_by_id` (`updated_by_id`),
     KEY `Project.created_by_id` (`created_by_id`),
     CONSTRAINT `Project?created_by_id` FOREIGN KEY (`created_by_id`) REFERENCES `user` (`id`),
     CONSTRAINT `Project?updated_by_id` FOREIGN KEY (`updated_by_id`) REFERENCES `user` (`id`)
   ) ENGINE=InnoDB AUTO_INCREMENT=896 DEFAULT CHARSET=latin1;


Relationships
--------------------------------------------------------------------------------

Instead of setting up the link between Shot and Project explicitely, we simply let Shot inherit from ``ProjectLink_mixin``, which takes care of creating the Project.shots and Shot.project columns and setting up the relation between them:
::

    from qshot.sql.base ProjectLink_mixin

    class Shot(EntityBase, ProjectLink_mixin):
        __tablename__ = 'Shot'

Again, this table will get several standard columns added automatically. Also, because it inherits from ``ProjectLink_mixin``, a One to Many relationship between the ``Project`` and ``Shot`` tables is set up automatically: ::

   CREATE TABLE `shot` (
     `id` int(11) NOT NULL AUTO_INCREMENT,
     `code` varchar(256) DEFAULT NULL,
     `projectname` varchar(64) DEFAULT NULL,
     `project_id` int(11) DEFAULT NULL,
     ...
     KEY `fk_Shot_project_id` (`project_id`),
     ...
   )

Finally, we'll create an Asset class. This too has a *one to many* relationship to Project, as well as a *many to many* relationship to Shot (each asset may be linked to several shots, and each shot to several assets): The many to many relationship is set up using the ``setup_many_to_many`` helper function.

 ::

    from qshot.sql.helpers import setup_many_to_many
    class Asset(Base, ProjectLink_mixin):
        __tablename__ = 'Shot'
        cut_in = Column(Integer)
        cut_out = Column(Integer)

   x_Shot_Asset = setup_many_to_many(Shot, Asset, lazy='select')

Which is equivalent to...
::

   CREATE TABLE `asset` (
      `id` int(11) NOT NULL AUTO_INCREMENT,
     `code` varchar(256) DEFAULT NULL,
   ...

   CREATE TABLE `x_shot_asset` (
     `Shot_id` int(11) DEFAULT NULL,
     `Asset_id` int(11) DEFAULT NULL,
     KEY `Shot_id` (`Shot_id`),
     KEY `Asset_id` (`Asset_id`),
     CONSTRAINT `x_shot_asset_ibfk_1` FOREIGN KEY (`Shot_id`) REFERENCES `shot` (`id`),
     CONSTRAINT `x_shot_asset_ibfk_2` FOREIGN KEY (`Asset_id`) REFERENCES `asset` (`id`)
   ) ENGINE=InnoDB DEFAULT CHARSET=latin1;


``x_Shot_Asset`` represents a relational join table. With all relationships, SqlAlchemy provides various behind the scenes magic that lets us access each side of the relationship from corresponding attributes on the other side, while the joining of the two tables happens transparently to the user: ::

   >>> shot = Shot('shot1')
   >>> asset = Asset('ass1')
   >>> shot.assets = [asset]
   >>> shot.assets
   [Asset(code='ass1', id=None)]


Session state
================================================================================

When you fetch a shot from the database, the class instance for that shot will *always* remain the same as long as your script is running. This means that if you fetch a record in several places, and then update and commit it in one place, all other references to the shot are updated imediately - since they're all pointing to the same Python object.

The drawback with this is that once a record has been fetched from the database, it usually won't be updated with changes made in the database other users.

The solution is to call ``commit()`` explicitely on the session. Once that is done, all record objects will update themself. By default, this is done automatically by Qshot, so you don; have to think about it


SqlAlchemy without Qshot
========================================

So far, we've left some of the heavy lifting to the model. Here's a barebones version of the above examples using nothing but default SqlALchemy. Please see the SqlAlchemy documentation for further explanation of what all this means.

::

    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy import Column, Integer, String, ForeignKey
    from sqlalchemy.orm import relationship, backref
    import sqlalchemy.orm as orm

    # Create an declarative base class, wich will then be inherited by all table classes.
    # Qshot usually handles this behind the scenes:
    Base = declarative_base()

    # Create the table classes
    class Project(Base):
        __tablename__ = 'Project'
        id = Column(Integer, primary_key=True)
        code = Column(String(64), nullable=False)
        project_type = Column(String(16))
        status = Column(String(16))
        description = Column(String(512))
        start_date = Column(Date)
        due_date = Column(Date)

    class Shot(Base):
        __tablename__ = 'Shot'

        id = Column(Integer, primary_key=True)
        code = Column(String)
        cut_in = Column(Integer)
        cut_out = Column(Integer)
        project_id = Column(Integer, ForeignKey('Project.id'))
        project = relationship("Project",
                               backref=backref('shots', order_by=code))

   # This is where the angels get their wings. Again, Qshot usually does this automatically.
   engine = create_engine('sqlite:///sqlalchemy_example.db')
   Base.metadata.create_all(engine)

   # create the session
   sessionmaker = orm.sessionmaker(bind=engine)
   session = sessionmaker()

When the code above is run, SqlAlchemy will create a database table with columns corresponding to the ``Column`` attributes above, and a session that we can then use to interact with the database: ::

  shot = Shot('shot1')
  session.add(shot)
  session.commit()

  query = session.query(Shot).filter(Shot.code=='shot1')
  shot = query.one()




Advanced
//////////////////////////////////

Introspection
========================================
The Qshot model classes provide basic introspection through the ``get_metadata`` helper method on each table class. ::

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


Precommit
========================================

As explained above, Qshot performs a commit for every single query. This gurantees that you always have the latest data, but it can make things a lot slower. *A lot*. It has been designed that way to ensure that the latest data from the database is always shown in the Qshot gui.

The auto-commit functionality will eventually be removed, so you should always issue ``commit()`` when you want to be 100% certain that you have the latest data if you're writing a long-running script, such as a gui.

For example, normally this would be nice and fast: ::

  shots = Shot.find(Shot.projectname=='knutsen', joinedload=['assets'])
  for s in shots:
     s.assets

Here, the Asset records are fetched as part of the shot query. When you access them in the loop, they're already in memory, so SqlALchemy doesn't need to fetch them.

But if you perform any other query after fetching the shots... ::

  shots = Shot.find(Shot.projectname=='knutsen', joinedload=['assets'])
  sequences = Sequence.find(Shot.projectname=='knutsen')
  for s in shots:
     s.assets

When you do the sequence query, the session is committed. Once this is done, SqlALchemy will fire off new database querues for every single iteration of the loop when you access ``shot.assets``.

To avoid this, perform all subsequent queries with ``precommit=False``.

  shots = Shot.find(Shot.projectname=='knutsen', joinedload=['assets'])
  sequences = Sequence.find(Shot.projectname=='knutsen', precommit=False)
  for s in shots:
     s.assets

But, like I said, automatic commit will be removed in the future.


Threading
========================================

By default, Qshot uses the same session all the time - meaning it establishes a single database connection, and each record only exists as a single instance in memory. This means that you can expect Python to crash pretty much IMMEDIATELY if you try to use SqlALchemy classes in a thread. There are ways to avoid this, but let's leave that for another day



Api
////////////////////////////////////

Creating records
============================================

This is more or less how it's done
::
    import qshot.api.all as api
    project = api.create('Project', 'my_happy_project')
    project.update(type='commercial', technique='3d')

    sequence = api.create('Sequence', 'seq1', project=project)

    shots = api.create('Shot', 'seq1_shot1', , sequence=sequence)
    # or
    shots = api.create_many('Shot', [{'code: 'seq1_shot1', 'title': 'length': 291, sequence=sequence},
                                     {'code: 'seq1_shot1', 'title': 'length': 291},sequence=sequence}]))

Searching
=======================================

The design of this hasn't been settled at all

Basic use:
-----------------------------------------------

::

    >>> import qshot.api.all as api
    >>> project = api.find('Project', code='my_happy_project')
    >>> project
    <QueryResult>
    ...
    >>> project.data[0]
    {'entity_type': 'Project', 'code': 'my_happy_project', 'id': 387 ... }
    ...
    >>> # or maybe...
    >>> project.data[0]
    Entity('Project', code='my_happy_project', id=387)

    >>> project.records[0]
    <qshot.sql.model.Project>

    sequence = api.find('Sequence', project=project, code='seq1')
    shots = api.find('Shot', sequence=sequence)

Fetching relatives:
-----------------------------------------------

    >>> shots = project.get('shots')
    >>> shots
    <QueryResult>
    ...
    >>> shots.data
    [{'code': 'seq1_shot1', 'entity_type': 'Shot', 'id': 237 ...},
     {'code': 'seq1_shot2', 'entity_type': 'Shot', 'id': 238 ...},
     {'code': 'seq1_shot3', 'entity_type': 'Shot', 'id': 239 ...}]
    ...
    >>> # or maybe...
    EntityList('Shot')
    >>> EntityList.data
    [{'code': 'seq1_shot1', 'entity_type': 'Shot', 'id': 237 ...},
     {'code': 'seq1_shot2', 'entity_type': 'Shot', 'id': 238 ...},
     {'code': 'seq1_shot3', 'entity_type': 'Shot', 'id': 239 ...}]
    >>> # or maybe...
    >>> EntityList.data
    [ShotEntity{'seq1_shot1', 237),
     ShotEntity{'seq1_shot2', 238),
     ShotEntity{'seq1_shot3', 239)]


Filter syntax
==============================

Qshot's api uses a query language that allows us to express very advaned queries. This is used by Qshot's guis, and can also be used by web apis


Basic filters:
..............................

::

  api.find('Shot', [['length', 'larger_than', 100],
                    [length', 'smaller_than', 100],
                    ['sequence', 'is', ['seq4', 'seq5'],
                    ['project': 'is', 'my_happy_project']])

Advanced conditions
..............................

Just to show off, here's an example of an advanced condition filter. These can be quite difficult to write by hand, but provide a lot of control over queries. They are generated automatically when filtering in Qshot

Find all shots that...

* Belong to solan2
* Are in sequence q002.0
* Do NOT have Ludvig in them
* Use the Reodor House ext set
* Shoot task is approved
* Comp task is NOT Approved, Omit, Wishlist or Final ::

    {'conditions':
     [{'operator': 'and',
       'conditions': [['sm_puppet', 'not_contains', u'Solan'],
                      ['location', 'is', u'Reodor House ext.'],
                      ['sequence_id', 'is', 2347],
                      ['project_id', 'is', 408]],
       },
      {'path': 'Shot.tasks',
       'operator': 'and',
       'conditions': [{'conditions': [['status', 'is', ['apr', 'fin']],
                                      ['step', 'is', 'shoot'],
                                      ['project_id', 'is', 408],
                                      ['link_type', 'is', 'Shot']],
                       'operator': 'and'},
                      {'conditions': [['status', 'is_not', ['apr', 'wish', 'fin', 'omt']],
                                      ['step', 'is', 'comp'],
                                      ['project_id', 'is', 408],
                                      ['link_type', 'is', 'Shot']],
                       'operator': 'and'}]}
      ],
     'operator': 'all'}







