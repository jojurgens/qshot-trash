##import time
### ------------------------------------------------------------------------------
### set sys.path
##import os,sys,imp
##x = os.path.dirname(__file__)
##while os.path.basename(x) != 'qshot':
##	x = os.path.dirname(x)
##imp.load_module('startup', *imp.find_module('startup', [x])).startup()
### ------------------------------------------------------------------------------
##
##import qshot
##import qshot.api as api
##qshot.LoggedInUser.set_user('qshot sm_shoot_dates')
##import qshot.sql.events
##import qshot.lib.helpers as h
###qshot.sql.events.NO_EVENTS = True
##
##import qshot.api.find as api_find
##import qshot.sql.model as m
##
##
##LINKED = {'Task': {'conditions': [{'conditions': [
##                                         ['status', 'is', ['ip', 'apr', 'fin', 'hld', 'omt']],
##                                         ['step', 'is', 'shoot'],
##                                         ['projectname', 'is', u'solan3'],
##                                         ['link_type', 'is', 'Shot']],
##                          'operator': 'and'}],
##          'operator': 'all'}}
##
##
##
##def main():
##	api.find('Shot', project='solan3')
##	TM = time.time()
##	UPDATES = []
##	shots = fetch_shit()
##	print 'Checking %i shots' % len(shots)
##
##	for shot in shots:
##		tm = time.time()
##		shoot_task = [t for t in shot.tasks if t.step=='shoot']
##		if not shoot_task:
####			raise Exception('shoot_task is None')
##			continue
##		if len(shoot_task)>1:
##			raise Exception('More than one shoot_task')
##		shoot_task = shoot_task[0]
##
##		take_dates = []
##		for take in shot.takes:
##			start, end, take_updates = take_set_shoot_dates(take)
##			if take_updates:
##				UPDATES.extend(take_updates)
##
##			if (start, end) != (None,None):
##				take_dates.append((start, take))
##				take_dates.append((end, take))
##
##		take_dates = sorted(take_dates)
##		if take_dates:
##			take_first = take_dates[0]
##			take_last  = take_dates[-1]
##			##print 'shot.code, len(shot.takes)
##			if attr_is_none(shot.shoot_started) \
##			   and strf(shot.shoot_started) != strf(take_first[0]):
##				##print '   oldest  ',  strf(take_first[0]), take_first[1].code
##				##print '   started ', strf(shot.shoot_started)
##				UPDATES.append(
##				    ['Shot', shot.id, 'shoot_started', take_first[0]])
##				print 'Set Shot.shoot_started: %s -- %s > %s' % (shot.code, shot.shoot_started, UPDATES[-1][3])
##				shot.shoot_started = take_first[0]
##
##			if attr_is_none(shot.shoot_finished)\
##			   and shoot_task.status in ('fin','apr') \
##			   and strf(shot.shoot_finished) != strf(take_last[0]):
##				##print '   newest  ',  strf(take_last[0]), take_last[1].code
##				##print '   finished', strf(shot.shoot_finished)
##				UPDATES.append(
##				    ['Shot', shot.id, 'shoot_finished', take_last[0]])
##				print 'Set Shot.shoot_finished: %s -- %s > %s' % (shot.code, shot.shoot_finished, UPDATES[-1][3])
##				shot.shoot_finished = take_last[0]
##
##			elif shoot_task.status in ('rdy','ip','hld') and shot.shoot_finished is not None:
##				UPDATES.append(
##				    ['Shot', shot.id, 'shoot_finished', None])
##				print 'Set Shot.shoot_finished: %s -- %s > NONE' % (shot, shot.shoot_finished)
##				shot.shoot_finished = None
####			else: print 'Same end date: %s - %s/%s' % (shot, strf(shot.shoot_finished), strf(take_last[0]))
####			print '-'*80
##
##	if UPDATES:
##		api.batch_update2(UPDATES, commit_for_real=True)
##	else:
##		print 'No changes'
##
##	print '%i updates in %s sec' % (len(UPDATES), round(time.time()-TM, 3))
##
##
##def attr_is_none(attr): # was I planning to do more here? this is a completely pointless function
##	return attr is None
##
##def take_set_shoot_dates(take):
##	"""Extract start and end of take shooting based on age of files"""
##	take_updates = []
##	versions = [v for v in take.versions if v.step=='shoot']
##	if len(versions)!=1:
####		print take, versions
##		return None, None, take_updates
####	shoot_oldest = sorted(shoot_versions, key=lambda v: v.oldest)
####	shoot_newest = sorted(shoot_versions, key=lambda v: v.oldest)
##
##	if attr_is_none(take.started) \
##	   and take.started != versions[0].oldest:
##		take_updates.append(
##		    ['Take', take.id, 'started', versions[0].oldest])
##		print '      Set Take.started:  %s -- %s > %s' % (take.code, take.started, take_updates[-1][3])
##		if take.started and take_updates[-1][3]:
##			print '                  diff:  %s' % h.time_pretty((take_updates[-1][3] - take.started))
##
##		take.started = versions[0].oldest # pointless, since it's just an entity, but set it anyway
##
##	if attr_is_none(take.finished)\
##	   and take.status not in ('rdy','ip','hld','',None)\
##	   and take.finished != versions[0].newest:
##		take_updates.append(
##		    ['Take', take.id, 'finished', versions[0].newest])
##		print '      Set Take.finished: %s -- %s > %s' % (take.code, take.finished, take_updates[-1][3])
##		if take.finished and take_updates[-1][3]:
##			print '                  diff: %s' % h.time_pretty((take_updates[-1][3] - take.finished))
##
##		take.finished = versions[0].newest # pointless, since it's just an entity, but set it anyway
##
##	return versions[0].oldest, versions[0].newest, take_updates
##
##
##STRF = '%Y-%m-%d %H.%M.%S'
##def strf(date):
##	if not date:
##		return ''
##	return date.strftime(STRF)
##
##
##def fetch_shit():
##	TM = time.time()
##	shots = api.find('Shot', project='solan3')
####				['shoot_finished','is','$NULL'],
####				project='solan3',
####				linked=LINKED)
##	print '\n',len(shots), 'shots in', round(time.time()-TM, 3)
##
##	# prefetch relatives, to avoid multiple queries on each shot and take
##
####	tm = time.time()
####	print 'Fetch tasks'
####	_tasks = shots.tasks
####	print len(_tasks), 'tasks in', round(time.time()-tm, 3)
####	assert '_tasks' in shots.__dict__
####	__tasks10 = _tasks[:10]
##
##	tm = time.time()
##	print 'Fetch tasks 2'
##	_tasks = shots.fetch_tasks(step='shoot')
##	print len(_tasks), 'tasks in', round(time.time()-tm, 3)
##	assert '_tasks' not in shots.__dict__
##	__tasks10 = _tasks.data[:10]
##
##	tm = time.time()
##	print '\nFetch takes'
##	_takes = shots.takes
##	print len(_takes), 'takes in',  round(time.time()-tm, 3)
##
##	tm = time.time()
##	print '\nFetch takes.versions'
##	_versions = shots.takes.versions
##	print len(_versions), 'versions in',  round(time.time()-tm, 3)
##
##	#assert '_tasks' in shots.__dict__
##	assert '_takes' in shots.__dict__
##	assert '_versions' in shots._takes.__dict__
##
##	print 'Fetched whole shit in', round(time.time()-TM, 3)
##	return shots
##
##
##if __name__=='__main__':
##	main()
##"""
##FIXME
##q002.0_s004.0 3
##   oldest   2014-08-29 17.03.41 q002.0_s004.0_Test_t1
##   started  2014-09-01 16.07.20
##   newest   2014-09-04 16.03.11 q002.0_s004.0_anim1_t1
##   finished 2014-09-04 16.29.47
##
##
##
##"""