CSV = """

"""

import os
os.environ['QSHOT_SQLITE'] = 'True'
import StringIO
import csv

from qshot.sql.model_sqlite import Project,Asset,Sequence,Shot,Task
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

def csv_to_dict(csvfile, strip_last=False, convert_int=True):
	#f = StringIO.StringIO(text.strip())
	strip_last = 1 if strip_last else 0
	data = []
	reader = csv.reader(open(csvfile))
	#with open(csvfile, 'r') as csvfile:
	#	reader = csv.reader(csvfile, delimiter='\t')
	rows = [row for row in reader]
	keys = rows[0]
	for y, row in enumerate(rows[1:]):
		if len(keys) != len(row)-strip_last:
			raise ValueError('Uneven length of row %i - keys: %i, row: %i - "%s"' \
			                 % (y+2, len(keys),len(row)-strip_last, '\t'.join(row)))
		data.append({})
		for i, k in enumerate(keys):
			value = row[i]
			if convert_int and value and all([x.isdigit() for x in value]):
				value = int(value)
			data[-1][k] = value
	return data

def csv_to_qshot():
	assetdata = csv_to_dict('csv_bunny/bbb_assets.csv', strip_last=True)
	seqdata   = csv_to_dict('csv_bunny/bbb_seqs.csv', strip_last=True)
	shotdata  = csv_to_dict('csv_bunny/bbb_shots.csv', strip_last=True)
	taskdata  = csv_to_dict('csv_bunny/bbb_tasks.csv', strip_last=True)

	project = Project('big_buck_bunny',
	                  name='Big Buck Bunny',
	                  status = 'Active',
	                  id=98)
	project.add_to_session()

	#tasks,assets,seqs,shots = [],[],[],[]
	for klass, data in [(Asset,assetdata), (Sequence, seqdata),
	                    (Shot,shotdata), (Task, taskdata)]:
		for row in data:
			entity = klass(**row)
			entity.add_to_session()
	Project.commit()

	pr_shots = project.shots
	pr_assets = project.assets
	tasks = Task.find(joinedload=['shot','asset'])
	return project

if __name__=='__main__':
	import time
	tm = time.time()
	project = csv_to_qshot()
	print 'Created Sqlite session with bunny entities in %s seconds' % round(time.time()-tm, 3)
	print 'project:', project
	print 'project session:', project._sa_instance_state.session
	print '-'*80
	import qshot.gui.main
	qshot.gui.main.main()

##ass = ['code','status', 'path_root', 'path_ref']
##rows = [ass]
##for x in assetdata:
##	line = []
##	for k in ass:
##		line.append(x[k])
##	rows.append(line)
##
##for line in rows:
##	print '\t'.join(line)