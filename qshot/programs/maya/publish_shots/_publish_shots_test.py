from __future__ import print_function

import os,sys, time
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import datetime as dt
from random import randint
from copy import deepcopy
from . import publish_shots as pub
from . import report
from . import _publish_shots_mock as mock
import qshot.sql.helpers as sqh
from qshot.sql.model import Project, Sequence, Scene, Shot, User


ORIG_SHOTS = deepcopy(mock.SHOTS)
SHOW_EDIT_INOUT_CHANGES = False


def create_current_user():
	"""
	Create current user (qshot.LoggedInUser) so that tests running with an
	empty SqLite db won't fail.
	"""
	# fixme: this overlaps with _qshot_bootstrap.create_unittest_user

	os.environ['DONT_SET_USER'] = '1'
	if os.name=='nt':
		os.environ['USER'] = 'unittest-user'
	else:
		os.environ['USERNAME'] = 'unittest-user'

	import qshot
	import qshot.startup as startup
	qshot.USERNAME = 'unittest-user'
	startup.USERNAME = 'unittest-user'
	startup.LoggedInUser._USERNAME = 'unittest-user'

	if not User.find(User.login=='unittest-user', precommit=False):
		user = User(code='unittest-user',
					shortname='unittest-user',
					email='unittest-user@qvisten.no',
					login='unittest-user')
		user.add_to_session()
		startup.LoggedInUser._USER = user
	del os.environ['DONT_SET_USER']

def setup_shots():
	create_current_user()
	project = Project('publish_shots-%s' % dt.datetime.now())
	seq = Sequence('q666.0', project=project)
	scene = Scene('q666.0', project=project)

	for s in ORIG_SHOTS:
		shot = Shot(code=s['shotName'],
					project=project,
					sequence=seq,
					scene=scene,
					cut_in=s['startFrame'], cut_out=s['endFrame'],
					edit_in=s['sequenceStartFrame'], edit_out=s['sequenceEndFrame'])
		shot.add_to_session()
	Project.commit()
	os.environ['PROJECTNAME'] = project.code
	return project


def bootstrap(func):
	def wrapper():
		mock.SHOTS = deepcopy(ORIG_SHOTS)
		mock.DEBUG['scene'] = 'N:/knutsen2/footage/q666.0/anim/q666.0_anim.ma'
		setup_shots()
		func()
		mock.SHOTS = deepcopy(ORIG_SHOTS)
		mock.DEBUG['scene'] = 'N:/knutsen2/footage/q666.0/anim/q666.0_anim.ma'
	return wrapper

@bootstrap
def set_defaults():
	publisher = pub.mayaPublish(mock=False)
	publisher.update_db()

@bootstrap
def test_vanilla():
	publisher = pub.mayaPublish()

	assert publisher.report() == []
	assert publisher.changes == {}
	assert publisher.messages == {}
	assert [s.shotName for s in publisher._mayashots]==['q666.0_s001.0', 'q666.0_s002.0',
														'q666.0_s003.0', 'q666.0_s004.0']

	assert publisher.report() == []

@bootstrap
def test_new_shot(for_real=False):
	extra_shot = deepcopy(mock.EXTRA_SHOT)
	extra_shot['shotName'] = 'shot-%i' % randint(11111, 99999)
	mock.SHOTS.append(extra_shot)
	publisher = pub.mayaPublish(commit=False)

	assert [s[1].__class__.__name__
			for s in publisher.shots.values()] == ['Shot', 'Shot', 'Shot', 'Shot', '_PlaceHolder']
	assert publisher.messages == {}

	publisher.update_db()
	assert [s[1].__class__.__name__
			for s in publisher.shots.values()] == ['Shot', 'Shot', 'Shot', 'Shot', 'Shot']

	assert publisher.report() == ['Create 1 new shot: %s' % extra_shot['shotName']]


def test_new_everything():
	mock.SHOTS = deepcopy(ORIG_SHOTS)
	project = Project('publish_shots-%s' % dt.datetime.now())
	project.add_to_session(True)
	os.environ['PROJECTNAME'] = project.code
	publisher = pub.mayaPublish()
	assert publisher.messages=={}

	assert publisher.report() == [
		'Create sequence q666.0',
		'Create scene q666.0',
		'Create 4 new shots:\n    q666.0_s001.0, q666.0_s002.0, q666.0_s003.0, q666.0_s004.0\n']

	publisher.update_db()

	assert [x.code for x in project.sequences[0].scenes[0].shots] \
		   == ['q666.0_s001.0', 'q666.0_s002.0', 'q666.0_s003.0', 'q666.0_s004.0']
	mock.SHOTS = deepcopy(ORIG_SHOTS)

	assert publisher.report() == ['Create sequence q666.0',
								  'Create scene q666.0',
								  'Create 4 new shots:\n    q666.0_s001.0, q666.0_s002.0, q666.0_s003.0, q666.0_s004.0\n']


@bootstrap
def test_remove_from_scene():
	# pretend we have a new scene with first shot
	mock.SHOTS = mock.SHOTS[1:]
	#mock.DEBUG['scene'] = 'q666.0_MY_NEW_SCENE.ma'
	publisher = pub.mayaPublish(commit=False)
	assert not any(publisher.missing.values())
	assert not publisher.messages
	assert len(publisher.orphan_db_shots)==1

	assert publisher.report()[0] == """Some shots could no longer be found in this Maya scene:
q666.0_s001.0
If they have been deleted, please remove them in Qshot.
If they have been moved to another Maya scene, please
publish shots from that scene as well"""


@bootstrap
def test_link_to_new_scene():
	# pretend we have a new scene with first shot
	mock.SHOTS = [mock.SHOTS[0]]
	mock.DEBUG['scene'] = 'q666.0_MY_NEW_SCENE.ma'
	publisher = pub.mayaPublish(commit=False)
	assert publisher.missing['scene'] == 'q666.0_MY_NEW_SCENE'

	# wrong count in report!
	assert publisher.report() == [u'Create scene q666.0_MY_NEW_SCENE',
								  'Make 2 updates on 1 shot:\n',
								  'q666.0_s001.0',
								  '    Relink scene from q666.0 to q666.0_MY_NEW_SCENE']


#@bootstrap
def test_link_to_another_scene():
	project = setup_shots()
	mock.SHOTS = [deepcopy(ORIG_SHOTS[0])]
	mock.DEBUG['scene'] = 'q666.0_ANOTHER_SCENE.ma'
	new_scene = Scene('q666.0_ANOTHER_SCENE', project=project)
	new_scene.commit()
	publisher = pub.mayaPublish(commit=False)

	shot = Shot.find_one(Shot.code==mock.SHOTS[0]['shotName'],
						 Shot.project_id==project.id)
	assert publisher.missing['scene'] == None
	assert len(publisher.changes[shot.code])==1
	change = publisher.changes[shot.code][0]
	assert sorted(change.keys()) == ['attr', 'dbshot', 'maya_shot', 'new_value', 'old_value', 'operation']
	assert change['attr'] == 'scene'
	assert change['dbshot'] == shot
	assert change['old_value'] == shot.scene
	assert change['new_value'] == new_scene
	assert change['operation'] == 'link'

	assert publisher.report() == ['Make 2 updates on 1 shot:\n',
								  'q666.0_s001.0',
								  '    Relink scene from q666.0 to q666.0_ANOTHER_SCENE']
	mock.SHOTS = deepcopy(mock.SHOTS)
	mock.DEBUG['scene'] = 'N:/knutsen2/footage/q666.0/anim/q666.0_anim.ma'

FRAMENUM = [111111, 222222]
@bootstrap
def test_changed_cut(for_real=False):
	framenum = FRAMENUM.pop(0) #randint(1111111111, 9999999999)
	mock.SHOTS[0]['endFrame'] = framenum
	publisher = pub.mayaPublish()

	assert list(publisher.changes.keys()) == ['q666.0_s001.0']
	assert len(publisher.changes['q666.0_s001.0']) == 1

	wrongness = False
	for k, expect_value in {'attr': 'cut_out',
							'new_value': framenum,
							'old_value': 1012,
							'operation': 'change'}.items():
		if publisher.changes['q666.0_s001.0'][0][k] != expect_value:
			wrongness = True
			print('{k}=={v} - expected {expect_value}'
				  .format(v=publisher.changes['q666.0_s001.0'][0][k], **locals()))
	assert not wrongness

	assert publisher.messages == {u'q666.0_s001.0': ['Change cut_out from 1012 to %i' % framenum]}
	assert publisher.report() == ['Make 1 update on 1 shot:\n',
								  u'q666.0_s001.0',
								  '    Change cut_out from 1012 to %i' % framenum]


FRAMENUM2 = [111111, 222222]
@bootstrap
def test_changed_edit(for_real=False):
	framenum = FRAMENUM2.pop(0) #randint(1111111111, 9999999999)
	mock.SHOTS[0]['sequenceEndFrame'] = framenum
	publisher = pub.mayaPublish()

	assert list(publisher.changes.keys()) == ['q666.0_s001.0']
	assert len(publisher.changes['q666.0_s001.0']) == 1

	wrongness = False
	for k, expect_value in {'attr': 'edit_out',
							'new_value': framenum,
							'old_value': 11,
							'operation': 'change'}.items():
		if publisher.changes['q666.0_s001.0'][0][k] != expect_value:
			wrongness = True
			print('{k}=={v} - expected {expect_value}'
				  .format(v=publisher.changes['q666.0_s001.0'][0][k], **locals()))

	assert publisher.messages == {}
	publisher.report() == []

##def test_validateUniqueNames():
##	mock.SHOTS[1]['shotName'] = mock.SHOTS[0]['shotName']
##
##	try:
##		pub.mayaPublish()
##		raise RuntimeError('This should have raised pub.PublishShotsError')
##	except pub.PublishShotsError as err:
##		assert err.message=='Duplicate shot names'
##	mock.SHOTS = ORIG_SHOTS

import unittest
class TestPublishShots(unittest.TestCase):
	def set_defaults(self)              : set_defaults()
	def test_vanilla(self)              : test_vanilla()
	def test_changed_cut(self)          : test_changed_cut()
	def test_changed_edit(self)         : test_changed_edit()
	def test_remove_from_scene(self):     test_remove_from_scene()
	def test_new_everything(self)       : test_new_everything()
	def test_new_shot(self)             : test_new_shot()
	def test_link_to_new_scene(self)    : test_link_to_new_scene()
	def test_link_to_another_scene(self): test_link_to_another_scene()

if __name__=='__main__':
	set_defaults()
	test_vanilla()
	test_changed_cut()
	test_changed_edit()
	test_remove_from_scene()
	test_new_everything()
	test_new_shot()
	test_link_to_new_scene()
	test_link_to_another_scene()
	unittest.main()
