import os, time
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'
import unittest

import qshot
from  qshot import api
import qshot.sql.model as m
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test
import qshot.api.slate as sl
from qshot.api import sm_setup

import _setup_testdata
_setup_testdata.create_current_user()


class Test_Slate(unittest.TestCase):

	def _create_stuff(self, create_takes=True):
		project = m.Project('unittest-%i' % time.time())
		seq = m.Sequence('q001.0', project=project)
		shots = []
		takes = {}
		for i in range(0, 5):
			shotname = 'q001.0_s%03d.0' % i
			shot = m.Shot(shotname, project, sequence=seq)
			shots.append(shot)
			if create_takes:
				takes[shotname] = [m.Take('%s_take_%i' % (shotname, y),
										  shots=[shot], project=project)
								   for y in range(3)]

		project.add_to_session(commit=True) # required for test to work
		if create_takes:
			return project, shots, takes
		else:
			return project, shots

	def test_create(self):
		project, shots, takes = self._create_stuff()
		# group with shots 0 and 1
		slate1 = sl.create_slate2(project=project, shots=[shots[1], shots[0]])
		assert slate1.shortname == 'q1_s0-1'
		assert slate1.shots == [shots[0], shots[1]]
		assert shots[0].slates == [slate1]
		assert slate1.takecount == 6
		assert slate1.shots[0].slates == [slate1]

		slate2 = sl.create_slate2(project=project, shots=[shots[0], shots[2], shots[3]])
		assert slate2.shortname == 'q1_s0,2-3'
		assert slate2.shots == [shots[0], shots[2], shots[3]]
		assert shots[0].slates == [slate1, slate2]

	def test_create_resolve(self):
		project = m.Project('xx')
		seq = m.Sequence('q001.0', project=project)
		shots = [m.Shot('q001.0_s%03d.0'%i, project, sequence=seq)
				 for i in range(0, 10)]
		project.add_to_session(commit=True) # required for test to work

		# group with shots 0 and 1
		project_dict = qshot._entity_hash(project)
		shot_dicts = qshot._entity_hash([shots[1], shots[0]])
		slate1 = sl.create_slate2(project = project_dict,
								 shots = shot_dicts)
		assert slate1.project == project
		assert slate1.shots == [shots[0], shots[1]]

	def test_add_entities(self):
		m.Slate._API_UPDATE_SLATE = True
		project, shots, takes = self._create_stuff()
		#assets = m.Asset('billy', project=project), m.Asset('bobby', project=project)

		slate = sl.create_slate2(project=project, shots=[shots[0], shots[1]])
		assert slate.shots == [shots[0], shots[1]]
		assert slate.code == 'q001.0_s000.0'
		assert slate.name == 'q001.0_s000.0 s001.0'
		assert slate.takecount == 6

		sl.add_entities(slate, [shots[2]] + shots[2].takes)
		assert slate.code == 'q001.0_s000.0'
		assert slate.name == 'q001.0_s000.0 s001.0 s002.0'
		assert slate.takecount == 9
		assert slate.takenames == ('q001.0_s000.0_take_0,q001.0_s000.0_take_1,q001.0_s000.0_take_2,'
								   'q001.0_s001.0_take_0,q001.0_s001.0_take_1,q001.0_s001.0_take_2,'
								   'q001.0_s002.0_take_0,q001.0_s002.0_take_1,q001.0_s002.0_take_2')

		assert slate.shots == [shots[0], shots[1], shots[2]]
		takes_on_slate = sorted(slate.takes, key=lambda x: x.id)
		takes_on_shots = sorted(shots[0].takes + shots[1].takes + shots[2].takes, key=lambda x: x.id)
		assert takes_on_shots == takes_on_slate

		for s in slate.shots:
			assert s.slatenames == 'q001.0_s000.0'
			assert s.slates == [slate]

		# Replace entities
		sl.add_entities(slate, [shots[3], shots[3].takes[0]], replace=True)
		assert slate.shots == [shots[3]]
		assert slate.takes == [shots[3].takes[0]]
		assert slate.takecount == 1

		del m.Slate._API_UPDATE_SLATE

	def test_remove_entities(self):
		m.Slate._API_UPDATE_SLATE = True

		project, shots, takes = self._create_stuff()
		#shot0_takes = shots[0].takes
		shot1_takes = shots[1].takes
		slate = sl.create_slate2(project=project,
								shots=[shots[0], shots[1]])
		#slate.takes = shot0_takes + shot1_takes

		assert slate.shortname == 'q1_s0-1'
		assert slate.shots == [shots[0], shots[1]]
		#assert slate.takes == shot0_takes + shot1_takes
		#assert slate.takecount==6

		sl.remove_entities(slate, [shots[0]])# + shot1_takes)
		assert slate.shortname == 'q1_s1'
		assert slate.shots == [shots[1]]
		#assert slate.takes == shot1_takes

		del m.Slate._API_UPDATE_SLATE

	def test_assets_on_slates(self):
		m.Slate._API_UPDATE_SLATE = True

		project, shots = self._create_stuff(create_takes=False)
		chars = [m.Asset('bobby', type='char', project=project),
				 m.Asset('billy', type='char', project=project)]
		house   = m.Asset('house', type='set', project=project)
		kitchen = m.Asset('kitchen', type='set', project=project)
		city    = m.Asset('city', type='set', project=project)


		shots[0].assets = chars + [house]
		shots[1].assets = chars + [kitchen]
		shots[2].assets = chars + [kitchen, city]

		slate1 = sl.create_slate2(project=project, shots=[shots[0]])
		slate2 = sl.create_slate2(project=project, shots=[shots[0], shots[1]])
		slate3 = sl.create_slate2(project=project, shots=[shots[2]])

		assert slate1.assets == [house]
		assert slate1.assetnames == 'house'

		assert slate2.assets == [house, kitchen]
		assert slate2.assetnames == 'house,kitchen'

		assert slate3.assets == [city, kitchen]
		assert slate3.assetnames == 'city,kitchen'

		assert house.slates == [slate1, slate2]
		assert kitchen.slates == [slate2, slate3]
		assert city.slates == [slate3]

		sl.remove_entities(slate2, [shots[1]])
		assert slate2.assets == [house]
		assert slate2.assetnames == 'house'
		assert house.slates == [slate1, slate2]
		assert kitchen.slates == [slate3]

		sl.remove_entities(slate3, [shots[2]]) # this belongs to remove_entities test
		assert slate3.shots == slate3.assets == slate3.sequences == slate3.takes == []
		assert slate3.shotnames == slate3.seqnames == slate3.assetnames == slate3.takenames == ''
		assert city.slates == []

		del m.Slate._API_UPDATE_SLATE

	def test_shortname(self):
		assert 'q1_s1'          == sl._get_shortname(['q001.0_s001.0'])
		assert 'q1_s1-2'        == sl._get_shortname(['q001.0_s001.0', 'q001.0_s002.0'])
		assert 'q1_s1-2,10'     == sl._get_shortname(['q001.0_s001.0', 'q001.0_s002.0', 'q001.0_s010.0'])
		assert 'q1_s1,10'       == sl._get_shortname(['q001.0_s001.0', 'q001.0_s010.0'])
		assert 'q1_s1,10/q2_s1' == sl._get_shortname(['q001.0_s001.0', 'q001.0_s010.0', 'q002.0_s001.0'])
		print

	def test_code(self):
		assert 'q001.0_s001.0'               == sl._get_name(['q001.0_s001.0'])
		assert 'q001.0_s001.0 s002.0'        == sl._get_name(['q001.0_s001.0', 'q001.0_s002.0'])
		assert 'q001.0_s001.0 s002.0 s010.0' == sl._get_name(['q001.0_s001.0', 'q001.0_s002.0', 'q001.0_s010.0'])
		assert 'q001.0_s001.0 s010.0'        == sl._get_name(['q001.0_s001.0', 'q001.0_s010.0'])
		assert 'q001.0_s001.0 s010.0/q002.0_s001.0' \
			   == sl._get_name(['q001.0_s001.0', 'q001.0_s010.0', 'q002.0_s001.0'])

class Test_SlateCode(Test_Slate):

	def test_1_get_code_v1(self):
		project, shots, takes = self._create_stuff()
		code1 = sl._get_code_v1(project)
		slate1 = sl._create_slate_old(project=project, shots=[shots[1], shots[0]])
		assert code1 == slate1.code == 'slate_0001'
		assert sl._get_code_v1(project) == 'slate_0002'

	def test_1_get_code_v2(self):
		project, shots = self._create_stuff(create_takes=False)
		#code1 = sl._get_code_v2(project, shots)

		# Create slate w one shot
		slate_naming1 = sl._create_slate_old(project=project, shots=shots[1])
		slate2 = sl.create_slate2(project=project, shots=shots[1])
		assert slate_naming1.code == 'slate_0001'
		assert slate2.code == 'q001.0_s001.0'

		# Next name for a slate with this shot will have a one letter suffix
		slate3 = sl.create_slate2(project=project, shots=shots[1])
		assert slate3.code == 'q001.0_s001.0b'

		#assert sl._get_code_v2(project, [shots[1]]) == 'q001.0_s001.0b'

		# Now, add more shots to the slates
		# With old naming, code will remain the same
		sl.set_shots(slate_naming1, [shots[0], shots[1]])
		assert slate_naming1.code=='slate_0001'

		sl.set_shots(slate2, [shots[1]])
		assert slate2.code == 'q001.0_s001.0'

		sl.set_shots(slate2, [])
		assert slate2.code == 'Empty Slate'

		sl.set_shots(slate2, [shots[1]])
		assert slate2.code == 'q001.0_s001.0'

		sl.set_shots(slate2, [shots[1], shots[0]])
		assert slate2.code == 'q001.0_s000.0'

		# Set same shots on slate3 as on slate2
		sl.set_shots(slate3, [shots[1], shots[0]])
		assert slate3.code == 'q001.0_s000.0b'

		# Yet another slate
		slate4 = sl.create_slate2(project=project, shots=[shots[1], shots[0]])
		assert slate4.code=='q001.0_s000.0c'

		sl.set_shots(slate4, [shots[1], shots[0]])
		assert slate3.code == 'q001.0_s000.0b'

	def test_multi_code_old(self):
		project, shots = self._create_stuff(create_takes=False)
		slates = [
			sl.create_slate2(project, shots[0]),
			sl.create_slate2(project, shots[1]),
			sl.create_slate2(project, shots[1], code='bloodburger'),
			sl.create_slate2(project, shots[2]),
			sl.create_slate2(project, shots[2], code='slate_1001'),
			sl.create_slate2(project, shots[2]),
			sl.create_slate2(project, shots[2]),
			sl.create_slate2(project, shots[1], code='slate_1008.5'),
			sl.create_slate2(project, shots[1])]
		assert [s.code for s in slates] == ['q001.0_s000.0',
											'q001.0_s001.0',
											'bloodburger',
											'q001.0_s002.0',
											'slate_1001',
											'q001.0_s002.0b',
											'q001.0_s002.0c',
											'slate_1008.5',
											'q001.0_s001.0b']
	def test_multi_code_new(self):
		project, shots = self._create_stuff(create_takes=False)
		slates = [
			sl._create_slate_old(project, shots[0]),
			sl._create_slate_old(project, shots[1]),
			sl._create_slate_old(project, shots[1], code='bloodburger'),
			sl._create_slate_old(project, shots[2]),
			sl._create_slate_old(project, shots[2], code='slate_1001'),
			sl._create_slate_old(project, shots[2]),
			sl._create_slate_old(project, shots[2]),
			sl._create_slate_old(project, shots[1], code='slate_1008.5'),
			sl._create_slate_old(project, shots[1])]
		assert [s.code for s in slates] == ['slate_0001',
											'slate_0002',
											'bloodburger',
											'slate_0003',
											'slate_1001',
											'slate_1002',
											'slate_1003',
											'slate_1008.5',
											'slate_1004']

def _shotgroups_to_slates(projectname):
	shotgroups = m.Shotgroup.find(m.Shotgroup.projectname==projectname,
								  joinedload=['shots'])
	slates = []
	for i, gr in enumerate(shotgroups):
		shots = [s for s in gr.shots if not s.retired]
		if shots:
			print('%s (%i shots)' % (gr, len(shots)))
			slate = sl.create_slate(project=gr.project,
									shots=shots,
									shotgroup=gr,
									commit=False)
			slates.append(slate)
	slates[0].commit()

def _shots_to_slates(projectname):
	shots = m.Shot.find(m.Shot.projectname==projectname,
						joinedload=['sequence', 'takes', 'assets'])
	slates = []
	for i, s in enumerate(shots):
		if not s.shotgroup_id:
			if i % 100 == 0:
				print(s)
			slate = sl.create_slate(project=s.project,
									shots=[s],
									commit=False)
			slates.append(slate)
	slates[0].commit()


def create_empty_slate(shot_ids, name=''):
	shots = api.resolve('Shot', shot_ids)
	return sl.create_slate(shots[0].project, shots, name=name, auto_set_name=True)


##import qshot.sql.events
##qshot.sql.events.NO_EVENTS2 = False
##slates = m.Slate.find(joined_load=['shots'])
##for i, slate in enumerate(slates):
##	print(i, slate)
##	#slate.name = sl._get_name([s.code for s in slate.shots])
##	sl.set_shots(slate, slate.shots)
##m.Slate.commit()



class Test_LightSetup(unittest.TestCase):
	def _create_stuff(self):
		project = m.Project('unittest-%i' % time.time())
		seq = m.Sequence('q001.0', project=project)
		shots = []
		for i in range(0, 5):
			shotname = 'q001.0_s%03d.0' % i
			shot = m.Shot(shotname, project, sequence=seq)
			shots.append(shot)
		#assets = [
		#	m.Asset('garden', project=project),
		#	m.Asset('kitchen', project=project)]
		#project.commit()

		slates = [
			sl.create_slate(project, shots[0]),
			sl.create_slate(project, shots[1]),
			sl.create_slate(project, shots[2:])]

		project.add_to_session(commit=True) # required for test to work
		return project, seq, shots, slates

	def test_create_light_setup(self):
		project, seq, shots, slates = self._create_stuff()

		setup1 = sm_setup.create_light_setup(project, 'kitchen-day-v1', 'kitchen', 'day',
											 slates=slates[0], return_entity=False)
		setup2 = sm_setup.create_light_setup(project, 'garden-night-v1', 'garden', 'night',
											 slates=slates[1:], return_entity=False)

		assert setup1.slatenames=='slate_0001'
		assert setup2.slatenames=='slate_0002,slate_0003'
		assert setup2.seqnames=='q001.0'

		assert slates[0].smlightsetup==setup1
		assert slates[1].smlightsetup==setup2
		assert setup2.slates == [slates[1], slates[2]]

		sm_setup.add_entities(setup1, slates[2])
		assert setup1.slatenames=='slate_0003'

		sm_setup.add_entities(setup1, slates[0], replace=False)
		assert setup1.slatenames=='slate_0001,slate_0003'

		seq2 = m.Sequence('q002.0', project=project)
		shot_q2 = m.Shot('q002.0_s001.0', project, sequence=seq2)
		slates_q2 = sl.create_slate(project, shot_q2)

		setup_q2 = sm_setup.create_light_setup(project, 'garden-night-v2', 'garden', 'night',
											   version=2, slates=slates_q2,
											   return_entity=False)
		assert setup_q2.seqnames=='q002.0'
		sm_setup.add_entities(setup_q2, slates[1], replace=False)
		assert setup_q2.seqnames=='q001.0,q002.0'


def run():
	run_test(Test_LightSetup)
	run_test(Test_Slate)
	run_test(Test_SlateCode)

if __name__=='__main__':
	run()
##	else:
##		import qshot.sql.events
##		qshot.sql.events.NO_EVENTS2 = False
##		#_shotgroups_to_slates('kardemommeby')
##		#_shots_to_slates('kardemommeby')
##		shots = m.Shot.find(m.Shot.projectname=='kardemommeby', joinedload=['slates'])
##		count = 1
##		slates = []
##		for s in shots:
##			for slate in s.slates:
##				if slate not in slates:
##					slates.append(slate)
##				if not slate.code.startswith('xslate'):
##					slate.code = 'xslate_%04d' % count
##					count += 1
##		for slate in slates:
##			slate.code = slate.code.replace('x', '')
##		slate.commit()