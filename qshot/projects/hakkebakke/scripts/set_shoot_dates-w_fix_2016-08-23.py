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
qshot.LoggedInUser.set_user('qshot sm_shoot_dates')
import qshot.sql.events
#qshot.sql.events.NO_EVENTS = True

import qshot.api.find as api_find
import qshot.sql.model as m
PRINT = True

LINKED = {'Task': {'conditions': [{'conditions': [
                                         ['status', 'is', ['ip', 'apr', 'fin', 'hld', 'omt']],
                                         ['step', 'is', 'shoot'],
                                         ['projectname', 'is', u'hakkebakke'],
                                         ['link_type', 'is', 'Shot']],
                          'operator': 'and'}],
          'operator': 'all'}}

IDENTICAL = []
def take_set_shoot_dates(take):
	"""extract start and end of take shooting based on age of files"""
	versions = [v for v in take.versions if v.step=='shoot' and not v.retired]
	if not versions:
		PRINT('    take %s has no versions' % take.code)
		return None, None
	if len(versions)==2:
		# Trashy fix for cases where we have registered two identical versions
		for k in ('take_id','shot_id','oldest','newest','size','status','source_in','source_out',
		          'path_base','path_root','step','layer','shotname','seqname','master','rotate',
		          '_filetypes'):
			if versions[0][k] != versions[1][k]:
				identical = False
				print '    FAEN TA DETTE DA', take
				return None, None
			IDENTICAL.append(take.versions)
			print '   REMOVE DUPE', take
			#versions[1].retired=1
	elif len(versions)!=1:
		PRINT('    take %s has more than one shoot version' % take.code)
##		print take, versions
		return None, None

##	shoot_oldest = sorted(shoot_versions, key=lambda v: v.oldest)
##	shoot_newest = sorted(shoot_versions, key=lambda v: v.oldest)
	if take.started != versions[0].oldest:
		take.started = versions[0].oldest
		print '      Set Take.started:  %s > %s' % (take, take.started)
	if take.status not in ('rdy','ip','hld','',None)\
	   and take.finished != versions[0].newest:
		take.finished = versions[0].newest
		print '      Set Take.finished: %s > %s' % (take, take.finished)
	return versions[0].oldest, versions[0].newest


STRF = '%Y-%m-%d %H.%M.%S'
def strf(date):
	if not date:
		return ''
	return date.strftime(STRF)

def PRINT(text):
	print text

def main():
	TM = time.time()
##	shots = api_find.find('Shot',
##	                      ['shoot_finished','is',None],
##		                  projectname='hakkebakke',
##		                  linked=LINKED,
##	                      goddamn_linked_task_cocksucker = True,
##		                  joinedload=['takes','tasks'])
	shots = api_find.find('Shot',
	                      projectname='hakkebakke',
		                  linked=LINKED,
	                      goddamn_linked_task_cocksucker = True,
		                  joinedload=['takes','tasks'])

	PRINT('Checking %i shots' % len(shots['records']))
	for shot in shots['records']:
		PRINT('\n%s\nDO SHOT %s' % (('-'*100),'%s' % shot.code))

		all_tasks = shot.tasks
		shoot_task = [t for t in shot.tasks if t.step=='shoot']
		if not shoot_task:
			if print_:
				PRINT('   No shoot task - skipping')
			continue

		shoot_task = shoot_task[0]
		take_dates = []
		tm = time.time()
		takes = api_find.find('Take', ['shots>Shot.id', 'is', [shot.id]],
			                  joinedload=['versions'],
			                  precommit=False)
		if not takes['records']:
			PRINT('    No takes - skip')
			continue

		if len(shot.takes) != len(takes['records']):
			PRINT('    takes mismatch')

		for take in takes['records']:
			start, end = take_set_shoot_dates(take)
			if (start, end) != (None,None):
				take_dates.append((start, take))
				take_dates.append((end, take))

		take_dates = sorted(take_dates)
		if take_dates:
			PRINT('    %s - %i takes (%s)'  % (shot.code, len(shot.takes), [t.code for t in shot.takes]))
			if strf(shot.shoot_started) != strf(take_dates[0][0]):
##				print '   - oldest  ',  strf(take_dates[0][0]), take_dates[0][1].code
##				print '   - started ', strf(shot.shoot_started)
				shot.shoot_started = take_dates[0][0]
				PRINT('    Set Shot.shoot_started:  %s > %s' % (shot, shot.shoot_started))

			if shoot_task.status in ('fin','apr') \
				        and strf(shot.shoot_finished) != strf(take_dates[-1][0]):
##				print '   newest  ',  strf(take_dates[-1][0]), take_dates[-1][1].code
##				print '   finished', strf(shot.shoot_finished)
				shot.shoot_finished = take_dates[-1][0]
				PRINT('    Set Shot.shoot_finished: %s > %s' % (shot, shot.shoot_finished))
			elif shoot_task.status in ('rdy','ip','hld') and shot.shoot_finished is not None:
				shot.shoot_finished = None
				PRINT('    Set Shot.shoot_finished: %s > %s' % (shot, shot.shoot_finished))
##			else: print 'Same end date: %s - %s/%s' % (shot, strf(shot.shoot_finished), strf(take_dates[-1][0]))
##			print '-'*80

	shots['records'][0].commit()
	PRINT('hey diddle diddle - %s sec' % round(time.time()-TM, 3))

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