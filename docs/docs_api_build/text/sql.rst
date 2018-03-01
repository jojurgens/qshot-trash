SqlAlchemy
**************************

.. contents::
    :local:

This tutorial is divided into several sections that get progressively more advanced

You can read `Using the Model`_ first if you want to get a general idea of how to use Qshot's model, but please read the `Introduction`_ carefully before you start writing any actual scripts.

Most of the examples in this tutorial assumes that you are working directly with the Qshot model. The model does some behind the scenes magic that makes using SqlAlchemy easier, so in order to create a database from scratch, you must also read the `SqlAlchemy without Qshot`_ sections.

Finally, we'll give a quick introduction of the api, to give an idea of how it works and in what ways it differs from the model.


Introduction
=========================

Qshot offers two layers of control for interacting with the database. The top level is the api, which provides a number of functions for finding, creating and updating database records. The lower level is the database model.

The api interacts with the model, but hides most of the database related functionality from the user. It is designed to work with Qshot's gui, and is in most cases significantly faster than the model.

The model gives us much more fine grained control than the api, but requires a greater understanding of SqlAlchemy in particular, and databases design in general.

A lot of tasks are far easier to achieve with the api than with the model, but the design of the api has not been finished yet - and there are many areas that are incomplete - so it is bound to change a great deal in the near future. The model will largely remain as it is now, so ensuring forward compatibility is a lot easier with it than with the api.

In this article, we'll give a basic introduction to the model and certain parts of SqlAlchemy. SqlAchemy is a gigantic system - one of the largest and most complex ever wrtten in Python - and can be quite dificult to learn. While Qshot's model makes things a lite easier, you should still expect to spend quite a lot of time figuring out how it works. Reading the `documentation <http://docs.sqlalchemy.org/en/rel_0_9/orm/tutorial.html>`_ - which is very good and quite incomprehensible at times ;-) - is a must.


Using SqlLite for testing
-------------------

.. WARNING::
   If you dont't read the following, you may DESTROY Qshot. Seriously. So please read it:

When using the model, by default, you are interacting directly with Qshot's official database. So any mistake you make while learning how to use SqlALchemy and Qshot could potentially lead to a lot of data being overwritten!

The solution is to either have a local install of MySQL, and work with a mirror of the Qshot database, or to simply use an in-memory SqLite database. SqLite comes bundled with Python, so you can start testing the database functionality straight away without having to install anything.

Whereas a local MySQL setup will let you interact with all the data that exists in Qshot, every time you run a script while using SqLite, it starts with an empty database. It only exists in memory, and disappears into the ether, never to be seen again, the moment the script finishes.

To switch from MySQL to SqLite, simply include the following at the beginning of your script - before you import any other Qshot modules: ::

  import qshot
  qshot.database_config.init(sqlite=True)

To use a local version of the MySql database, hack the ``_qshot_bootstrap.DatabaseConfig`` class.


SqlAlchemy Introduction
=========================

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
----------------------------------

Qshot provides a few helper methods to ease writing queries. So most examples in the SqlAlchemy documentation can be written in a slightly easier way: ::

  # sqlalchemy
  session.query(User).filter(User.name=='bobby').all()

  # qshot query
  User.query().filter(User.name=='bobby').all()

  # qshot find
  users = User.find(User.name=='bobby')

The ``query`` and ``find`` methods are explained in greater detail below.


Database tables
----------------------------------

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
----------------------------------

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
==================

Creating Records
-------------------

Step by step
................................................................................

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
-------------------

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
-------------------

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





SqlAlchemy
==================

This section repeats some of the subjects described above, but in greater detail and with more SqlALchem spcific information.



Creating Data
-------------------

Creating Tables
......................................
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
..................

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
-------------------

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