import qshot.programs.qube.arnold_info as arnf
from qshot.programs.qube.scripts import extract_jobinfo

def get_jobinfo(job_ids):
	if isinstance(job_ids, (list, tuple)):
		job_ids = [job_ids[0]]
	else:
		job_ids = [job_ids]

	info = arnf.main(job_ids)
	if not info:
		return dict((k,'') for k in ('html','sourcepath','destpath'))

	job, info = info[0]

	# calling stiff all over the place. All this Qube stuiff needs a refactor,
	# so leave it for now
	text = extract_jobinfo.main([job])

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
            "<pre>{text}\n\n{more_text}</pre></div>").format(**text[0])
	return info