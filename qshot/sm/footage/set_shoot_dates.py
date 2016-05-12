import time
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
import qshot.api as api
qshot.LoggedInUser.set_user('qshot sm_shoot_dates')
import qshot.sql.events
import qshot.lib.helpers as h
#qshot.sql.events.NO_EVENTS = True

import qshot.api.find as api_find
import qshot.sql.model as m


LINKED = {'Task': {'conditions': [{'conditions': [
                                         ['status', 'is', ['ip', 'apr', 'fin', 'hld', 'omt']],
                                         ['step', 'is', 'shoot'],
                                         ['projectname', 'is', u'hakkebakke'],
                                         ['link_type', 'is', 'Shot']],
                          'operator': 'and'}],
          'operator': 'all'}}

def only_set_finished(attr):
	return attr is None

def take_set_shoot_dates(take, UPDATES):
	"""extract start and end of take shooting based on age of files"""
	versions = [v for v in take.versions if v.step=='shoot']
	if len(versions)!=1:
##		print take, versions
		return None, None, UPDATES
##	shoot_oldest = sorted(shoot_versions, key=lambda v: v.oldest)
##	shoot_newest = sorted(shoot_versions, key=lambda v: v.oldest)

	if only_set_finished(take.started) \
	   and take.started != versions[0].oldest:
		UPDATES.append(
		    ['Take', take.id, 'started', versions[0].oldest])
		print '      Set Take.started:  %s -- %s > %s' % (take.code, take.started, UPDATES[-1][3])
		if take.started and UPDATES[-1][3]:
			print '                  diff:  %s' % h.time_pretty((UPDATES[-1][3] - take.started))

		take.started = versions[0].oldest

	if only_set_finished(take.finished)\
	   and take.status not in ('rdy','ip','hld','',None)\
	   and take.finished != versions[0].newest:
		UPDATES.append(
		    ['Take', take.id, 'finished', versions[0].newest])
		print '      Set Take.finished: %s -- %s > %s' % (take.code, take.finished, UPDATES[-1][3])
		if take.finished and UPDATES[-1][3]:
			print '                  diff: %s' % h.time_pretty((UPDATES[-1][3] - take.finished))

		take.finished = versions[0].newest

	return versions[0].oldest, versions[0].newest, UPDATES


STRF = '%Y-%m-%d %H.%M.%S'
def strf(date):
	if not date:
		return ''
	return date.strftime(STRF)


def main():
	TM = time.time()
	UPDATES = []
	shots = api.find('Shot', project='hakkebakke')
##	                 ['shoot_finished','is','$NULL'],
##	                 project='hakkebakke',
##	                 linked=LINKED)

	# prefetch relatives, to avoid multiple queries on each shot and take
	shots.tasks
	shots.takes.versions
	assert '_tasks' in shots.__dict__
	assert '_takes' in shots.__dict__
	assert '_versions' in shots._takes.__dict__

	print 'Checking %i shots' % len(shots)
	for shot in shots:
		tm = time.time()
		shoot_task = [t for t in shot.tasks if t.step=='shoot']
		if not shoot_task:
##			raise Exception('shoot_task is None')
			continue
		if len(shoot_task)>1:
			raise Exception('More than one shoot_task')
		shoot_task = shoot_task[0]

		take_dates = []
		for take in shot.takes:
			start, end, UPDATES = take_set_shoot_dates(take, UPDATES)
			if (start, end) != (None,None):
				take_dates.append((start, take))
				take_dates.append((end, take))

		take_dates = sorted(take_dates)
		if take_dates:
			##print 'shot.code, len(shot.takes)
			if only_set_finished(shot.shoot_started) \
			   and strf(shot.shoot_started) != strf(take_dates[0][0]):
				##print '   oldest  ',  strf(take_dates[0][0]), take_dates[0][1].code
				##print '   started ', strf(shot.shoot_started)
				UPDATES.append(
				    ['Shot', shot.id, 'shoot_started', take_dates[0][0]])
				print 'Set Shot.shoot_started: %s -- %s > %s' % (shot.code, shot.shoot_started, UPDATES[-1][3])
				shot.shoot_started = take_dates[0][0]

			if only_set_finished(shot.shoot_finished)\
			   and shoot_task.status in ('fin','apr') \
			   and strf(shot.shoot_finished) != strf(take_dates[-1][0]):
				##print '   newest  ',  strf(take_dates[-1][0]), take_dates[-1][1].code
				##print '   finished', strf(shot.shoot_finished)
				UPDATES.append(
				    ['Shot', shot.id, 'shoot_finished', take_dates[-1][0]])
				print 'Set Shot.shoot_finished: %s -- %s > %s' % (shot.code, shot.shoot_finished, UPDATES[-1][3])
				shot.shoot_finished = take_dates[-1][0]

			elif shoot_task.status in ('rdy','ip','hld') and shot.shoot_finished is not None:
				UPDATES.append(
				    ['Shot', shot.id, 'shoot_finished', None])
				print 'Set Shot.shoot_finished: %s -- %s > NONE' % (shot, shot.shoot_finished)
				shot.shoot_finished = None
##			else: print 'Same end date: %s - %s/%s' % (shot, strf(shot.shoot_finished), strf(take_dates[-1][0]))
##			print '-'*80

	if UPDATES:
		api.batch_update2(UPDATES)
	else:
		print 'No changes'

	print 'hey diddle diddle', round(time.time()-TM, 3)

if __name__=='__main__':
	main()
"""
FIXME
q002.0_s004.0 3
   oldest   2014-08-29 17.03.41 q002.0_s004.0_Test_t1
   started  2014-09-01 16.07.20
   newest   2014-09-04 16.03.11 q002.0_s004.0_anim1_t1
   finished 2014-09-04 16.29.47



"""