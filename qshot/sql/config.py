import os
AUTO_ADD = True
AUTO_COMMIT = True
DATABASE = 'mysql'
IN_MEMORY = True # sqlite only
SQLITE_PATH = os.path.dirname(__file__).replace('\\','/')+'/test.sqlite'

UNITTEST_SQLITE = True
UNITTEST_IN_MEMORY = True

PRINT_SESSION_ID = False

lazy_load = {
    #'Shot.tasks': 'select',

    'Shot.media': 'select',
    'Media.shot': 'select',

    'Version.media': 'select',
    'Media.version': 'select',

    'Shot.versions': 'select',
    'Version.shot': 'subquery',

    'Take.versions': 'select',
    'Version.take': 'select',

    'Sequence.versions': 'select',
    'Version.sequence': 'select',
}