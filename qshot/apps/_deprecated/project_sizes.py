from qshot import Path
from qshot.sql.model import Project
EXE = r'C:\Program Files\Key Metric Software\FolderSizes 6\FolderSizes.exe'
projectdir = r'\\qarchive01\archive\commercial_2012-13\Wenche'
outdir = projectdir.replace('\\archive\\', '\\archive\\qshot\\foldersizes_reports\\')


def fix_report_paths():
	projects = Project.find(Project.report.like('%qarchive%'))
	for pr in projects:
		pr.report = pr.report.replace(r'\\qarchive01\archive', 'R:').replace('\\','/')
		Project.commit()
#fix_report_paths()

#def get_outdir(

def unc_path(path):
	return path.replace('//','/').replace('/', '\\')\
	           .replace('R:','\\\\qarchive01\\archive')\
	           .replace('P:','\\\\qfile01\\commercial')\
	           .replace('N:','\\\\qfile01\\feature')

def go_baby(projects):
	exe = EXE
	for i, pr in enumerate(projects):
		if pr.path_root:
			projectdir = unc_path(pr.path_root)
			try:
				str(projectdir)
			except:
				print 'UNICODE ERROR', pr.code
				pr.report = 'unicode error'

			if Path(pr.path_root).exists():
				outdir = projectdir.replace(r'\\qfile01\commercial', r'\\qarchive01\archive\qshot\foldersizes_reports\P')\
				                   .replace(r'\\qfile01\feature', r'\\qarchive01\archive\qshot\foldersizes_reports\N')
				Path(outdir).mkdir()
				command = u'''"{exe}"  /path:"{projectdir}" /export:"{outdir}\\report.html|{outdir}\\report.csv|{outdir}\\report.xml" /exit'''
				command = command.format(**locals())

				try:
					import subprocess
					process = subprocess.Popen(command.format(**locals()))
					print process.communicate()
					pr.report = outdir
				except Exception as err:
					try:
						pr.report = repr(err)
					except:
						pr.report = 'Unknown Error'
		print '%iof %i - %s' % (i+1, len(projects), outdir)
		pr.commit()
	projects

def scan_projects():
	projects = Project.find(Project.path_root.like('P:%'),
	                        Project.report == None)
	go_baby(projects)
	projects = Project.find(Project.path_root.like('N:%'))
	go_baby(projects)

	from qshot import Path


def convert_reports():
	def do_convert_report(filepath):
		filepath = Path(filepath, 'report.html')
		if not filepath.exists():
			return
		htm = filepath.read()
		#file.rename(file.replace('report.html','report_orig.html'))
		htm = htm.split('table>')
		htm = 'table>'.join([htm[0],htm[2],htm[3],htm[4]])
		htm = htm.replace('<img src="report.jpg">','')
		htm = htm.replace('<h1>FolderSizes</h1>','<img src="report.jpg">')
		htm = htm.replace('<h2>','<br><br>').replace('</h2>','<br>').replace('<h4>','').replace('</h4>','<br><br>')
		htm = htm.replace('body{background:#FFF;',
			              'body{background:rgb(220,220,220);') # background grey
		htm = htm.replace('color:#666', 'color:rgb(20,20,20)') # text color
		htm = htm.replace('tbody th,thead th{background:#FFF',
			              'tbody th,thead th{background:darkGrey')
		##htm = htm.replace('#FFF;',
		##                  'rgb(210,210,210)') # table header and hover
		htm = htm.replace('#fafafb',
			              'color:rgb(20,20,20)') # huh
		##htm = htm.replace('color:#000',
		##                  'brown')
		Path(filepath.replace('report.html','report_qshot.html')).write(htm)


	from qshot.sql.model import Project
	projects = Project.find(Project.report!=None)
	for pr in projects:
		do_convert_report(pr.report)



def get_size_and_count(projects=None):

	def extract_size(htm):
		scansize = htm.split('<b>Total scan size: ')[1]
		scansize, x, unit = scansize.partition(' ')
		unit = unit.split('</b>')[0]
		scansize = scansize.replace(',','.')
		if unit=='KB':
			size = int(float(scansize)/1024)
		elif unit=='MB':
			size = int(float(scansize))
		elif unit=='GB':
			size = int(float(scansize)*1024)
		elif unit=='TB':
			size = int((float(scansize)*1024)*1024)
		#print project.code, size, '-', scansize, unit
		return size, scansize, unit

	def do_get(project):
		filepath = Path(project.report, 'report.html')
		if not filepath.exists():
			return
		htm = filepath.read()

		size, scansize, unit = extract_size(htm)

		count = htm.split('<b>Total files scanned: ')[1]
		count = count.split('</b>')[0]
		count = int(count.replace(',',''))

		project.size = size
		project.file_count = count


	if not projects:
		from qshot.sql.model import Project
		projects = Project.find(Project.report!=None)
	for pr in projects:
		do_get(pr)
	Project.commit()



if __name__=='__main__':
	#convert_reports()
	get_size_and_count()