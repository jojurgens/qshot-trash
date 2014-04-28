import os
import time
import datetime as dt
from qshot.lib.qpath import Path
import qshot.lib.helpers as h
import qshot.edl.EDL as edl
import qshot.sql.find as find
#import qshot.shotlist as shotlist
tm = time.time()
from qshot.sql.model import Shot
import qshot.entities.version.version as qshot_version
print 'Import sql:', round(time.time()-tm, 3)

import qconfig.environment as qenv
CONFORM_SLATES = qenv.getenv('FEATURE')+'/pelle2/edit/reels/conform_slates/'


class ShotList(object):
	shots = {}
	def __init__(self, projectname='solan'):
		if not self.shots:
			self.shots = self.get_shots(projectname)

	def get_shots(self, projectname):
		tm = time.time()
		#seqnames = [('q%03d.0' % seqnum) for seqnum in REELS[reel]]
		#query = Shot.query().join(Version.shots).filter(Shot.id.in_(shot_ids))
		shots = Shot.find(Shot.projectname=='solan')#, Shot.seqname.in_(seqnames))
		print 'Query Shots:', round(time.time()-tm, 3)
		return shots

#shotlist = ShotList().shots

def get_edlfiles(projectname):
	if projectname=='pelle2':
		edl_dir = r'N:/pelle2/edit/reels/edl'
	else:
		edl_dir = r'N:/solan/editorial/reels/edl'

	if not os.path.exists(edl_dir):
		edl_dir = "C:/Users/joju/Google Drive/qScripts_jj2/qscripts/packages/qshot/resources/edl/pelle2"
	return Path(edl_dir).files('*.edl')# + '/reel_0%i.edl'%reel)


def get_edl(edlfile, shots=None, start_numbering=0):
	shotlist = ShotList()
	shots = shots or shotlist.shots
	shots = dict((s.code, s) for s in shots)
	cuts_with_shot = []
	cuts_missing_shot = []

	#edl_file = get_edlfile(reel)
	editlist = edl.EditList(edlfile)

	for cut in editlist:
		cut.number += start_numbering

		shotname = '_'.join(cut.clip_name.split('_')[:2]).lower()

		if '_' in cut.clip_name:
			shotname = '_'.join(cut.clip_name.split('_')[:2]).lower()
			#'_'.join(cut.clip_name.split('_')[:2]).lower()
			cut.CLIP_NUM_NAME = ('%04d - '%cut.number) + shotname
			#shotname = ('%04d'%cut.number) + '-{0}_{1}'.format(*cut.clip_name.split('_')).lower()
		else:
			shotname = ''
			cut.CLIP_NUM_NAME = ('%04d - '%cut.number) + cut.clip_name

		shot = shots.get(shotname)
		if shot:
			cut.SHOT = shot
			cuts_with_shot.append(cut)
		else:
			cut.SHOT = ''
			if cut.clip_name not in ('sync','first frame', 'last'):
				cuts_missing_shot.append(cut)
	return editlist#, cuts_with_shot, cuts_missing_shot



def extract(editlist):
	current_version = None
	current_version_path = ''
	extracted = []
	NO_VERSIONS = []
	for cut in editlist:
		try:
			data = _extract_cut(cut)
		except:
			data = False
			print 'ERROR', cut
		if data:
			extracted.append(data)
	return extracted

def _extract_cut(cut):
	data = {
	    'id': cut.number,
	    'projectname': 'solan',
	    'lines': '\n'.join(cut.lines),
	    'tasks': {},
	    'media': '',
	    'errors': '',
	    'type': '',
	    'render': '',
	    'snip_head': None,
	    'snip_tail': None,
	    'clip_name': ('%04d - '%cut.number) + cut.clip_name,
	    'edit_in':  int(cut.edit_in),
	    'edit_out': int(cut.edit_out),
	    'edit_in_tc':  str(cut.edit_in),
	    'edit_out_tc': str(cut.edit_out),
	    'edit_source_in':  int(cut.source_in),
	    'edit_source_out': int(cut.source_out),
	    'edit_source_in_tc':  str(cut.source_in),
	    'edit_source_out_tc': str(cut.source_out),
	    'length_edit': cut.edit_length
	}


	#if any([x in cut.clip_name.lower() for x in ('sync','first', 'last')]):
	if cut.clip_name.startswith('slate_'):
		data['media'] = r"N:\solan\editorial\reels\slates\%s" % cut.clip_name

		data.update({
	        'edit_source_in': 1,
	        'edit_source_out': 2,
	        'type': 'slate'
	    })

	if cut.SHOT:
		shot = cut.SHOT

		#shotdata = shot.extract()
		data['tasks'] = cut.SHOT.tasks
		if shot.versions:
			current_version = qshot_version.latest_version(shot.versions)
			if current_version is None:
				print cut.SHOT
				return False
			current_version_path = current_version.pathXX()

			data.update({
		        'media':       current_version_path,
		        'version':     current_version,
		        'version_in':  current_version.source_in,
		        'version_out': current_version.source_out,
		        'type':        'shot',
		        'render':       shot.conform,

		        # solan
		        'shot_cut_in':    current_version.source_in,
		        'shot_cut_out':   current_version.source_out,
		        'length_shot':    shot.cut_duration,

		        'length_version': current_version.length,
		        'errors': ', '.join(current_version.errors),
		        'rendered':    h.time_pretty(dt.datetime.now() - current_version.newest,
		                                 False, h=False, m=False, s=False) + ' ago',
		    })
		else:
			NO_VERSIONS.append(shot.code)

		data.update({
	        'seqname':        shot.seqname,
	        'shotname':       shot.code,
	        #'shot_cut_in':    shot.cut_in,
	        #'shot_cut_out':   shot.cut_out,
	        'snip_head':      int(cut.source_in) - 1, # SOLAN!
	        'snip_tail':      shot.cut_duration - (int(cut.source_in) + cut.edit_length) - 1,
	        #'length_shot':    shot.cut_duration,
	        'comments':       shot.comments_editorial
	    })
		data['footage_in'] = shot.cut_in  + data['snip_head']
		data['footage_out']= shot.cut_out - data['snip_tail']

		#if 'M2' in cut.__dict__

	if cut.M2 is not None:
		data['m2'] = cut.M2.fps
	else:
		data['m2'] = None


	# add any missing keys
	for k in ['seqname', 'shotname', 'rendered', 'version', 'version_in', 'errors', 'length_shot',
              'media', 'version_out', 'shot_cut_out', 'shot_cut_in', 'length_version',
              'snip_head', 'snip_tail', 'comments']:
		if k not in data:
			data[k] = None

	data['status'] = ''

	if not data['media']:
		data['status'] = 'missing'

	elif data['errors']:
		data['status'] = 'errors'

	elif data['tasks']:
		tasks_by_step = dict((t.step, t) for t in data['tasks'])
		comp_task = tasks_by_step['comp']
		if not comp_task:
			data['status'] = 'task unknown'

		if comp_task.status not in ('apr','omt'):
			data['status'] = 'unfin'

##			elif data['snip_head']>7 or data['snip_tail']<data['edit_source_out']-7:
##				data['status'] = 'trim'

	return data


##def make_pretty(cuts):
##	for c in cuts:
##		c['snip_head'] = (c['snip_head']

def main(reel):
	tm = time.time()
	if reel=='ALL': # hack
		edls = get_edlfiles()
		editlist = get_edl(edls[0], start_numbering=1000)
		editlist.extend(get_edl(edls[1], start_numbering=2000))
		editlist.extend(get_edl(edls[2], start_numbering=3000))
		editlist.extend(get_edl(edls[3], start_numbering=4000))
		editlist.extend(get_edl(edls[4], start_numbering=5000))
	else:
		editlist = get_edl(reel)

	extracted = extract(editlist)
	return extracted


def shotgun_csv(reelnum, edl):
	fuckshitter = get_edl(edl)
	shitfucked = extract(fuckshitter)
	print 'Name\tSequence\tShot\tReel In timecode\tReel Out timecode\tReel In frame\tReel Out frame\tEDL text'
	for s in shitfucked:
		#shotname = ''
		sedl = '\n'.join(s['lines'])
		#if s.get('SHOT') is not None:
		#	shotname = s['SHOT'].code
		shotname=s.get('shotname','') or ''
		sequence = shotname and shotname.split('_')[0] or ''
		print 'r{reelnum}_{num}\t{sequence}\t{shotname}\t{edit_in_tc}\t{edit_out_tc}\t{edit_in_fr}\t{edit_out_fr}\t{edl}'\
		      .format(reelnum = reelnum,
		              num = '%03d'%s['id'],
		              sequence=sequence,
		              shotname=shotname,
		              edit_in_tc=s['edit_in_tc'],edit_out_tc=s['edit_out_tc'],
		              edit_in_fr=int(s['edit_in']),edit_out_fr=int(s['edit_in']),
		              edl = s['lines']).replace('\n','<br>')

if __name__=='__main__':
	for i in range(2,6):
		shotgun_csv(i, r"N:\solan\editorial\reels\edl\solan_r0%i.edl"  % i)

	#print '\n'.join([str(c['m2']) for c in shitfucked])
