from __future__ import print_function
import os, sys
import pprint

SYNCPOINT_GROUP = 'TheNewJulija-2.2'

if __name__=='__main__':
	sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
	import _qube_bootstrap
	sys.path.pop(0)

	_qube_bootstrap.qshot_bootstrap()
	UPDATED_AFTER = _qube_bootstrap.fuck_this_shit(SYNCPOINT_GROUP, False)

from . import set_rendertask_status as rtask
from qshot import api
import qshot.sql.events as events



RENDER = {
    'conditions': [
        {
            'conditions': [['rendertype', 'startswith', 'render'],
                           ['rendertype', 'is_not', ('render_still', 'render_preview')]],
            'operator': 'all'
       },
       {
            'conditions': [['rendertype_override', 'startswith', 'render'],
                           ['rendertype_override', 'is_not', ('render_still', 'render_preview')]],
            'operator': 'all'
       }
   ],
   'operator': 'any'
   }

COND_ALL = {
    'conditions': [
        ['updated_at', 'larger_or_equal', '2019-06-16'],
        ['status_override', 'is_not', 'ignore'],
        ['project_id', 'is', 1003],
        RENDER
    ]
}

class TheNewJulija(object):
	def __init__(self):
		all_tasks = api._fnd('Task', project_id=1003, step='slap')
		for t in all_tasks:
			t.OLD_STATUS = t.status
			if t.status not in ('apr','fin'):
				t.setattr('status', '')

		self.all_tasks = dict((t.shot_id, t) for t in all_tasks)
		self.rassfuck = {}

	def set_value(self, jobs, status):
		for j in jobs:
			task = self.all_tasks.get(j.shot_id)
			if task:
				self.rassfuck.setdefault(task.code, {'old': task.OLD_STATUS,
				                                     'task': task.id,
				                                     'new': None, 'jobs': []})
				self.rassfuck[task.code]['jobs'].append(j)

				if task.status=='apr':
					if status == 'view':
						if task.status_changed > j.timecomplete:
							#print('task.apr is newer than completed')
							continue
					elif task.status_changed > j.timesubmit:
						#print('task.apr is newer than submit')
						continue
					else:
						print('Override apr')

				##if status=='rdy' and task.OLD_STATUS in ('apr', 'fin', 'view'):
				##	#print('Ignore', task.code, status)
				##	status = task.OLD
				##	continue
				if task.OLD_STATUS != status:
					print('%s %s > %s/%s - %i/%s' % (task.code, task.OLD_STATUS,
				                                     task.status or 'none', status,
				                                     j['id'],j['name']))
				self.rassfuck[task.code]['new']=status
				task.setattr('status', status)


	def sync_renderjobs(self):
		##blocked = api._fnd('Renderjob', {'conditions':
		##	                            [['timesubmit', 'larger_or_equal', '2019-06-16'],
		##	                             ['status', 'is', 'blocked'],
		##	                             ['project_id', 'is', 1003],
		##	                             RENDER]})
		##self.set_value(blocked, 'rdy')

		##failed = api._fnd('Renderjob', {'conditions':
		##	                            [['timecomplete', 'larger_or_equal', '2019-06-16'],
		##	                             ['status', 'is', 'failed'],
		##	                             ['project_id', 'is', 1003],
		##	                             RENDER]})
		##self.set_value(failed, 'tfix')

		##killed = api._fnd('Renderjob', {'conditions':
		##	                            [['timecomplete', 'larger_or_equal', '2019-06-16'],
		##	                             ['status', 'is', 'killed'],
		##	                             ['project_id', 'is', 1003],
		##	                             RENDER]})
		##self.set_value(killed, 'smhld')

		self.completed = api._fnd('Renderjob', {'conditions':
	                                       [['timecomplete', 'larger_or_equal', '2019-06-16'],
	                                        ['status', 'is', 'complete'],
	                                        ['project_id', 'is', 1003],
	                                        RENDER]})
		self.set_value(self.completed, 'view')


		self.pending = api._fnd('Renderjob', {'conditions':
		                                      [['status', 'is', 'pending'],
		                                       ['project_id', 'is', 1003],
		                                       RENDER]})
		self.set_value(self.pending, 'pend')

		self.running = api._fnd('Renderjob',{'conditions':
		                                     [['status', 'is', 'running'],
		                                      ['project_id', 'is', 1003],
		                                      RENDER]})
		self.set_value(self.running, 'run')

		print('-'*100)
		changes = []
		for task, data in sorted(self.rassfuck.items()):
			if data['new']:
				if data['old'] != data['new']:
					changes.append('%s: %s > %s (%s)' % (task, data['old'], data['new'],
					                                  ','.join([j['status'] for j in data['jobs']])))
		if changes:
			print('CHANGES\n%s' % '\n'.join(changes))
			self.result = self.completed[0].commit()
			pprint.pprint(self.result['changed'])
		else:
			print('No changes')


	def check_old_tasks(self):
		already_checked = [t['task'] for t in self.rassfuck.values()]
		other_tasks = [task for (task_id, task) in self.all_tasks.items()
		               if task_id not in already_checked
		               and task.status not in (None, '', '', 'apr','view')]
		#print('\n'.join('{code}, {status}'.format(**t.__dict__) for t in other_tasks))
		other_tasks = list(self.all_tasks.values())

		##renderjobs = api._fnd('Renderjob', {'conditions':
	    ##                                    [['shot_id', 'is', [t.shot_id for t in other_tasks if t.shot_id]],
		##                                     RENDER]})
		renderjobs = api._fnd('Renderjob', {'conditions':
	                                        [['shot_id', 'is', [t.shot_id for t in other_tasks if t.shot_id]],
		                                     RENDER]})
		jobs_by_shot = {}
		for j in renderjobs:
			jobs_by_shot.setdefault(j.shot_id, [])
			jobs_by_shot[j.shot_id].append(j)

		for t in other_tasks:
			jobs = jobs_by_shot.get(t.shot_id)
			if jobs:
				jobstatuses = [j.status for j in jobs]
				if t.status=='run':
					if 'running' not in jobstatuses:
						jobstatuses
				elif t.status in ('pend', 'started'):
					if 'pending' not in jobstatuses:
						jobstatuses
				else:
					t


if __name__=='__main__':
	syncer = TheNewJulija()
	syncer.sync_renderjobs()
	#syncer.check_old_tasks()
	syncer


# -----------------------------------------------------------------------------
# -----------------------------------------------------------------------------
# -----------------------------------------------------------------------------



# RESULTING QUERY:
"""
SELECT `renderjob`.*
FROM   `renderjob`
WHERE  `renderjob`.retired = 0
       AND `renderjob`.updated_at >= '2019-06-16'
       AND ( `renderjob`.rendertype LIKE 'render%'
             AND `renderjob`.rendertype NOT IN (
                 'render_still', 'render_preview' )
              OR `renderjob`.rendertype_override LIKE 'render%'
                 AND `renderjob`.rendertype_override NOT IN (
                     'render_still', 'render_preview' ) )
ORDER  BY `renderjob`.code
"""

# Maybe something like this:

##test = [
##    ['updated_at', 'larger_or_equal', '2019-06-13'],
##    ['project_id', 'is', 1003],
##    ['id', 'is', 303164],
##    #[
##    #    'ANY', [
##    #        [
##    #            ['rendertype', 'startswith', 'render'],
##    #            ['rendertype', 'is_not', ('render_still', 'render_preview')]
##    #        ],
##    #        [
##    #            ['rendertype_override', 'startswith', 'render'],
##    #            ['rendertype_override', 'is_not', ('render_still', 'render_preview')]
##    #        ]
##    #    ]
##    #]
##]
##test2 = [
##    ['updated_at', 'larger_or_equal', '2019-06-16'],
##    ['ANY',
##     [[['rendertype', 'startswith', 'render'],
##       ['rendertype', 'is_not', ('render_still', 'render_preview')]],
##      [['rendertype_override', 'startswith', 'render'],
##       ['rendertype_override', 'is_not', ('render_still', 'render_preview')]]]]]
##
##oh_man__so_easy =  [
##    'updated_at larger_or_equal 2019-06-16',
##    ['ANY',
##     [['rendertype startswith render',
##       ['rendertype', 'is_not', ('render_still', 'render_preview')]],
##      ['rendertype_override startswith render',
##       ['rendertype_override', 'is_not', ('render_still', 'render_preview')]]]]]


# Silly billy: need to wrap whole thing in another condition instead of just
# passing filters = [['updated_at', 'larger_or_equal', '2019-06-16'], {'conditions' ...

##COND_ALL = {
##    'conditions': [
##        #['updated_at', 'larger_or_equal', '2019-06-16'],
##        ['project_id', 'is', 1003],
##        #['name', 'contains', 'q102.0_s006.0'],
##        {'conditions':
##         [
##             {
##                 'conditions': [['rendertype', 'startswith', 'render'],
##                                ['rendertype', 'is_not', ('render_still', 'render_preview')]],
##                 'operator': 'all'
##            },
##            {
##                 'conditions': [['rendertype_override', 'startswith', 'render'],
##                                ['rendertype_override', 'is_not', ('render_still', 'render_preview')]],
##                 'operator': 'all'
##            }
##        ],
##        'operator': 'any'
##        }
##    ]
##}

"""
q108.0_s016.0_slap pend > none/view - 301588/sabeltann q108.0_s016.0 - fg v003 full (arnold, Borja) (No linux)
q108.0_s016.0_slap pend > view/view - 301591/sabeltann q108.0_s016.0 - bg v003 full (arnold, Borja) (No linux)
q136.0_s010.0_slap wtg > none/view - 303640/sabeltann q136.0_s010.0 - green_diamond v002 full (arnold, Eilef)
q011.0_s001.0_slap pend > none/view - 297758/sabeltann q011.0_s001.0 - fg v001 full (arnold, Yifan.Hu)
q011.0_s003.0_slap pend > none/view - 297764/sabeltann q011.0_s003.0 - fg v001 full (arnold, Yifan.Hu)
q125.0_s001.0_slap wtg > none/view - 303702/sabeltann q125.0_s001.0 - fg v001 full (arnold, Eilef)
q149.0_s005.0_slap pend > none/view - 303473/sabeltann q149.0_s005.0 - fg v001 full (arnold, Yifan.Hu)
q149.0_s006.0_slap pend > none/view - 303476/sabeltann q149.0_s006.0 - fg v001 full (arnold, Yifan.Hu)
q027.0_s006.0_slap pend > none/view - 299130/sabeltann q027.0_s006.0 - vol v001 full (arnold, Borja)
q108.0_s017.0_slap pend > none/view - 301698/sabeltann q108.0_s017.0 - fg v001 full (arnold, Borja) (NO LINUX)
q136.0_s030.0_slap wtg > none/view - 289934/sabeltann q136.0_s030.0 - bg v001 [full] (arnold, raymond)
q136.0_s032.0_slap wtg > none/view - 289940/sabeltann q136.0_s032.0 - bg v001 [full] (arnold, raymond)
q108.0_s014.0_slap pend > none/view - 301538/sabeltann q108.0_s014.0 - fg v003 full (arnold, Borja)
q007.0_s017.0_slap wtg > none/view - 304100/sabeltann q007.0_s017.0 - fg v002 full (arnold, Borja)
q108.0_s014.0_slap pend > view/view - 301545/sabeltann q108.0_s014.0 - vol v003 full (arnold, Borja)
q035.0_s003.0_slap run > none/view - 297455/sabeltann q035.0_s003.0 - bg v002 full (arnold, Nimesh.Zala)
q018.0_s011.0_slap wtg > none/pend - 264965/sabeltann q018.0_s011.0 - bg v006 [full] (arnold, ola.haldor)
q018.0_s011.0_slap wtg > pend/pend - 264968/sabeltann q018.0_s011.0 - fg v004 [full] (arnold, ola.haldor)
q018.0_s007.0_slap wtg > none/pend - 264972/sabeltann q018.0_s007.0 - fg v001 [full] (arnold, ola.haldor)
q008.0_s005.0_slap wtg > none/pend - 304141/sabeltann q008.0_s005.0 - fg v001 full (arnold, Borja)
q018.0_s005.0_slap wtg > none/pend - 264975/sabeltann q018.0_s005.0 - fg v002 [full] (arnold, ola.haldor)
q008.0_s005.0_slap wtg > pend/pend - 304144/sabeltann q008.0_s005.0 - bg v001 full (arnold, Borja)
q018.0_s004.0_slap wtg > none/pend - 264978/sabeltann q018.0_s004.0 - fg v001 [full] (arnold, ola.haldor)
q008.0_s005.0_slap wtg > pend/pend - 304147/sabeltann q008.0_s005.0 - firelights v001 full (arnold, Borja)
q018.0_s004.0_slap wtg > pend/pend - 264981/sabeltann q018.0_s004.0 - bg v003 [full] (arnold, ola.haldor)
q008.0_s006.0_slap wtg > none/pend - 304150/sabeltann q008.0_s006.0 - fg v001 full (arnold, Borja)
q008.0_s006.0_slap wtg > pend/pend - 304153/sabeltann q008.0_s006.0 - bg v001 full (arnold, Borja)
q107.0_s002.0_slap wtg > none/pend - 264475/sabeltann q107.0_s002.0 - vol v001 [full] (arnold, ola.haldor)
q139.0_s014.0_slap wtg > none/pend - 283420/sabeltann q139.0_s014.0 - fg v004 [full] (arnold, ola.haldor)
q008.0_s006.0_slap wtg > pend/pend - 304156/sabeltann q008.0_s006.0 - vol v001 full (arnold, Borja)
q008.0_s010.0_slap wtg > none/pend - 304168/sabeltann q008.0_s010.0 - fg v001 full (arnold, Borja)
q008.0_s010.0_slap wtg > pend/pend - 304171/sabeltann q008.0_s010.0 - bg v001 full (arnold, Borja)
q008.0_s010.0_slap wtg > pend/pend - 304174/sabeltann q008.0_s010.0 - vol v001 full (arnold, Borja)
q008.0_s010.0_slap wtg > pend/pend - 304177/sabeltann q008.0_s010.0 - firelights v001 full (arnold, Borja)
q008.0_s011.0_slap wtg > none/pend - 304180/sabeltann q008.0_s011.0 - fg v001 full (arnold, Borja)
q008.0_s012.0_slap wtg > none/pend - 304186/sabeltann q008.0_s012.0 - fg v001 full (arnold, Borja)
q008.0_s012.0_slap wtg > pend/pend - 304189/sabeltann q008.0_s012.0 - vol v001 full (arnold, Borja)
q008.0_s012.0_slap wtg > pend/pend - 304192/sabeltann q008.0_s012.0 - fx v001 full (arnold, Borja)
q008.0_s013.0_slap wtg > none/pend - 304203/sabeltann q008.0_s013.0 - fg v001 full (arnold, Borja)
q029.0_s003.0_slap wtg > none/pend - 251979/sabeltann q029.0_s003.0 - char v002 [full] (arnold, raymond)
q008.0_s013.0_slap wtg > pend/pend - 304206/sabeltann q008.0_s013.0 - vol v001 full (arnold, Borja)
q008.0_s014.0_slap wtg > none/pend - 304213/sabeltann q008.0_s014.0 - fg v001 full (arnold, Borja)
q045.0_s007.0_slap wtg > none/pend - 297302/sabeltann q045.0_s007.0 - fg v003 full (arnold, raymond)
q008.0_s014.0_slap wtg > pend/pend - 304216/sabeltann q008.0_s014.0 - bg v001 full (arnold, Borja)
q008.0_s014.0_slap wtg > pend/pend - 304219/sabeltann q008.0_s014.0 - vol v001 full (arnold, Borja)
q008.0_s015.0_slap wtg > none/pend - 304225/sabeltann q008.0_s015.0 - fg v001 full (arnold, Borja)
q008.0_s015.0_slap wtg > pend/pend - 304228/sabeltann q008.0_s015.0 - bg v001 full (arnold, Borja)
q008.0_s015.0_slap wtg > pend/pend - 304231/sabeltann q008.0_s015.0 - firelights v001 full (arnold, Borja)
q008.0_s015.0_slap wtg > pend/pend - 304234/sabeltann q008.0_s015.0 - fx v001 full (arnold, Borja)
q008.0_s016.0_slap wtg > none/pend - 304237/sabeltann q008.0_s016.0 - fg v001 full (arnold, Borja)
q008.0_s016.0_slap wtg > pend/pend - 304240/sabeltann q008.0_s016.0 - bg v001 full (arnold, Borja)
q008.0_s016.0_slap wtg > pend/pend - 304243/sabeltann q008.0_s016.0 - vol v001 full (arnold, Borja)
q008.0_s017.0_slap wtg > none/pend - 304246/sabeltann q008.0_s017.0 - fg v001 full (arnold, Borja)
q008.0_s017.0_slap wtg > pend/pend - 304249/sabeltann q008.0_s017.0 - bg v001 full (arnold, Borja)
q008.0_s017.0_slap wtg > pend/pend - 304252/sabeltann q008.0_s017.0 - vol v001 full (arnold, Borja)
q008.0_s017.0_slap wtg > pend/pend - 304255/sabeltann q008.0_s017.0 - firelights v001 full (arnold, Borja)
q008.0_s017.0_slap wtg > pend/pend - 304258/sabeltann q008.0_s017.0 - fx v001 full (arnold, Borja)
q011.0_s004.0_slap run > none/pend - 297861/sabeltann q011.0_s004.0 - bg v001 full (arnold, Yifan.Hu)
q008.0_s018.3_slap wtg > none/pend - 304261/sabeltann q008.0_s018.3 - fg v001 full (arnold, Borja)
q008.0_s018.3_slap wtg > pend/pend - 304264/sabeltann q008.0_s018.3 - vol v001 full (arnold, Borja)
q008.0_s018.3_slap wtg > pend/pend - 304267/sabeltann q008.0_s018.3 - fx v001 full (arnold, Borja)
q008.0_s018.7_slap wtg > none/pend - 304278/sabeltann q008.0_s018.7 - fg v001 full (arnold, Borja)
q031.0_s028.0_slap wtg > none/pend - 252826/sabeltann q031.0_s028.0 - bg v001 [full] (arnold, borja)
q008.0_s019.0_slap wtg > none/pend - 304289/sabeltann q008.0_s019.0 - fg v001 full (arnold, Borja)
q008.0_s019.0_slap wtg > pend/pend - 304292/sabeltann q008.0_s019.0 - bg v001 full (arnold, Borja)
q008.0_s019.0_slap wtg > pend/pend - 304295/sabeltann q008.0_s019.0 - vol v001 full (arnold, Borja)
q008.0_s019.0_slap wtg > pend/pend - 304298/sabeltann q008.0_s019.0 - firelights v001 full (arnold, Borja)
q008.0_s019.0_slap wtg > pend/pend - 304301/sabeltann q008.0_s019.0 - fx v001 full (arnold, Borja)
q008.0_s021.0_slap wtg > none/pend - 304304/sabeltann q008.0_s021.0 - fg v001 full (arnold, Borja)
q008.0_s021.0_slap wtg > pend/pend - 304307/sabeltann q008.0_s021.0 - bg v001 full (arnold, Borja)
q045.0_s004.0_slap wtg > none/pend - 297141/sabeltann q045.0_s004.0 - fg v005 full (arnold, raymond)
q008.0_s021.0_slap wtg > pend/pend - 304310/sabeltann q008.0_s021.0 - vol v001 full (arnold, Borja)
q008.0_s021.0_slap wtg > pend/pend - 304313/sabeltann q008.0_s021.0 - firelights v001 full (arnold, Borja)
q008.0_s021.0_slap wtg > pend/pend - 304316/sabeltann q008.0_s021.0 - fx v001 full (arnold, Borja)
q008.0_s018.0_slap wtg > none/pend - 304319/sabeltann q008.0_s018.0 - fg v001 full (arnold, Borja)
q063.0_s001.0_slap wtg > none/pend - 251071/sabeltann q063.0_s001.0 - chars v004 [full] (arnold, borja)
q008.0_s020.0_slap wtg > none/pend - 304322/sabeltann q008.0_s020.0 - fg v001 full (arnold, Borja)
q008.0_s018.0_slap wtg > pend/pend - 304325/sabeltann q008.0_s018.0 - bg v001 full (arnold, Borja)
q063.0_s006.0_slap wtg > none/pend - 251077/sabeltann q063.0_s006.0 - chars v004 [full] (arnold, borja)
q008.0_s020.0_slap wtg > pend/pend - 304328/sabeltann q008.0_s020.0 - bg v001 full (arnold, Borja)
q063.0_s009.0_slap wtg > none/pend - 251080/sabeltann q063.0_s009.0 - chars v004 [full] (arnold, borja)
q008.0_s018.0_slap wtg > pend/pend - 304331/sabeltann q008.0_s018.0 - vol v001 full (arnold, Borja)
q063.0_s010.0_slap wtg > none/pend - 251083/sabeltann q063.0_s010.0 - chars v004 [full] (arnold, borja)
q008.0_s020.0_slap wtg > pend/pend - 304334/sabeltann q008.0_s020.0 - vol v001 full (arnold, Borja)
q063.0_s012.0_slap wtg > none/pend - 251086/sabeltann q063.0_s012.0 - chars v004 [full] (arnold, borja)
q063.0_s013.0_slap wtg > none/pend - 251089/sabeltann q063.0_s013.0 - chars v004 [full] (arnold, borja)
q063.0_s014.0_slap wtg > none/pend - 251092/sabeltann q063.0_s014.0 - chars v004 [full] (arnold, borja)
q008.0_s004.0_slap wtg > none/pend - 304114/sabeltann q008.0_s004.0 - vol v001 full (arnold, Borja)
q028.0_s001.0_slap wtg > none/pend - 267253/sabeltann q028.0_s001.0 - whitewater_layer v002 [full] (arnold, raymond)
q008.0_s004.0_slap wtg > pend/pend - 304117/sabeltann q008.0_s004.0 - firelights v001 full (arnold, Borja)
q008.0_s004.0_slap wtg > pend/pend - 304120/sabeltann q008.0_s004.0 - fx v001 full (arnold, Borja)
q008.0_s001.0_slap wtg > none/pend - 304123/sabeltann q008.0_s001.0 - bg v001 full (arnold, Borja)
q008.0_s001.0_slap wtg > pend/pend - 304126/sabeltann q008.0_s001.0 - vol v001 full (arnold, Borja)
q107.0_s002.0_slap wtg > pend/run - 264469/sabeltann q107.0_s002.0 - bg v001 [full] (arnold, ola.haldor)
q107.0_s001.0_slap wtg > none/run - 264472/sabeltann q107.0_s001.0 - vol v001 [full] (arnold, ola.haldor)
q008.0_s011.0_slap wtg > pend/run - 304183/sabeltann q008.0_s011.0 - vol v001 full (arnold, Borja)
q031.0_s029.0_slap wtg > none/run - 252991/sabeltann q031.0_s029.0 - fg v003 [full] (arnold, henrik.linnes)
q031.0_s035.0_slap wtg > none/run - 254533/sabeltann q031.0_s035.0 - fg v004 [full] (arnold, henrik.linnes)) [34.4/35429]
q031.0_s035.0_slap wtg > run/run - 254546/sabeltann q031.0_s035.0 - fg v004 [full] (arnold, henrik.linnes)) [34.4/35429]
q018.0_s001.0_slap wtg > none/run - 267937/sabeltann q018.0_s001.0 - fg v006 [full] (arnold, borja)
q100.0_s005.0_slap wtg > none/run - 275122/sabeltann q100.0_s005.0 - fg v004 [full] (arnold, raymond)) [29.5/30505]
q013.0_s001.0_slap wtg > none/run - 250344/sabeltann q013.0_s001.0 - monkeys v001 [full] (arnold, borja) QFILE02
q008.0_s004.0_slap wtg > pend/run - 304108/sabeltann q008.0_s004.0 - fg v001 full (arnold, Borja)
q008.0_s004.0_slap wtg > run/run - 304111/sabeltann q008.0_s004.0 - bg v001 full (arnold, Borja)
"""