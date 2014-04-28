import os, time, datetime
import pprint
from copy import deepcopy
##import _dependencies.shotgun.config as sgconfig
##import _dependencies.shotgun as shotgun_api

from qshot.lib.dicts import sdict
from qshot.lib.qpath import Path
import qshot.lib.helpers as h


import apps.shotgun
SHOTGUN_ID = sgconfig.qcut()

import config as CONFIG
ShotgunError = CONFIG.ShotgunError


class Publish(object):
	keys = ('name', 'sequence', 'cut_in', 'cut_out', 'edit_in','edit_out',
	        'source_in','source_out', 'duration', 'sg', 'clip', 'imseq',
	        'updated_by', 'updated_at')

	def __init__(self, shots=None, data_file='', projectname='', seqname='',
	             test=False, logger=None, shots_disabled=None):
		self.shots = shots
		self.data_file = Path(data_file)
		self.test = test
		self.logger = logger
		self.projectname = projectname
		self.seqname = seqname
		self.shots_disabled = shots_disabled
		self.errors = []
		self.warnings = []
		self.orphans = []
		self.csv_path = Path(self.data_file.parent, 'shotgun', seqname+'.csv')
		self.shotgun_exporter = None

	def _get_class(self, name):
		if name=='CutListToShotgun':
			return CutListToShotgun

	def main(self):
		# assert that we can write to csv files
		self._assert_csv_is_writable(self.csv_path)
		if self.projectname=='solan':
			self._assert_csv_is_writable(self.csv_path.replace('shotgun', 'filmtracker'))

		self.shotgun_submit()
		self.write_csv(self.csv_path)
		if self.projectname=='solan':
			self.write_csv(self.csv_path.replace('shotgun', 'filmtracker'), True)
		if self.shotgun_exporter.summaries[-1]['request']:
			self.write_pyw()
		return self # shotgun_exporter.summaries[-1]

	def shotgun_submit(self):
		'''Updates and or creates shots in Shotgun. Also creates the sequence
		automatically.

		If ``test`` sets Shotgun status on each shot to ``omit``.

		Saves the Shotgun ids for each shot to a text file.
		Returns list of Shotgun code/id for each shot.
		'''
		# Import qCut Shotgun module delayed to save on startup time
		# Use absolute path in case someone has made the standard api available globally, grr
		#import qcut.shotgun as sg # delay to save some time

		CLASS = self._get_class('CutListToShotgun')
		self.shotgun_exporter = CLASS(
		                               shots = self.shots,
		                               projectname = self.projectname,
		                               seqname = self.seqname,
		                               test = self.test,
		                               logger = self.logger)

		self.shotgun_exporter.submit_shots()
		#self.shotgun_submit_result = self.shotgun_exporter.FUCK

		if self.logger:
			self.logger('Finishing', 95)

		shotgun_shots = self.shotgun_exporter.sg_shots

		sg_shots_by_name = dict([(s['code'], s) for s in shotgun_shots])
		cl_shots_by_name  = dict([(s['name'], s) for s in self.shots])
		cl_shots_disabled = dict([(s['name'], s) for s in self.shots_disabled])

		for code, sg_shot in sg_shots_by_name.items():#updated_at', 'updated_by
			if code in cl_shots_by_name:
				cl_shots_by_name[code].update({
					'sg': sg_shot['id'],
					'updated_at': sg_shot['updated_at'],
					'updated_by': sg_shot['updated_by']['name']})

		self.set_shots_disable(sg_shots_by_name, cl_shots_by_name)

		if self.logger:
			self.logger('Finishing', 95)

	def set_shots_disable(self, sg_shots_by_name, cl_shots_by_name):
		# look for shots in shotgun that dont exist in cutlist
		disable_shots = []
		for code, sg_shot in sg_shots_by_name.items():#updated_at', 'updated_by
			if code not in cl_shots_by_name \
		       and code not in self.shots_disabled:
##				self.warnings.append((
##			        'shotgun_shot_not_in_cutlist',
##			        ('Shot %s was found in Shotgun, but not in the current edit.' % sg_shot['code']),
##			        sg_shot
##			    ))

				print 'Shotgun orphan:', code

				disable_shots.append({
			        'entity_type': 'Shot',
			        'request_type': 'update',
			        'entity_id': sg_shot['id'],
			        'data': {'description': 'Not found in edit'}})

				self.orphans.append(sg_shot)

		if disable_shots:
			if self.logger:
				self.logger('Disabling Shotgun orphans', 70)

			result = self.shotgun_exporter.submit(disable_shots)

			summaries = self.shotgun_exporter.summaries[-1]

			count = h.plural(len(self.orphans), 'shot')
			names = ', '.join([s['code'] for s in self.orphans])
			was_where = ('was', 'were')[len(self.orphans)>1]
			summaries['submit_result_message'] += (
		        '\n\nDisabled %s in Shotgun that %s not found in this edit.\n(%s)')\
				% (count, was_where, names)

			summaries['disabled_shots'] = {
		        'request': self.orphans,
		        'submit_result': result,
		        'disable_shots': []
		    }


#import qsvn.svn
#qsvn.svn.Client().commit(sg_file, 'Auto commit by qCut')
#self.shotgun_result_message = self.shotgun_exporter.report()

	def write_csv(self, csv_path=None, filmtracker=False, keys=None):
		self._assert_csv_is_writable(csv_path)
		keys = keys or self.keys

		if filmtracker: # SOLAN ONLY
			keys = ('name', 'sequence', 'cut_in', 'cut_out', 'duration', 'sg',
			        'movie', 'imseq')

		text = ['\t'.join(keys)]

		for shot in self.shots:
			shot = shot.copy()
			row = []
			shot['sequence'] = self.seqname
			shot['movie'] = shot['clip']
			for k in keys:# and shot.get(k) is not None:
				value = str(shot.get(k, ''))
				if shot.get(k) is None:
					value = ''
				else:
					value = unicode(shot[k])
				row.append(value)
			text.append('\t'.join(row))

		text = '\n'.join(text)

		csv_path = csv_path or self.csv_path
		Path(csv_path).write(text)
		return text

	def _assert_csv_is_writable(self, csv_path):
		'''Ensure CSV isn't open in Excel/OpenOffice'''
		if Path(csv_path).exists():
			try:
				f = open(csv_path, 'w')
				f.close()
			except IOError as err:
				raise IOError('Can not write to %s. ' % csv_path +\
					          'The file may be open in OpenOffice/Excel')
		return True

	def write_pyw(self):
		'''Writes shots to a Python file with code to launch CutGui with those
		shots showing. This lets us view older versions of a sequence in the utList
		gui. Saved automatically every time updates are submitted to Shotgun.'''
		shots = deepcopy(self.shots)
		for s in shots:
			for k,v in s.items():
				#if isinstance(v, (basestring, list, tuple, dict, int, float)):
				if isinstance(v, datetime.datetime):
					s[k] = v.strftime('%Y-%m-%d %H.%M.%S')
					s[k] = str(v)

		text = 'from qpath import Path\n\nSHOTS = ' + pprint.pformat(shots)
		text += '''

if __name__=='__main__':
	from qcut.cutlist import CutList
	from qcut.cutlist_gui import CutListGui
	cutList = CutList(data = SHOTS)
	CutListGui.launch(cutList=cutList, readOnly=True)'''
		Path.append_date
		self.pyw_path = Path(self.data_file.parent, 'history', self.seqname+'.pyw')\
		    .append_date(now=True, format='%Y-%m-%d_%H.%M', separator='__')
		self.pyw_path.write(text)


class CutListToShotgun(object):
	'''Works directly with Shotgun, *not* through qBrain'''
	#__entities__ = {'Project':}
	def __init__(self, shots, projectname, seqname, logger=None, test=False):
		self.projectname = projectname
		self.seqname = seqname
		self.shots = shots
		self.test = False
		self.logger = logger
		#self.results = []
		self.progress = 30
		self.summaries = []
		self.sg_project = None
		self.sg_sequence = None
		self.sg_shots = None

		self.shotgun_connect()


	def shotgun_connect(self):
		if self.logger:
			self.log('Connect to Shotgun')

		self.shotgun = shotgun_api.Shotgun(
		    script_name = SHOTGUN_ID['script_name'],
		    api_key = SHOTGUN_ID['api_key']
		)


	def submit_shots(self, do_submit=True):
		'''Updates any existing shots in Shotgun and creats any that dont exist.'''
		result = {'update': [], 'create': [], 'skip': []}
		#if self.sg_project is None:
		#	# get data from Shotgun
		self.get_sg_project()

		# Get sequence - or create it sequence if it doesnt exist
		self.get_sg_sequence()

		requests = []
		sg_shots = {}
		if not self.sg_shots:
			self.sg_shots = self.get_shots()

		sg_shots = dict([(s['code'], s) for s in self.sg_shots])

		for s in self.shots:
			requests, result = self.parse_shot_shit(s, sg_shots, requests, result)

		if do_submit:
			submit_result = self.submit(requests)
			result.update({
			    'request': requests,
			    'submit_result': submit_result,
			    'shotgun_project': self.sg_project,
			    'shotgun_sequence': self.sg_sequence,
			    'shotgun_shots': self.sg_shots,
			    'submit_result_message': self.report(result),
			    'disable_shots': []
			})
		#self.shotgun_requests.append(requests)
		self.summaries.append(result)
		#self.shotgun_return.append(submit_result)
		#return requests, result, submit_result
		self.summaries[-1]

	def log(self, text):
		if self.logger:
			self.logger(text, self.progress)
		else:
			print text
		self.progress += 10


	def get_sg_project(self):
		self.log('Fetch Shotgun project')
		#if self.sg_project:
		#	return self.sg_project
		self.sg_project = self.shotgun.find_one('Project',
		                                    [['code', 'is', self.projectname],
		                                     ['name', 'is', self.projectname]],
		                                    fields = ['code'],
		                                    filter_operator = 'any')
		self.sg_project['name'] = self.sg_project.pop('code')
		return self.sg_project

	def get_sg_sequence(self):
		'''Return sequence. Creates it if it doesnt exist.'''
		#if self.sg_sequence:
		#	seq = self.sg_sequence
		#else:
		self.sg_sequence = self.shotgun.find_one('Sequence',
		                                    [['code', 'is', self.seqname],
		                                    ['project', 'is', self.sg_project]],
		                                    fields = ['code'],
		                                    filter_operator = 'all')

		if self.sg_sequence:
			self.sg_sequence['name'] = self.sg_sequence.pop('code')
			return self.sg_sequence
		else:
			self.log('Create Shotgun sequence')
			data = {'code': self.seqname, 'project': self.sg_project}
			if self.test:
				#data['sg_status_list'] = 'omt'
				data['description'] = 'test, please delete'

			result = self.shotgun.create('Sequence', data)
			self.sg_sequence = {'type': 'Sequence', 'name': seqname, 'id': result['id']}
			return self.sg_sequence

	#def get_project(self, more=False):
	def get_shots(self, more=False):
		fields = ['code','sg_cut_in','sg_cut_out',
		          'sg_cut_duration', 'sg_sequence', 'sg_movie',
		          'sg_edit_in_framenum', 'sg_edit_out_framenum']
		if more:
			fields.extend(('updated_at', 'updated_by'))
		shots = self.shotgun.find('Shot',
		                     [['project', 'is', self.sg_project],
		                      ['sg_sequence', 'is', self.sg_sequence]],
		                     fields)
		#[(s['project'] = self.sg_project) for s in shots]
		for s in shots:
			s['project'] = self.sg_project
		return shots

	def parse_shot_shit(self, s, sg_shots, requests, result):
		'''Compare the data for a single shot in current CutList with what's in
		Shotgun. Add shots to the list of stuff to update in Shotgun.'''

		# translate the shot data we want to submit
		cutdata = {
	        'code': s['name'],
	        'sg_cut_in':  s['cut_in'],
	        'sg_cut_out': s['cut_out'],
	        'sg_edit_in_framenum':  s['edit_in'],
	        'sg_edit_out_framenum': s['edit_out'],
	        'sg_cut_duration': (int(s['cut_out']) - int(s['cut_in']) + 1),
	        'project': self.sg_project,
	        'sg_sequence': self.sg_sequence
	    }

		movie = Path(s['clip'])
		if movie.exists():
			cutdata['sg_movie'] = {'local_path': str(s['clip']).replace('/', '\\'),
		                           'name': 'mov'}
		else:
			cutdata['sg_movie'] = -1

		if self.test:
			# This is a unittest shot, so set it to mit to make
			#data['sg_status_list'] = 'omt'
			data['description'] = 'test, please delete'

		data = {}
		if s['name'] not in sg_shots:
			# Create new shot
			if cutdata['sg_movie']==-1:
				del(cutdata['sg_movie'])
			requests.append({
		        'entity_type': 'Shot',
		        'request_type': 'create',
		        'data': cutdata })
			result['create'].append(s)
		else:
			# Shot exists, update it if it has changed
			for k, v in cutdata.items():
				sg_shot = sg_shots[s['name']]

				# Check CutList values against Shotgun values; only update
				# those that have changed
				if k!='sg_movie' and (k not in sg_shot or sg_shot[k] != v):
					data[k] = v
			del(k,v)

			# Only update movie path if it has changed to a different file. If
			# movie no longer exists on disk, keep it in Shotgun; it may just be
			# a temporary network error, or the file is being written.
			# Todo: Separate tool to purge missing files from Shotgun
			cl_mov, sg_mov = cutdata['sg_movie'], sg_shot['sg_movie']
			if cl_mov != -1\
			   and (sg_mov is None \
			        or sg_mov['local_path'] != cl_mov['local_path']\
			        or sg_mov['name'] != cl_mov['name']):
				data['sg_movie'] = cl_mov  ## requests[0]['data']['sg_movie']['local_path']
			del(cl_mov, sg_mov)

			if not data:
				# shotgun data already in sync
				result['skip'].append(s)
			else:
				requests.append({
			        'entity_type': 'Shot',
			        'request_type': 'update',
			        'entity_id': sg_shot['id'],
			        'data': data })
				result['update'].append(s)

		return requests, result

	def submit(self, requests):
		self.log('Submit %s items to Shotgun' % len(requests))
		_data = [s['data'] for s in requests] # just debug, man
		batch = None
		if requests:
			tm = time.time()
			batch = self.shotgun.batch(requests)
			#self.results.append(batch)
			print 'Submitted %s shots in %s seconds' % (len(requests), round(time.time()-tm, 4))
		else:
			self.log('Submit %s items to Shotgun' % len(requests))
			#self.results.append(None)

		# fetch shots over again (dirty)

		self.log('Fetch updated Shotgun shots')
		self.sg_shots = self.get_shots(True)

		return batch

	def report(self, result):
		message = []
		if result['create']:
			message.append('Created '+ h.plural(len(result['create']), 'new shot'))
		if result['update']:
			message.append('Updated '+ h.plural(len(result['update']), 'existing shot'))
			#message.append('Updated %s existing shots' %  len(result['update']))
		if result['skip']:
			message.append('Skipped %s; no changes' % h.plural(len(result['skip']), ' - shot'))
			#message.append('Skipped %s shots; no changes' % len(result['skip']))
		return '\n'.join(message)


try:
	import qbrain2.sg as sg
except:
	print 'import qbrain failed' # maya issue

class QbrainProject(object):

	def __init__(self, projectname, seqname=None):
		'''
		param str projectname: Name of project
		param str seqname: Name of sequence. Will use all sequences if None.
		'''
		self.projectname = projectname
		self.seqname = seqname

	def get_sg_project(self):
		self.project = sg.Project(self.projectname)
##		self.project = sg.Project(project) isinstance(project, sg.Project) \
##	        and project or sg.Project(project)
		return self.project

	def get_sg_seqs(self):
		seqs = self.project.get_seqs(columns=['sg_status_list'])
		seqs = dict([(q['code'], q) for q in seqs])
		return seqs

	def get_sg_shots(self, **kwargs):
		shots = self.project.get_shots(**kwargs)
		shots = dict([(s['code'], s) for s in shots])
		return shots

	def batch(self, data):
		return self.project.sg.batch(requests)



class PublishThumbnails(QbrainProject):

	def __init__(self, projectname, seqname=None, upload=True, resize=True):
		'''
		param str projectname: Name of project
		param str seqname: Name of sequence to publish thumbnails for.
		  Will publish for all sequences if None.
		param bool upload: Upload to Shotgun
		param bool resize: Resize to 720 before uploading. Not implemented.
		'''
		QbrainProject
		#self.projectname = projectname
		#self.seqname = seqname
		self.upload = upload
		self.rezise = resize

		QbrainProject.__init__(self, projectname, seqname)

	def main(self):
		pp = self.get_sg_project()

		# todo:
		# get seq > shots
		# fast get seqs with shots (sum)

		seqs = self.get_sg_seqs()
		#seqs = [q for q in seqs
		shots = self.get_sg_shots(columns=['sg_sequence', 'sg_cut_in',
		                                   'sg_cut_out', 'sg_custom_data'])
		#shots = [shots[s] for s in sorted(shots.keys())]

		seq_shots = {}
		for s in sorted(shots.keys()):
			seqname = shots[s]['sg_sequence']['name']
			seq_shots.setdefault(seqname, [])
			seq_shots[seqname].append(shots[s])

		imroot = Path('N:/solan/edit/footage/imseq/')
		filetypes = ('.png','.jpg','.tif', '.tiff', '.tga')

		# hook up sequencx

##		# GET SEQUENCES WITH SHOTS
##		sequences = sdict()
##		for s in shots:	# s = shots[0]
##			# limit to specific seq only if seqname is given
##			if self.seqname and seqname != s.seqname:
##				continue
##
##			sequences.setdefault(s.seqname, {'shots':[]})
##			sequences[s.seqname]['shots'].append(s)

##		for k, seq in sequences.items():
##			# Searhing folder for imseqs, UGLY
##			imdir = imroot / k
##			if not imdir.exists():
##				continue
##
##			images = [f for f in imdir.files() if f.ext.lower() in filetypes]
##			if not images:
##				continue
##
##			images_by_num = {}
##			for im in images:
##				splat = im.splitnum()
##				images_by_num[int(splat[1])] = im
##			seq['images'] = images_by_num

		# debug only

		#shotthumbs = []
		for seq in sequences.values():
			for s in seq['shots']:
				if not seq.get('images'):
					continue
				cut_in = s.cut_in
				if s.cut_in in seq['images']:
					s.thumbnail_add(seq['images'][cut_in], check_exists=False, queue=True)

		thumb_queue = pp.project.__pending_thumbnails__[:]
		if upload:
			return pp.project.thumbnail_batch_upload()
		return thumb_queue


if __name__=='__main__':
	PublishThumbnails('solan').main()