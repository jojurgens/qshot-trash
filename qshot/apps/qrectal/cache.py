import os
import pprint
from qshot import sdict
from qshot.apps.qrectal.api_silliness import rest_match
CACHE_DIR = os.path.join(os.path.dirname(__file__), '_cachefiles')

from qshot.apps.qrectal._cachefiles.calendar import CALENDAR
from qshot.apps.qrectal._cachefiles.staff import STAFF
from qshot.apps.qrectal._cachefiles.stages import STAGES, STATUSES, PoStage
from qshot.apps.qrectal._cachefiles.acts import ACTS

class _PROJECT_UID(sdict):
	def __init__(self):
		self.bukkene2 = 'f1c6b1c0-0c7d-402a-b5cb-ce2ed759ead1'
		self.sabeltann2 = '47dc5c51-83cc-4aae-b5f2-df1e703b13a9'
		self.fullgass = 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'
PROJECT_UID = _PROJECT_UID()

class _SEQTASK_ROOT(sdict):
	def __init__(self):
		self.bukkene2 = 'fae7d21e-bf37-420b-b0d3-0848aa4eb37b'
		self.sabeltann2 = '3b4f8d4c-de75-400a-a4a0-e24ec9cc27fe'
		self.fullgass = 'b2c17451-30c4-43cf-a0af-21427c5d25b8'
SEQTASK_ROOT = _SEQTASK_ROOT()


def get_acts():
	#acts = Task.query(filter=[["TASK.identifier", "regex", 'fullgass/sequences/.*']])
	acts2 = rest_match(
         'Task', [["identifier", "regex", 'fullgass/sequences/.*']], ['name']
     )
	# Convert to qshot naming
	acts3 =  {act['name'].lower().replace(' ', ''): act['uuId'] for act in acts2}
	return acts3

def write_cache(what):
	if what == 'acts':
		data = get_acts()
	with open(CACHE_DIR + '/acts.py', 'w') as f:
		text = f"{what.upper()} = {pprint.pformat(data)}"
		f.write(text)

if __name__ == '__main__':
	write_cache('acts')

