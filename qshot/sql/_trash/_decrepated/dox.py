"""
Projects

Projects can be created from the API. When creating a project a workflow
schema must be provided. A workflow schema describes what statuses and types
should be used for this project. Due to the complexity of workflow schemas,
they cannot be created from the API.

Basic example of how to create a project:

"""
from qshot.sql.session import SESSION
import qshot.sql.model as m
#import qshot.core as qs

"""
By default, qshot will use a MySql server, but with these examples, we'll use
an in-memory SqLite database. This database only exists while the script is run,
and is not saved to disk.

The database connection is handled by qshot.sql.session. Usually, this is set up
automatically, but to create an SqLite database, we need to do this manually at
the very beginning of the script.

If a connection to the MySql server has already been established, we cannot
replace it.
"""
# Do the following first:
##import qshot.sql.config
##qshot.sql.config.DATABASE = 'sqlite'
##qshot.sql.config.IN_MEMORY = True

# now we're ready to start working

def create_project(code, product='', type='', technique='', **kwargs):
    kwargs.update(locals())
    kwargs.pop('kwargs')
    project = m.Project(**kwargs)
    SESSION.add(project)
    SESSION.commit()
    return project

project = create_project(code = 'my_project',
                         product = 'Tasty Chocolates',
                         type = 'commercial',
                         technique = '3d')
seq1 = create_seq('seq01', project=project)
seq2 = create_seq('seq02', project=project)
shots = []
for i in range(5):
    shots.append(create_shot('seq01_s00%i'%i, sequence=seq1))
for i in range(5):
    shots.append(create_shot('seq01_s00%i'%i, sequence=seq2))


##project = db.create_project(code = 'my_project',
##                            product = 'Tasty Chocolates',
##                            type = 'commercial',
##                            technique = '3d')
### or
##
##
### The easiest way to create a sequence or asset, is to do it from the project:
##seq = project.create_sequence('seq1')
##asset = project.create_asset('asset1')
##
### shots can be created on a sequence. They will be assigned to that sequence, and
### the project that the sequence belongs to, automatically
##for i in range(1,10):
##    seq.create_shot('s%i' % i)

'''
**Advanced usage:**

The above examples all use helper methods (``create_seq``, ``create_asset``,
etc) that take care of linking sequences to a project, shots to a sequence
and a project, and so on.

You can also create entities directly by using the entity classes, but then
you must make sure that you link them to a project and - if shots - a
sequence. When done, you must commit the data manually, in order to have it
written to the database:
'''

project = m.Project(code='my_project') # etc
seq = m.Sequence('seq1', project=project)
for i in range(1,10):
    m.Shot('s%i' % i, sequence=seq,  project=project)
project.session.add(project) # todo: auto add
project.session.commit() # todo: on Entity?

find_project = m.Project.find_one()
find_shots = m.Project.find()

'''
Finally, if you know SqlAlchemy and want to work directly with the session,
without any behind the scenes magic, you can do this by disabling auto
commit.::'''
import qshot.db.session
qshot.db.session.AUTO_COMMIT = False

# create a session, or use ``qshot.session.SESSION`` to use the default one
session = session.init()
project = qshot.Project(code='my_project') # etc
session.add(project)
session.commit()
# and so on


##Tasks
##
##Tasks need to have a type and a status. The statuses and types that can be used for a project is defined by its workflow schema.
##
##Basic example of how to create tasks:
##
##import ftrack
##
##project = ftrack.getProject('myproject')
##
###grab a task type from project workflow
##taskType = project.getTaskTypes()[0]
##
###grab a task status that is valid according to the workflow and task type
##taskStatus = project.getTaskStatuses(taskType)[0]
##
###create a task on the project
##project.createTask("my task",taskType,taskStatus)
##
###create a task on a shot
##myShot = ftrack.getShotFromPath(['myproject','myseq','myshot'])
##myShot.createTask("my shot task",taskType,taskStatus)