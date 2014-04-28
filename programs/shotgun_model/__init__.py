from qshot.lib.dicts import sdict
import apps.shotgun as shotgun

config = sdict(
    MONGO_LOCALHOST = False,
    SHOTGUN_CACHE = True
)

#import time
#tm = time.time()
from sg_base import *
from schema import *

from entity_core_shotgun import *
from entities_shotgun import *
import entities_all as entities

entities.Project = Project
entities.Project = Project
entities.ProjectList = ProjectList
entities.Sequence = Sequence
entities.SequenceList = SequenceList
entities.Shot = Shot
entities.ShotList = ShotList

from query import *
from helpers import *

def all():
	glagg = globals().copy()
	for k in glagg.keys():
		if k.startswith('_'):
			del(glagg[k])
	#prinxt '\n'.join(sorted(glagg.keys()))
	for k in ('CLASSES Cunt STORE_QUERY_RESULTS all base cPickle cls config tm '
	          'time timer q typestr UserDict').split(' '):
		glagg.pop(k, None)
	return glagg

#prinxt "Import qBrain: %s seconds" % (round(time.time()-tm, 4) )