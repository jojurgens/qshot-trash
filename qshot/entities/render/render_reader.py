import qshot.programs.qube.arnold_info as arnf

def get_jobinfo(job_ids):
	info = arnf.main(job_ids, print_=False)
	if not info:
		return dict((k,'') for k in ('html','sourcepath','destpath'))

	job, info = info[0]
	package = job['package']

	info['job'] = job
	info['sourcepath'] = package.get('--input', package.get('# INPUT', package.get('# SOURCE', '')))
	info['destpath']   = package.get('--output', package.get('# OUTPUT', ''))
	if not info['destpath']:
		try:
			info['destpath'] = job['agenda'][0]['resultpackage']['outputPaths']
		except:
			pass

	info['html'] = ("<div style=color:rgb(220,220,220)>"
            "<pre>{text}\n\n{more_text}</pre></div>").format(**info)
	return info