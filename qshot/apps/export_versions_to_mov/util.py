BATCH_ID = 31

def deadline_default_args(parser=None):
	if not parser:
		import argparse
		parser = argparse.ArgumentParser()

	pr = parser.add_argument_group('Deadline')
	pr.add_argument('-batch_id', type=int,
						help='Added to Deadline batch name')
	pr.add_argument('-dry_run',
						action='store_true',
						help='Run whole script without actially submitting anything to Deadline')
	pr.add_argument('-sleep',
						type=int,
						help=('Pause for n seconds after submitting, in order to give'
							  ' the user time to read what it says in the command prompt.'
							  ' If submit fails, window will remain open.'))

	#parser.add_argument_group('Deadline')
	pr.add_argument('-priority',
						type=int, default=50,
						help="Deadline job priority")
	#parser.description = 'Any arguments accepted by the Deadline plugin type can be added by passing them as --ArgName value'
	return parser

##def diff_jobs(job1, job2):
##	job1, job2 = good_job.copy(), bad_job.copy()
##	props1, props2 = job1.pop('Props'), job2.pop('Props')
##	plug1, plug2 = props1.pop('PlugInfo'), props2.pop('PlugInfo')
##	ignore = 'Name Date DateComp DateStart Mach SnglTskPrg _id Name SchdDate TskFailErr'.split(' ')
##
##	for name, data1, data2 in (
##		('JobInfo', job1, job2),
##		('Props', props1, props2),
##		('PlugInfo', plug1, plug2)):
##		namestr = name
##		for k in sorted(data1.keys()):
##			if k not in ignore:
##				if namestr:
##					print('%s\n%s' % (('-'*80), namestr))
##					namestr = ''
##				if data1[k] != data2[k]:
##					print('%s: %s / %s' % (k, data1[k], data2[k]))