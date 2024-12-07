import os
import pprint
import projectal
from qshot import sdict
from qshot.programs.projectal.projectal_api import rest_match
CACHE_DIR = os.path.join(os.path.dirname(__file__), '_cachefiles')

from qshot.programs.projectal._cachefiles.calendar import CALENDAR
from qshot.programs.projectal._cachefiles.staff import STAFF
from qshot.programs.projectal._cachefiles.stages import STAGES, STATUSES, PoStage
from qshot.programs.projectal._cachefiles.acts import ACTS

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

def save_staff():
	""" ::
	  {'avatarRef': '00000000-0000-0000-0000-000000000000',
	  'bannerRef': '00000000-0000-0000-0000-000000000000',
	  'email': 'adrian.dalen@qvisten.no',
	  'endDate': '2024-06-30',
	  'firstName': 'Adrian',
	  'genericStaff': False,
	  'identifier': '1005',
	  'lastName': 'Dalen',
	  'name': 'Adrian Dalen',
	  'phones': [{'data': '+47 905 04 498', 'kind': 'mobile'}],
	  'position': 'Potet',
	  'resourceQuota': 1,
	  'staffType': 'Contractor',
	  'startDate': '1970-01-01',
	  'uuId': 'f2609852-402c-46c0-b14b-1fd1aecdd0f7'},
	"""
	skip = 'avatarRef,bannerRef,endDate,phones,resourceQuota,startDate'.split(',')
	staff = projectal.Staff.list(expand=True)
	staff2 = []
	for stf in staff:
		staff2.append({k: v for k, v in stf.items() if k not in skip})
	write_cache('Staff', sorted(staff2, key=lambda x: x['name']))
	write_cache('Staff', staff2)
	return staff2


def write_cache(what, data):
	with open(f'{CACHE_DIR}/{what.lower()}.py', 'w') as f:
		text = f"{what.upper()} = {pprint.pformat(data)}"
		f.write(f'# -*- coding: cp1252-*-\n\n{text}')

if __name__ == '__main__':
	save_staff()



