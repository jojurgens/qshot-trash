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

A session represents a connection between the Python SqlAlchemy model and the
actual database, and owns all the objects that have been loaded or created.

Sessions are a fairly complex subject, but most of the time, you can leave
Qshot to handle the details. Qshot automatically creates one the moment you import
``qshot.sql.model``. Please read
http://docs.sqlalchemy.org/en/latest/orm/session_basics.html to learn more
about sessions.

SqlAlchemy objects are persistent, which means that when you fetch a shot
from the database, the `Shot` object representing that shot will *always*
remain the same as long as your script is running, and you're using the same
session. This means that if you fetch a record in several places, and then
update and commit it in one place, all other references to the shot are
updated immediately - since they're all pointing to the same Python object.
::

   >>> bunny = Project.find_one(Project.code=='big_buck_bunny')
   >>> shot_a = bunny.shots[0]
   >>> shot_a
   Shot(code='08_a-team_001', id=1757)
   >>>
   >>> shot_b = Shot.find_one(Shot.id==shot_a.id)
   >>> shot_b
   Shot(code='08_a-team_001', id=1757)
   >>>
   >>> shot_a is shot_b
   True
   >>> shot_a.description = 'Opening Shot'
   >>> shot_b.description
   'Opening Shot'

Even though we used different strategies above for getting hold of the shot,
the actual Python object that is returned is the same in each case.

.. NOTE::
   `qshot.api.Entity` instances - which act similarly to SlqAlchemy records,
   are *not* persistent - each time you fetch something from the database, you
   get a *new* instance that does not share any data with other instances of
   the same shot. That's simply too much work to implement at this point, sorry

The drawback with session persistence is that once a record has been fetched
from the database, it won't be updated with changes made in the database by
other users. This can be a problem in a long running session - if, for
example, you fetch a few shots when loading a scene in Maya, and use them in
a gui much later, the original database records for those shots may have been
changed by another user.

To ensure that the data is in sync with the database, call ``commit()``
explicitly on any object in the session. Once that is done, all changes made
to any object will be written to the database, and the objects in your
session will be updated with the latest data from the database. `commit()`
acts upon *all* members of the model, not just the specific object you call
it on.


Using the model
==================

Creating Records
-------------------

In order to create a new database record, you need to do the following:

  1. Instance one of the model classes
  2. Set values on any of its properties
  3. Add the instance to Qshot's default session
  4. Commit the session

Here's how to do it: ::

  >>> from qshot.sql.model_sqlite import *
  >>> project = Project(code='MyHappyProject')
  >>> project
  Project(name='MyHappyProject', code='MyHappyProject', id=None)
  >>> project.add_to_session()
  >>> project.commit()
  >>> project
  Project(name='MyHappyProject', code='MyHappyProject', id=1)

This is equivalent to executing this SQL statement: ::

.. code-block:: sql

   INSERT INTO `qshot3`.`project` (`code`, `status`, `description`)
    VALUES ('test_project', 'done', 'Our nice movie');

You can set additional properties after creating the instance. ::

   project.description='Our nice movie'
   project.status='In Progress'
   project.commit()x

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

    >>> from qshot.sql.model_sqlite import *
    >>> myproject = Project('test_project')
    >>> shot1 = Shot('shot1', project=myproject)
    >>>
    >>> shot2 = Shot('shot2')
    >>> shot2.project = myproject
    >>>
    >>> shot3 = Shot('shot3')
    >>> myproject.shots.append(shot3)
    >>>
    >>> myproject.add_to_session()
    >>> myproject.commit()
    >>>
    >>> myproject
    Project(name='test_project', code='test_project', id=1)
    >>> myproject.shots
    [Shot(code='shot1', id=1), Shot(code='shot2', id=2), Shot(code='shot3', id=3)]
    >>> shot1
    Shot(code='shot1', id=1)
    >>> shot1.project
    Project(name='test_project', code='test_project', id=1)

* **shot1**: We pass the project instance to ``Shot()``, which is all Qshot needs to set up the relationship.
* **shot2**: We set the ``project`` property on ``shot2`` to the ``Project`` instance.
* **shot3**: Here we append the shot to ``project``'s list of shots.

These different ways all have the same result - each shot is linked to `myproject`.

PS: In this case we only add *myproject* to the session. All the shots are
added to the session automatically, since they're all connected to
*myproject*.


Complete example
-------------------

More of the same, using what we've learned so far ::

   >>> from qshot.sql.model_sqlite import *
   >>> prj = Project('test', name='Test')
   >>> prj
   Project(name='Test', code='test', id=None)
   ...
   >>> # Create a few shots
   >>> shots = [Shot('s1'), Shot('s2')]
   >>> shots
   [Shot(code='s1', id=None), Shot(code='s2', id=None)]
   ...
   >>> # Add some assets
   >>> assets = [Asset('a1'), Asset('a2'), Asset('a3')]
   >>> assets
   [Asset(code='a1', id=None), Asset(code='a2', id=None), Asset(code='a3', id=None)]
   ...
   >>> # Link the shots and assets to the project
   >>> prj.shots = shots
   >>> prj.assets = assets
   >>> prj.shots
   [Shot(code='s1', id=None), Shot(code='s2', id=None)]
   ...
   >>> # Add the project to session and commit
   >>> prj.add_to_session()
   >>> prj.commit()
   ...
   >>> # Note that the project has now been assigned a primary key:
   >>> prj
   Project(name='Test', code='test', id=1)
   ...
   >>> # Since all assets and shots are connected to the project we just committed,
   ... # they have been added to the database automatically
   >>> shots
   [Shot(code='s1', id=1), Shot(code='s2', id=2)]
   >>> assets
   [Asset(code='a1', id=1), Asset(code='a2', id=2), Asset(code='a3', id=3)]
   ...
   >>> # Finally, link the first two assets to the first shot
   >>> shots[0].assets = [assets[0], assets[1]]
   ...
   >>> prj.shots[0].assets
   [Asset(code='a1', id=1), Asset(code='a2', id=2)]
   ...
   >>> assets[0].shots
   [Shot(code='s1', id=1)]
   ...
   >>> assets[1].shots
   [Shot(code='s1', id=1)]
   ...
   >>> assets[2].shots
   []
