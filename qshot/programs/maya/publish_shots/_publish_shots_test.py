from random import randint
from copy import deepcopy
import publish_shots as pub
import _publish_shots_mock as mock
import qshot.sql.helpers as sqh


ORIG_SHOTS = deepcopy(mock.SHOTS)

##def test_validateUniqueNames():
##	mock.SHOTS[1]['shotName'] = mock.SHOTS[0]['shotName']
##
##	try:
##		pub.mayaPublish()
##		raise RuntimeError('This should have raised pub.PublishShotsError')
##	except pub.PublishShotsError as err:
##		assert err.message=='Duplicate shot names'
##	mock.SHOTS = ORIG_SHOTS

def set_defaults():
	sqh.replace_sessions(print_=False, _log_warning=False)
	mayashots, publisher = pub.mayaPublish(mock=False)
	publisher.update_db()

def test_vanilla():
	sqh.replace_sessions(print_=False, _log_warning=False)
	#mayashots, publisher = pub.mayaPublish(mock=False)
	mayashots, publisher = pub.mayaPublish(mock=True)

##	assert publisher.changed == []
##	assert publisher.new == []
	assert [s.shotName for s in mayashots.shots]==['q666.0_s001.0', 'q666.0_s002.0',
												   'q666.0_s003.0', 'q666.0_s004.0']

def test_new_shot(for_real=False):
	sqh.replace_sessions(print_=False, _log_warning=False)
	extra_shot = deepcopy(mock.EXTRA_SHOT)
	extra_shot['shotName'] = 'shot-%i' % randint(11111, 99999)
	mock.SHOTS.append(extra_shot)
	mayashots, publisher = pub.mayaPublish(mock=not for_real)



def test_changed_cut(for_real=False):
	sqh.replace_sessions(print_=False, _log_warning=False)
	randnum = randint(1111111111, 9999999999)
	mock.SHOTS[0]['sequenceEndFrame'] = randnum
	mayashots, publisher = pub.mayaPublish(mock=not for_real)

##	assert publisher.changes.keys() == ['q666.0_s001.0']
##	assert len(publisher.changes['q666.0_s001.0']) == 1
##	for k, expect_value in {'attr': 'edit_out',
##							'new_value': randnum,
##							'old_value': 11,
##							'operation': 'change'}.items():
##		assert publisher.changes['q666.0_s001.0'][0][k] == expect_value
##
##	assert publisher.messages == {
##		'q666.0_s001.0': ['Change edit_out from 11 to %i' % randnum]}
	mock.SHOTS = ORIG_SHOTS

if __name__=='__main__':
	#set_defaults()
	test_vanilla()
	test_new_shot(for_real=False)
	test_changed_cut(for_real=False)

	#test_new_shot(for_real=True)
	#test_changed_cut(for_real=True)
	##test_validateUniqueNames()