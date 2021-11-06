import os

def get_jobinfo(job_ids):
	# Import Qube stuff locally to avoid errors importing this module if Qube not available
	##from qshot.entities.render.qube._qb import ENABLE_QUBE
	##if not ENABLE_QUBE:
	##	return
	try:
		import qshot.entities.render.qube.extract_jobinfo as extract_jobinfo
		info = extract_jobinfo.main(job_ids)
	except:
		info = None
	if not info:
		return dict((k,'') for k in ('html','sourcepath','destpath'))

	info = info[0]
	job = info['job']
	package = job['package']

	info['job'] = job
	info['sourcepath'] = os.path.normpath(package.get('--input',
	                                        package.get('# INPUT',
	                                            package.get('# SOURCE', ''))))
	info['destpath']   = os.path.normpath(package.get('--output',
	                                            package.get('# OUTPUT', '')))
	if not info['destpath']:
		try:
			info['destpath'] = os.path.normpath(job['agenda'][0]['resultpackage']['outputPaths'])
		except:
			pass

	info['html'] = ("<div style=color:rgb(220,220,220)>"
            "<pre>{text}\n\n{more_text}</pre></div>").format(**info)
	return info