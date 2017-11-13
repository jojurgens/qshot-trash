# from __future__ import division - let's not trisk this without testing carefully

"""
{'conditions': None,
 'fancyfilters': -666.12345000000005,
 'include_ids': None,
 'joinedload': [],
 'linked': {'Task': {'conditions': [{'conditions': [['status', 'is',  ['ip', 'apr', 'fin', 'hld']],
                                                    ['step', 'is', 'shoot'],
                                                    ['projectname', 'is', u'solan2'],
                                                    ['link_type', 'is', 'Shot']],
                                     'operator': 'and'}],
                     'operator': 'all'}},
 'project': u'solan2',
 'sequences': [{'code': u'q018.0',
                'id': 2357L,
                'old_name': None,
                'title': u'Plosen explanation'}],
 'text_search': u''}

# fancyfilters:
['shots>Shot.id', 'is', [21997]]
['tasks', 'join', [[status, is, ['ip', 'apr', 'fin', 'hld']],
                   [step, is, shoot],
                   ['projectname', 'is', u'solan2'],
                   ['link_type', 'is', 'Shot']]
"""
# ------------------------------------------------------------------------------
# set sys.path
import imp, os, sys, time
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot.api as api
import qshot.sql.model as m

def refresh_takes(projectname, in_progress=True, ignore_task_status=False):
	"""Batch script to run scan_scene on takes on disk and update status, frame
	length, etc"""
	if ignore_task_status:
		LINKED_ARGS = None
	else:
		if in_progress:
			statuses = ['apr', 'hld', 'ip', 'rdy']
		else:
			statuses = ['fin']

		LINKED_ARGS = {'Task': {'conditions': [{'conditions': [['status', 'is',  statuses],
		                                                       ['step', 'is', 'shoot'],
		                                                       ['projectname', 'is', projectname],
		                                                       ['link_type', 'is', 'Shot']],
		                                        'operator': 'and'}],
		                        'operator': 'all'}}
##	#print 'statuses',statuses
##	if in_progress == 2:
##		shots = api.find('Shot', projectname=projectname) # code='q019.0_s001.0',
##	else:
	shot_query = api.find('Shot',
	                      [['projectname','is',projectname]],
	                      qq_linked=LINKED_ARGS) # 2017-01
##	shot_query = api.QuerySet('Shot',
##	                          projectname = projectname,
##	                          qq_linked = LINKED_ARGS,
##	                          secret_argument = 'this comes from find.do_query')
	# Butt ugly hack - we need the full SqlQAlchemy objects here - at least for now
	import sqlalchemy
	query = shot_query._queryset.query.options(sqlalchemy.orm.joinedload('takes'))
	#del(shot_query)
	shots = query.all()

	for i, s in enumerate(shots):
		print 'Shot %i of %i: %s' % (i+1, len(shots), s.code)
		takes = sorted([t for t in s.takes], key=lambda x: x.code)
		for t in takes:
##			if t.status in ('Planned','planned',None,''):
##				continue
			print '   Take: ',t

			def do_it():
				import qshot.programs.dragon.scan_scene as scan
				scan.scan_takedir(None,
				                  database_records = {'project': s.project,
				                                      'shot': s,
				                                      'take': t},
				                  refresh_thumbnail = 'maybe',
				                  thumbnail_subprocess = False,
				                  housekeeping = True)

			if 'qshot-dev' in __file__ or 'qshot-stable-3-b30':
				do_it()
			else:
				try:
					do_it()
				except Exception as err:
					from qshot.lib.error_handling import stacktrace
					trace = stacktrace(err)
					print '\n'.join(trace)
					print repr(err)
					report_error()
	shots[0].commit() # probably redundant



def refresh_SPECIFIC_takes_2016(take_ids): # 3.0 only
	takes = m.Take.find(m.Take.id.in_(take_ids),
	                    joinedload=['shots'])
	for t in takes:
		if not t.shots:
			print 'ORPHAN', t
			continue
		if t.status in ('Planned','planned',None,''):
			continue
		print '   Take: ',t

		def do_it():
			import qshot.programs.dragon.scan_scene as scan
			scan.scan_takedir(None,
			                  database_records = {'project': t.project,
			                                      'shot': t.shots[0],
			                                      'take': t},
			                  refresh_thumbnail = 'maybe',
			                  thumbnail_subprocess = False,
			                  housekeeping = True)
		do_it()
	m.Take.commit()

def report_error():
	import _qshot_core as qs
	err = qs.ErrorLogger()
	err.report_rollbar_exception()

##if __name__=='__main__':
##	refresh_SPECIFIC_takes_2016([4335, 4449, 4483, 4494, 4499, 4506, 4508, 4520, 4540, 4542, 4543, 4547, 4584, 4598, 4656, 4658, 4683, 4691, 4751, 4762, 4770, 4773, 4775, 4779, 4783, 4784, 4789, 4794, 4806, 4813, 4859, 4869, 4953, 4978, 5016, 5025, 5048, 5058, 5068, 5081, 5090, 5114, 5118, 5123, 5131, 5140, 5144, 5148, 5152, 5156, 5174, 5176, 5183, 5186, 5191, 5192, 5193, 5197, 5199, 5211, 5217, 6189, 6190, 6206, 6213, 6218, 6222, 6249, 6251, 6260, 6265, 6275, 6278, 6282, 6292, 6293, 6299, 6318, 6334, 6335, 6336, 6349, 6361, 6389, 6394, 6396, 6397, 6398, 6401, 6408, 6410, 6411, 6419, 6426, 6442, 6450, 6452, 6458, 6469, 6473, 6533, 6538, 6568, 6578, 6580, 6582, 6584, 6586, 6596, 6604, 6607, 6618, 6620, 6622, 6624, 6625, 6629, 6638, 6640, 6641, 6642, 6643, 6644, 6645, 6646, 6648, 6650, 6652, 6653, 6654, 6655, 6656, 6657, 6658, 6659, 6660, 6661, 6662, 6663, 6664, 6665, 6666, 6667, 6668, 6669, 6670, 6671, 6672, 6673, 6674, 6675, 6676, 6677, 6678, 6679, 6680, 6681, 6682, 6683, 6684, 6686, 6687, 6688, 6690, 6691, 6692, 6693, 6694, 6695, 6696, 6698, 6699, 6700, 6701, 6702, 6703, 6704, 6705, 6706, 6707, 6708, 6709, 6710, 6712, 6713, 6714, 6715, 6716, 6717, 6718, 6719, 6720, 6721, 6722, 6723, 6724, 6725, 6726, 6727, 6728, 6729, 6730, 6731, 6732, 6733, 6734, 6735, 6736, 6737, 6738, 6739])
def main():
	import qshot,time
	#qshot.attach_rollbar(swallow_stdout=False)
	tm = time.time()
	qshot.LoggedInUser.set_user('qshot(refresh_takes) 9258')
	if len(sys.argv)==1:
		print ('Warning: not enough arguments, using defaults')
		projectname = 'solan3'
		in_progress = True
		ignore_task_status = False
	else:
		projectname = sys.argv[1]
		in_progress = sys.argv[2] in ('1','True')
		if len(sys.argv)>3:
			ignore_task_status = sys.argv[3] in ('1','True')
		else:
			ignore_task_status = False

	refresh_takes(projectname, in_progress, ignore_task_status=ignore_task_status)
	TM = int(time.time()-tm)
	if TM < 120:
		print 'Finished in %s seconds' % TM
	else:
		print 'Finished in %s minutes' % round(TM / 60, 1)

if __name__=='__main__':
	while 1:
		main()
		time.sleep(6000)