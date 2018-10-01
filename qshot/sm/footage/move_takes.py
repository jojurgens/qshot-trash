import subprocess
#-------------------------------------------------------------------------------
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
#-------------------------------------------------------------------------------
import qshot
print 'Script:        ', __file__
print 'Python version:', sys.version
print 'Python exe:    ', sys.executable
print 'Qshot:         ', qshot
print '.'*80
from qshot import Path
import qshot.api._base as api
import qshot.programs.dragon.paths as takepaths

# Logging is off by default, since we use Qube
##ROBOCOPY_LOGGING = False

def move(projectname, seqname, shotname):
	shot = api.find('Shot', project=projectname, code=shotname,
	                joinedload=['takes']).records[0]
	shot_takes = [t for t in shot.takes if t.status.lower() not in ('omt','planned')]
	if not shot_takes:
		if shot.takes:
			raise Exception('All takes on shot %s have status Omit' % shotname)
		else:
			raise Exception('No takes on shot %s' % shotname)

	local_paths = takepaths.get_paths(projectname=projectname,
	                                  seqname=shot.seqname, shotname=shot.code,
	                                  local_shoot=True, machine=shot_takes[0].machine)
	servr_paths = takepaths.get_paths(projectname=projectname,
	                                  seqname=shot.seqname, shotname=shot.code,
	                                  local_shoot=False)
	local_dir = local_paths['scene_dir']

##	if ROBOCOPY_LOGGING:
##		log = servr_paths['scene_dir'] / 'robocopy.txt'
##		if not log.exists():
##			log.mkfile()
##		log =  #  /M /LOG+:{log}

	"""
	/E Include subdirectories
	/R:0 No retries
	/W:10 Wait time between retries (redundant when R:0)
	/NP - Dont show detailed progress
	"""
##	move = '/M'
	if not Path(local_dir).exists():
		raise OSError('Local shoot folder dopes not exist')

	command = 'Robocopy  "{local_dir}" "{servr_dir}" /E /R:0 /W:10 /NP'\
	    .format(local_dir = local_dir,
	            servr_dir = servr_paths['scene_dir'])

	process = subprocess.Popen(command, shell=True)
	print process.communicate()

	if not Path(servr_paths['scene_dir']).exists():
		raise OSError('Server folder does not exist')

# Compare contents of shoot machine and server. This causes problems with
# auto denoise, since take.xml may be changed due to it remaining open in
# DragonFrame, so disable for now
##	if not dirs_equal(local_dir, servr_paths['scene_dir']):
##		raise OSError('Source and target folders are different')
##	print 'Source and target folders are equal. Im so fucking happy now\n'

##	takes_in_localdir = get_takes_in_dir(local_dir)
##	if len(shot_takes) != len(takes_in_localdir):
##		shot
	for take in shot_takes:
		print 'Update take', take
		take.moved = True
##		take_length_on_disk = take.length_real
##		take_length_on_disk = take.length_xsheet
##		#take.
		for v in take.versions:
			print 'Update Path on',v
			print '   ',v.path_base
			paths = takepaths.get_paths(**take.extract())
			if v.step=='shoot':
				version_path_template = paths['exposure_dir'] + '/' + paths['frame_name']
				filetype = 'cr2'
			else:
				version_path_template = paths['exposure_dir'] + '_exr/' + paths['frame_name']
				filetype = 'exr'

			if Path(version_path_template % (0001, filetype)).exists():
				print '   ', v.code, v.step
				print '   ',v.path_base
				print '   > ',version_path_template
				v.path_base = version_path_template
				print '-'*80
			v.commit()


def submit_move_job(projectname, shotname):
	import sys, time, subprocess, uuid
	sys.path.insert(0, r'S:\pipeline\qscripts\qScripts_beta\qscripts')
	import apps.qube as qb
	sys.path.pop(0)
	this_file = __file__.replace('.pyc','.py').replace('qshot-dev','qshot')#hack
	args = {
		    'name': '%s move %s' % ([projectname,'hakke'][projectname=='hakkebakke'],
	                                shotname),
		    'cpus':          1,
		    'priority':      10,
		    'prod_show':     projectname,
	        'groups':        'sm',
		    'reservations':  'host.processors=1+,global.olof_palme=2',
	        'kind':          'robocopy',
		    'prototype':     'pyCmdline',
		    'package' : {
		        'cmdline':   '%s %s %s %s' % (qshot._PYTHON, this_file, projectname, shotname),
		        'prototype': 'pyCmdrange',
	            'qshot':     qshot.__detailed_version__,
	            'submitted_from': this_file + ' (03jkd02)',
	            'regex_errors': 'OSError*',
	            },
		}
	args = dict((k, str(v) if isinstance(v, unicode) else v) for k,v in args.items())
	args['package'] = dict((k, str(v) if isinstance(v, unicode) else v)
	                       for k,v in args['package'].items())

	job = qb.submit(args)
	print args
	print job
	return job


def dirs_equal(dir1, dir2, shallow=True):
	"""
	Compare two directories recursively. Files in each directory are
	assumed to be equal if their names and contents are equal.

	@param dir1: First directory path
	@param dir2: Second directory path
	@param shallow: If true, do comparison based solely on stat() information

	@return: True if the directory trees are the same and
	    there were no errors while accessing the directories or files,
	    False otherwise.
	"""
	import filecmp
	print 'compare %s\n        %s' % (dir1.replace('/','\\'), dir2.replace('/','\\'))
	dirs_cmp = filecmp.dircmp(dir1, dir2)
	if len(dirs_cmp.left_only)>0 or len(dirs_cmp.right_only)>0 or \
	   len(dirs_cmp.funny_files)>0:
		return False
	(_, mismatch, errors) =  filecmp.cmpfiles(
		dir1, dir2, dirs_cmp.common_files, shallow=shallow)
	if len(mismatch)>0 or len(errors)>0:
		return False
	for common_dir in dirs_cmp.common_dirs:
		new_dir1 = os.path.join(dir1, common_dir)
		new_dir2 = os.path.join(dir2, common_dir)
		if not dirs_equal(new_dir1, new_dir2):
			return False
	return True

##if __name__=='__main__':
##	LEFT = '\\\\Shoot10\\qvisten\\solan3\\shooting\\q602-0_s009-0.dgn'
##	RIGHT = u'G:/solan3/footage/q602.0/shots/q602.0_s009.0/take/q602-0_s009-0.dgn'
##	equal = dirs_equal(LEFT, RIGHT)
##	print 'dirs_equal',equal
##
##from qshot.lib.qpath import fastwalk
##
##left, right = [], []
##for root, dirs, files in fastwalk.fastwalk(LEFT):
##	files = [(root+'\\'+f, st) for f,st in files]
##	left.extend(files)
##
##for root, dirs, files in fastwalk.fastwalk(RIGHT):
##	files = [(root+'\\'+f, st) for f,st in files]
##	right.extend(files)



def beyond_compare(projectname, seqname, shotname, machine):
	if not seqname:
		seqname = shotname.split('_')[0] # qvisten
	local_paths = takepaths.get_paths(projectname, seqname, shotname,
	                                  local_shoot=True, machine=machine)
	servr_paths = takepaths.get_paths(projectname, seqname, shotname)
	local_dir = local_paths['scene_dir']
	servr_dir = servr_paths['scene_dir']#.replace('G:','W:')

	exe = r"C:\Program Files\Beyond Compare 4\BComp.exe"
	if not Path(exe).exists():
		exe = r"C:\Program Files (x86)\Beyond Compare 4\BComp.exe"
	if not Path(exe).exists():
		exe = r"C:\Program Files (x86)\Beyond Compare 3\BCompare.exe"
	if not Path(exe).exists():
		exe = r"G:\solan3\studio_testing\temp\Beyond Compare 3\BCompare.exe"
	if not Path(exe).exists():
		raise OSError(exe)

	command = r'"{exe}" "{local_dir}" "{servr_dir}"'.format(**locals())
	subprocess.Popen(command)


def get_takes_in_dir(path):
	path = Path(path)
	dirs = path.dirs()
	takes = []
	for d in dirs:
		if d.endswith('Tests'):
			continue
		take = takepaths.resolve_takedata_from_path(d)
		takes.append(take)
	return takes


if __name__=='__main__':
	#takes_by_week = get_takes_by_week()
	import sys
	import qshot.programs.dragon.paths as takepaths
	print 'sys.argv:', sys.argv
	if len(sys.argv)!=3:
		print 'sys.argv error!'
		print os.environ
		raise Exception('sys.argv error')
	projectname, shotname = sys.argv[1:]
	move(projectname, shotname.split('_')[0], shotname)



'''
"""
[[tasks>, is, [['apr', 'is', 'fin'],
                     ['step', 'is', 'shoot']],
 [shots>', 'is': [[]]]
"""
##shots = api.find('Shot',
##				  linked = {
##                      'Task': {'conditions': [
##                          {'conditions': [
##                              ['status', 'is', ['fin']],
##                              ['step', 'is', 'shoot'],
##                              ['projectname', 'is', u'solan2'],
##                              ['link_type', 'is', 'Shot']],
##                           'operator': 'and'}],
##                        'operator': 'all'}})
##tasks_by_week = {}
##for t in takes:
##	shot = t.shots[0]
##	tasks_by_week.setdefault(shot.shoot_week, [])
##	tasks_by_week[shot.shoot_week].append(s)

def get_takes_by_week():
	takes = api.find('Take',
		              projectname = 'solan2',
		              local_shoot = True,
		              moved = False,
		              status = 'Resized',
		              joinedload=['shots'])

	takes_by_week = {}
	#
	for t in takes.records:
		shot = t.shots[0]
		if shot.shoot_week is not None and shot.shoot_week > 0:
			takes_by_week.setdefault(shot.shoot_week, [])
			takes_by_week[shot.shoot_week].append(shot)
	return takes_by_week

#takes_by_week = get_takes_by_week()
# q045.0_s015.0 thumbnail fail
# resubmit q022.0_s003.0
# resubmit q092.0_s027.0

# q002.0_s009.0 ressize - refresh thumbnail : observe ROTATE

##def move(projectname, seqname, shotname, layer, takenum, machine):
##	args = locals().copy()
##	args.update(exposure_num = 1,
##	            dragon_only = False)

""" CHECK SHOTS BAABBA
from qshot.api.find import api.find, m
takes = api.find('Take', m.Take.status!='planned', project=projectname)
takes_by_shot = {}
for t in takes:
	takes_by_shot[t.shots[0].code

"""
'''