import datetime as dt
import qshot
from qshot import odict
import qshot.lib.helpers as h
import json

# first value is size, then line spacing
FONT_SIZES = {
    'huge':   [0.0030, 0.06],
    'large':  [0.0020, 0.05],
    'medium': [0.0017, 0.04],
    'small':  [0.0013, 0.034],
    'tiny':   [0.001,  0.025]
}
SIZE = 'large'
# width: 0 is middle of screen, knutsen 0.925 is outer edge
POSITIONS = {
    'default-right': {'huge':   [0.72, -0.49],
                      'large':  [0.72, -0.49],
                      'medium': [0.72, -0.49],
                      'small':  [0.77, -0.49],
                      'tiny':   [0.81, -0.49]},

    'default-left':  {'huge':   [-0.91, -0.49],
                      'large':  [-0.91, -0.49],
                      'medium': [-0.91, -0.49],
                      'small':  [-0.91, -0.49],
                      'tiny':   [-0.91, -0.49]},

    'maya-right':    {'medium': [0.75, -0.46], # compensate for text in maya hud
                      'small':  [0.80, -0.46],
                      'tiny':   [0.82, -0.46]},

    'maya-left':     {'medium': [-0.91, -0.46],# compensate for text in maya hud
                      'small':  [-0.91, -0.46],
                      'tiny':   [-0.91, -0.46]},

    'animatic':      {'medium': [-0.88, -0.49],# compensate for text in maya hud
                      'small':  [-0.88, -0.49],
                      'tiny':   [-0.88, -0.49]}
}

# Redoing this shit for Kardemomme, since its larger res and Scope

# width: 0 is middle of screen, knutsen 0.925 is outer edge
POSITIONS_CINEMASCOPE = {
    'default-left':  {'huge':   [-1.17, -0.49],
                      'large':  [-1.17, -0.49],
                      'medium': [-1.17, -0.49],
                      'small':  [-1.17, -0.49],
                      'tiny':   [-1.17, -0.49]},

    'default-right': {'huge':   [0.84, -0.49],
                      'large':  [0.91, -0.49],
                      'medium': [0.95, -0.49],
                      'small':  [1.0, -0.49],
                      'tiny':   [1.05, -0.49]},
	}


SIZE_BETA = True

class Huds(object):
	def __init__(self, cut, options):
		self.cut = cut
		self.entity = cut['_entity']
		self.version = cut['_version'] or {}
		self.projectname = self.entity['projectname']
		self.step = self.version.get('step')
		self.positions = (POSITIONS_CINEMASCOPE if self.projectname in ('kardemommeby', 'knutsen2')
						  	else POSITIONS)

		tasks = self.entity.get('_tasks', self.entity.get('tasks', []))
		if tasks=='deferred_load':
			raise RuntimeError("Tasks haven't finished loading yet")
		tasks = [t for t in tasks if t['step'] == self.step]
		self.task = tasks[0] if tasks else {}

		self.text = {
		    'metadata': self.get_metadata(cut, options),
		    'hud_bottom_left': self.get_bottom_left(),
		    'hud_bottom_right': self.get_bottom_right(),
		    #'positions': self.get_positions() # not in use, i think
		}

	def compile(self, name, values):
		properties = [
		    'string keys = "%s"' % ','.join([x for x in values.keys() if x!='pos'])
		]
		for key, value in values.items():
			if isinstance(value, dict):
				#value = json.dumps(value)
				value = str(value)
			else:
				value = '' if value is None else value
			properties.append('string %s = "%s"' % (key, value))

		text = '\n        '.join(properties)

		text = u"""
    {name} {{
        {text}
        }}
""".format(**locals())
		return text

	def get_metadata(self, cut, options):
		self.metadata = dict((x,None) for x in ('entity_id','entity_code',
		                                        'version_id','version_code',
		                                        'version_step'))
		self.metadata.update({
		    'projectname':   self.projectname,
		    'SIZE_BETA':     SIZE_BETA,
		    'font_sizes':    FONT_SIZES,
		    'size':          options.get('fontSize', 'medium'),
		    'entity_type':   '',
		    'qshot_version': qshot.__version__,
		})
		self._add_more_metadata(cut, options)

		return self.compile('metadata', self.metadata)

	@qshot.catch_errors
	def _add_more_metadata(self, cut, options):
		entity, version = cut.get('_entity'), cut.get('_version')
		if entity:
			self.metadata.update({
			    'entity_id':   entity['id'],
			    'entity_code': entity['code'],
				'anim_comments': ''})
			for k in ('sm_focallength','sm_focuspull','sm_framing','sm_moco','entity_type','project_id'):
				self.metadata[k] = entity.get(k, '')

			if cut['_entity'].get('sm_anim'):
				import qshot.lib.helpers as h
				comment = h.strip_silly(cut['_entity']['sm_anim'])
				#if comment not in ('2','1 2','1 1 1 ','1 !!!', '1 !!', '|'):
				self.metadata['anim_comments'] = comment.strip().replace('"',"'").replace('\\',"/")
		if version:
			self.metadata.update({
			    'version_id': version['id'],
			    'version_step': version['step'],
			    'version_code': version['code']})

	def _datestring(self, version):
		if not version or not version.get('newest'):
			return ''

		date = version['newest']
		if str(dt.datetime.now().year) in str(date): # hack
			date = date.strftime('%b %d, %H:%M')
		else:
			date = date.strftime('%b %d, %Y, %H:%M')
		age = h.time_ago(self.version['newest'])
		return '%s (%s)' % (date, age)


	def get_bottom_left(self):
		d = self.hud_bottom_left = odict()

		d['pos'] = self.positions['default-left']
		if self.step in ('animatic', 'layout','block','anim') and 'maya-left' in self.positions:
			d['pos'] = self.positions['maya-left'] # compensate for text in maya hud

		d['Name'] = self.cut['code']
		if self.task.get('status'):
			d['Step']  = '%s (%s)' % (self.step, self.task['status'])
		else:
			d['Step']  = self.step
		if self.task.get('usernames'):
			d['Artist']  = self.task.get('usernames')
		else:
			d['Step']  = self.step
		#d['Version'] = self.version.get('code', self.entity['code'])
		d['Render_Date'] = self._datestring(self.version)

		text = self.compile('hud_bottom_left', d)
		return text

	def get_bottom_right(self):
		d = self.hud_bottom_right = odict()

		d['pos'] = self.positions['default-right']
		if self.step in ('layout','block','anim') and 'maya-right' in self.positions:
			d['pos'] = self.positions['maya-right'] # compensate for text in maya hud

		if self.entity['entity_type']=='Version':
			e = self.entity

			d['Layer'] = e['layer']
			if e['status']:
				d['Status'] = e['status']
			#d['Range/Length'] = '%s %s %s' % (e['source_in'],e['source_out'],e['length'])
			d['Range'] = '%s-%s' % (e['source_in'],e['source_out'])
			d['Length'] = e['length']
			d['Master'] = e['master']
			return self.compile('hud_bottom_right', d)

		elif self.projectname in ('solan2','solan3','hakkebakke'):
			return self.get_bottom_right_stopmotion()

		tasks = self.entity.get('_tasks', self.entity.get('tasks', []))
		if tasks == 'deferred_load':
			tasks = []
		tasks = dict((t['step'],t) for t in tasks)


		# todo: lame to show animator if we're looking at layout
##		anim_label = 'Anim'
##		anim_artist = tasks.get('anim',{}).get('usernames', '')
##		if not anim_artist:
##			anim_artist = tasks.get('block',{}).get('usernames', '')
##			if anim_artist:
##				anim_label = 'Block'
##			else:
##				anim_artist = tasks.get('layout',{}).get('usernames', '')
##				if anim_artist:
##					anim_label = 'Layout'
##					anim_artist += ' (layout)'

		if self.projectname in (qshot.KARDEMOMMEBY, 'momme'):
			STEPS = ['previz', 'shoot']#['previz']
		else:
			STEPS = ['anim','light','rend','vfx','comp']
		data = {}
		for step in STEPS:
			Step = step.capitalize()
			if step=='rend':
				task = tasks.get('render')
			else:
				task = tasks.get(step)
			if task:
				user,status = task['usernames'],task['status']
				d[Step] = '%s (%s)' % (user,status)
			else:
				d[Step] = ''

		#if self.projectname in (qshot.KARDEMOMMEBY, 'momme') and self.entity['entity_type']=='Shot':
		#	e = self.entity
		#	for label, column in (
		#		('FocalLength', 'sm_focallength'),
		#		('CameraMove', 'sm_moco'),
		#		('Framing', 'sm_framing'),
		#		('FocusPull', 'sm_focuspull')):
		#		d[label] = e[column]

		return self.compile('hud_bottom_right', d)

	def get_bottom_right_stopmotion(self):
		d = self.hud_bottom_right = odict()#'shutter',
		d['pos'] = self.positions['default-right']

		if self.entity['entity_type'] == 'Take':
			# 'camera', 'machine','status', ('Shot>shoot_week','week')
			for k in ('animator',('lighting_camera','Dop'),
			          'lens', 'aperture', 'shutter'):
				if isinstance(k, tuple):
					k, label = k
				else:
					label = k.capitalize()
				d[label] = (self.entity.get(k) or '').replace("Morten.S","Morten")
			return self.compile('hud_bottom_right', d)

		shottasks = self.entity.get('tasks', [])
		if not shottasks or shottasks == 'deferred_load':
			d.update({'Anim':'','Photo':'','Clean':'','Comp':''})
		else:
			tasks = dict((t['step'],t) for t in shottasks)

			shoot = tasks.get('shoot')
			if shoot and shoot['usernames']:
				usernames = shoot['usernames'].split(',')
				if len(usernames)==1:
					anim,photo = usernames[0], ''
				else:
					anim,photo = usernames[0], usernames[1]
			else:
				anim,photo = '',''

			d['Anim'] = anim
			d['Photo'] = photo
			d['Clean'] = tasks.get('cleanup',{}).get('usernames')
			d['Comp'] = tasks.get('comp',{}).get('usernames')

		d['Week'] = self.entity.get('shoot_week', '')
		return self.compile('hud_bottom_right', d)


	def get_positions(self):
		return {
		    'bottom_left_x': -0.88,
		    'bottom_left_y': -0.49,
		    'bottom_right_x': 1.6,
		    #'bottom_right_y':-0.49,
		    'bottom_right_y':-0.49,
		}
