if __name__=='__main__':
	import os,sys,imp, time
	# ------------------------------------------------------------------------------
	# set sys.path
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	# ------------------------------------------------------------------------------

	from qshot import Path
	PYRRC = r"C:\Python26_x64\Lib\site-packages\PyQt4\pyrcc4.exe"
	if not os.path.exists(PYRRC):
		PYRRC = r"C:\Python27\Library\bin\pyrcc5.exe" # Anaconda install location

	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)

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