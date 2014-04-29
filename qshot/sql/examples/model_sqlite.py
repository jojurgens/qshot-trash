import qshot.sql.config
qshot.sql.config.DATABASE = 'sqlite'
qshot.sql.config.IN_MEMORY = True

from qshot.sql.model import *

# hack to start the session
#Project.find()