import time
import qshot
qshot.LoggedInUser.set_user('qshot sm_shoot_dates')
import qshot.sql.events
#qshot.sql.events.NO_EVENTS = True

import qshot.api.find as api_find
LINKED = {'Task': {'conditions': [{'conditions': [
                                         ['status', 'is', ['apr', 'fin']],
                                         ['step', 'is', 'shoot'],
                                         ['projectname', 'is', u'solan2'],
                                         ['link_type', 'is', 'Shot']],
                          'operator': 'and'}],
          'operator': 'all'}}

tm = time.time()
shots = api_find.find('Shot', code='q026.0_s015.0')
#                      linked=LINKED, joinedload=['takes'])
print 'shots', round(time.time()-tm, 3)

def take_get_shoot_dates(take):
	"""extract start and end of take shooting based on age of files"""
	versions = [v for v in take.versions if v.step=='shoot']
	if len(versions)!=1:
##		print take, versions
		return None, None
##	shoot_oldest = sorted(shoot_versions, key=lambda v: v.oldest)
##	shoot_newest = sorted(shoot_versions, key=lambda v: v.oldest)
	return versions[0].oldest, versions[0].newest

STRF = '%Y-%m-%d %H.%M.%S'
def strf(date):
	if not date:
		return ''
	return date.strftime(STRF)

for shot in shots['records']:
##	shot.shoot_approved = '%s / %s' % (shot.shoot_started, shot.shoot_finished)
	take_dates = []
	tm = time.time()
	takes = api_find.find('Take', ['shots>Shot.id', 'is', [shot.id]],
	                      joinedload=['versions'],
	                      precommit=False)
##	print 'takes', round(time.time()-tm, 3)

	for take in takes['records']:
		start, end = take_get_shoot_dates(take)
		if (start, end) != (None,None):
			take_dates.append((start, take))
			take_dates.append((end, take))
	take_dates = sorted(take_dates)
	if take_dates:
		print shot.code, len(shot.takes)
		if strf(shot.shoot_started) != strf(take_dates[0][0]):
			print '   oldest  ',  strf(take_dates[0][0]), take_dates[0][1].code
			print '   started ', strf(shot.shoot_started)
			shot.shoot_started = take_dates[0][0]
		else:
##			print 'Same start date: %s - %s/%s' % (shot, strf(shot.shoot_started), strf(take_dates[0][0]))
			pass
		if strf(shot.shoot_finished) != strf(take_dates[-1][0]):
			print '   newest  ',  strf(take_dates[-1][0]), take_dates[-1][1].code
			print '   finished', strf(shot.shoot_finished)
			shot.shoot_finished = take_dates[-1][0]
		else:
##			print 'Same end date: %s - %s/%s' % (shot, strf(shot.shoot_finished), strf(take_dates[-1][0]))
			pass
		print '-'*80
shots['records'][0].commit()

"""
FIXME
q002.0_s004.0 3
   oldest   2014-08-29 17.03.41 q002.0_s004.0_Test_t1
   started  2014-09-01 16.07.20
   newest   2014-09-04 16.03.11 q002.0_s004.0_anim1_t1
   finished 2014-09-04 16.29.47



"""