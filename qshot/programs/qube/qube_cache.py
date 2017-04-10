import time
from qshot import Path
from qshot.sql.helpers import execute
QUBE_JOBFOLDER = r'\\qlib\Felles\IT\qman\logs\job\%s000\%s'

def extract_from_arnold_logs():
	"""Extract the *machine utilization* and *total peak* entries from Arnold logs"""
	jobs = execute("SELECT id FROM renderjob WHERE name LIKE '%arnold%'"
	               " AND peak IS NULL AND peak != -1")
	for i, job in enumerate(jobs):
		tm = time.time()
		id = job['id'] = job.pop('id')
		jobfolder = Path(QUBE_JOBFOLDER % (str(job['id'])[:3], job['id']))
		if jobfolder.exists():
			logs = Path(jobfolder).files('*.out')
			peaks = []
			cpu_use = []
			for log in logs:
				for line in log.lines():
					# I'm sure i should use a regex for this. But I'm just
					# too stupid to know how to use regex.
					if 'total peak' in line and not 'INFO: scanning logs' in line:
						peak = line.split('total peak')[1].strip()
						peaks.append(int(float(peak)))
					if '% machine utilization)' in line:
						use = line.split('(')[-1].strip().split('%')[0]
						use = float(use)
						if use>1:
							cpu_use.append(float(use))

			if peaks:
				job['peak'] = int(max(peaks))
				job['peaks_all'] = peaks
			else:
				job['peak'] = -1
				job['peaks_all'] = []

			if cpu_use:
				job['cpu_use'] = int(max(cpu_use))
				job['cpu_use_all'] = cpu_use
			else:
				job['cpu_use'] = -1
				job['cpu_use_all'] = []

			Path(jobfolder, 'qshot.pcl').write(job, pickle=True)
			statement = ("UPDATE renderjob SET peak={peak}, cpu_use={cpu_use} WHERE id={id}".format(**job))
			print '\n%i of %i - %s sec' % (i+1, len(jobs), round(time.time()-tm, 3))
			print '  ',jobfolder
			print '  ',statement
		else:
			statement = ("UPDATE renderjob SET peak=-1, cpu_use=-1 WHERE id={id}".format(**job))
		execute(statement)
	print 'Done'


if __name__=='__main__':
	extract_from_arnold_logs()