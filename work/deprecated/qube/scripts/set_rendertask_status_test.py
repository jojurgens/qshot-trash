from __future__ import print_function
import datetime as dt
#from set_rendertask_status import *
import qshot
from . import set_rendertask_status
from .set_rendertask_status import (QB_PEND, QS_RUN, QS_START, QS_PEND, QB_RUN,
                                   QB_COMPL, MAX_SYNCPOINT_OFFSET, QS_VIEW)

SYNCPOINT = dt.datetime.strptime('2018-04-10 00:00:01', '%Y-%m-%d %H:%M:%S')
SYNCPOINT = dt.datetime.now()


TESTDATA = {

    # Previously set to running in Qs, but now pending in Qube.
    # Some frames done, so set to Started
    (10, 'render'): [[{'name': 'r10', 'status': QB_PEND, 'complete': 10}],
                     { 'code': 't10', 'status': QS_RUN, 'expect': QS_START}],

    # Previously set to running in Qs, but now pending in Qube.
    # No frames done, so reset to Pending
    (11, 'render'): [[{'name': 'r11', 'status': QB_PEND}],
                     { 'code': 't11', 'status': QS_RUN, 'expect': QS_PEND}],

    # ToDo: What the heck to do when Qs status is set to rej. We will loose that status
    (12, 'render'): [[{'name': 'r12', 'status': QB_PEND}],
                     { 'code': 't12', 'status': 'rej', 'expect': 'rej'}],

    # Same with all approval statuses
    (13, 'render'): [[{'name': 'r13', 'status': QB_PEND}],
                     { 'code': 't13', 'status': 'apr', 'expect': 'apr'}],

    (14, 'render'): [[{'name': 'r14', 'status': QB_PEND}],
                     { 'code': 't14', 'status': 'apr', 'expect': 'apr'}],

    # ok., try a few more
    (20, 'render'): [[{'name': 'r20', 'status': QB_RUN}],
                     { 'code': 't20', 'status': 'wtg', 'expect': QS_RUN}],

    (21, 'render'): [[{'name': 'r21', 'status': 'killed'}],
                     { 'code': 't21', 'status': QS_PEND, 'expect': 'tfix'}],

    (22, 'render'): [[{'name': 'r22', 'status': 'failed'}],
                     { 'code': 't22', 'status': QS_RUN, 'expect': 'tfix'}],

    # Completed renders - if the task status is currently pend or run, and a
    # job has finished AFTER the last sync, we'll assume that the artist should
    # look at it. But only as long as the job was completed AFTER the last syncpoint
    # (with whatever offset we've allowed, in case the script was stopped temporarily)

    # within range
    (30, 'render'): [[{'name': 'r30', 'status': QB_COMPL,
                       'timecomplete': SYNCPOINT + dt.timedelta(MAX_SYNCPOINT_OFFSET)}],
                     { 'code': 't30', 'status': QS_RUN, 'expect': QS_VIEW}],

    # Completed too long after syncpoint
    (31, 'render'): [[{'name': 'r31', 'status': QB_COMPL,
                       'timecomplete': SYNCPOINT + dt.timedelta(MAX_SYNCPOINT_OFFSET+1)}],
                     { 'code': 't31', 'status': QS_RUN, 'expect': 'wtg'}],

    # Multiple jobs - one of which is okay
    (32, 'render'): [[{'name': 'r32a', 'status': QB_COMPL,
                       'timecomplete': SYNCPOINT - dt.timedelta(hours=24)},
                      {'name': 'r32b', 'status': QB_COMPL,
                       'timecomplete': SYNCPOINT + dt.timedelta(MAX_SYNCPOINT_OFFSET-1)},
                      {'name': 'r32c', 'status': QB_COMPL,
                       'timecomplete': SYNCPOINT + dt.timedelta(MAX_SYNCPOINT_OFFSET+1)}],
                     { 'code': 't32', 'status': QS_RUN, 'expect': QS_VIEW}],

    # Multiple jobs - none okay
    (33, 'render'): [[{'name': 'r33a', 'status': QB_COMPL,
                       'timecomplete': SYNCPOINT - dt.timedelta(hours=24)},
                      {'name': 'r33c', 'status': QB_COMPL,
                       'timecomplete': SYNCPOINT + dt.timedelta(MAX_SYNCPOINT_OFFSET+1)}],
                     { 'code': 't33', 'status': QS_RUN, 'expect': 'wtg'}],
}

y = 0
for x in TESTDATA.values():
	for j in x[0]:
		j['rendertype'] = 'RenderBender'
		j['id'] = y
		y += 1
	x[1]['projectname'] = 'kutoppen2'
	x[1]['b'] = 'b'

##class SetRenderStatusTest(set_rendertask_status.SetRenderStatus):
##	def update_task(self, value, task, jobs, dry_run=False, hello=''):
##		self.result.append([task, jobs, value])
##		ljust = max([len(t['code']) for t in self.taskdict.values()])
##		message = ('{code}.status = {old} > {new} - jobs: {jobs} (hello={hello}){comment}'
##		           .format(code = str(task['code']).rjust(ljust+2),
##		                   old = task['status'],
##		                   new = value,
##		                   jobs = ['{name}/{status}'.format(**x) for x in jobs],
##		                   comment = ' - %s' % task['comment'] if 'comment' in task else '',
##		                   hello = hello))
##		# Usually a unit test - we should do this with mocking or a subclass,
##		# but handle that later
##		if value != task['expect']:
##			print "ERROR {code} expected '{expect}', got '{0}'".format(value, **task)
##		else:
##			print message
##			task['result'] = value

if __name__=='__main__':
	class MockTask(qshot.sdict):
		setattr = qshot.sdict.__setattr__

		def commit(self):
			self

	renderjobs = dict((k, v[0]) for k, v in TESTDATA.items())
	taskdict   = dict((k, MockTask(v[1])) for k, v in TESTDATA.items())

	rstatus = set_rendertask_status.SetRenderStatus(SYNCPOINT, renderjobs, taskdict)
	rstatus.run()

	for key, task in sorted(taskdict.items()):
		if task.status != task.expect:
			print('%s - expected %s, got %s' % (key, task.expect, task.status))
	rstatus