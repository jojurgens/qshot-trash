from __future__ import print_function
from __future__ import division
import os,sys,time
from qshot.qsix import basestring
# ------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------
import qshot
from qshot import Path
import qshot.api as api
from config import HEAD, TAIL, FPS, STARTFRAME
import qshot.programs.dragon.paths as drpaths
from UserList import UserList


class CutList(UserList):
	def __init__(self, projectname='', seqname='', shots=None):
		self._project = projectname
		self._sequence = seqname
		self._shots = shots
		self.data = get_cutlist(projectname, seqname, self.shots)

	@property
	def project(self):
		if isinstance(self._project, basestring):
			# todo: resolve_api
			self._project = api.find_one('Project', code=self._project)
		return self._project

	@property
	def sequence(self):
		if isinstance(self._sequence, basestring):
			# todo: resolve_api
			self._sequence = api.find_one('Sequence', code=self._sequence, project=self._project)
		return self._sequence

	@property
	def shots(self):
		if not self._shots:
			seq = self.sequence
			self._shots = seq.shots
		return self._shots

	def _repr_html_(self):
		import jinja2
		template = """
<table
 class="table table-bordered table-striped table-hover table-condensed"
 style="font-size:12px">
    <thead style="background: lightgreen">
    {% for h in headers %}
        <td><b>{{ h }}</b></td>
    {% endfor %}
    </thead>
    <tr>
{% for entity in entities %}
    <tr>
    {% for v in entity %}
        <td >{{ v }}</td>
    {% endfor %}
    </tr>
{% endfor %}
 </table>"""
		columns = 'i shotname seq_in seq_out shot_in shot_out length_shot'.split(' ')
		data = []
		for i, c in enumerate(self):
			c = c.copy()
			c.update(c['all_data'])
			c['i'] = i
			data.append([c[x] for x in columns])

		html = jinja2.Environment().from_string(template)
		html = html.render(headers=columns, entities=data)
		return html
	_html = _repr_html_



def get_cutlist(projectname='', seqname='', shots=None):#, creating_xsheet_anm6_HACK=False):
	# todo 2015-03-06: All kinds of overrides - audio, for example
	# 2016-01-07 modded to work with Odd
	from qshot.sql.model import Shot
	# use resolve here
	shots = shots or Shot.find(Shot.projectname==projectname,
	                           Shot.seqname==seqname,
	                           joinedload=['sequence'])
	#&*(^^&^)@&(
	shots = sorted(shots, key=lambda x: x.code)
	cutlist = []

	no_framenums = []
	for s in shots:
		if s.edit_in is None or s.edit_out is None:
			no_framenums.append(s.code)
	if no_framenums:
		err = Exception('edit_in and/or edit_out not set on %s' % ', '.join(no_framenums))
		err.SEQNAME = s.seqname
		raise(err)

	for i, s in enumerate(shots):
		project_root = s.project.path_root
		if not project_root:
			# what the fuckbang. investigate later
			project_root = s.project.rootdir

		# If this is the FIRST shot in a sequence, you won't get any head,
		# UNLESS the fucker is a split seq. This is so hacky it hurts
		is_first = i == 0 and s.sequence.seq_grouping not in ('middle','last')
		is_last = (i==len(shots)-1) and s.sequence.seq_grouping not in ('first', 'middle')
		cut = get_frameshit(s.projectname,
		                    s.seqname,
		                    s.code,
		                    s.edit_in,
		                    s.edit_out,
		                    project_root,
		                    is_first = is_first,
		                    is_last = is_last,
		                    shot = s,
		                    get_audio = True)
		cutlist.append(cut)
	return cutlist

def get_frameshit(projectname, seqname, shotname, seq_in, seq_out,
                  projectdir = '',
                  head=HEAD, tail=TAIL, fps=FPS,
                  seq_offset=0, shot_offset=STARTFRAME,
                  is_first=False, is_last=False,
                  shot = None, get_audio=False):
	# todo: seq_in, seq_out are same as edit_in, edit_out
	# 2016-01-07 VERY hacky fixes to make this work with odd. Needs proper refactor
	pre_silence = 0
	post_silence = 0
	if projectname=='hakkebakke':
		if is_first:
			pre_silence = 10
			head = 0
		elif is_last:
			post_silence = 10
			tail = 0
	else:
		head = 0
		tail = 0
		shot_offset = 0

##	# hack to deal with odd sequences that start on lots of different frames
##	if projectname == 'hakkebakke':
##		seq_offset = 0
##	else:
##		seq_offset = seq_in

	length_shot = seq_out - seq_in + 1
	shot_in     = pre_silence + head + shot_offset
	shot_out = shot_in + length_shot - 1
	assert shot_out == (pre_silence + head + length_shot - 1 + shot_offset)
	assert shot_out == (pre_silence + head + (seq_out - seq_in) + shot_offset)

	take_in = 0 + shot_offset

	take_out   = shot_out + tail + post_silence

	paths = drpaths.get_paths(projectname, seqname, shotname,
	                          get_audio=get_audio, shot=shot)

	data = {
	    'fps':            fps,
	    'offset_sec':     float(seq_in - head - seq_offset) // -fps,
	    'shot':           shot, # hngggghhh - export_audio needs this
	    'head':           head,
	    'tail':           tail,
	    'is_first':       is_first,
	    'shotname':       shotname,
	    'pre_silence':    pre_silence,
	    'shot_in':        pre_silence + head + shot_offset,
	    'shot_out':       shot_out,
	    'take_out':       take_out,

	    # more data that aren't needed by the Xsheet/Audio scripts, but that are
	    # displayed in Qshot gui
	    'all_data': {
	        'is_last':        is_last,
	        'length_shot':    length_shot,
	        'shot_offset':    shot_offset,
	        'length_take':    take_out - take_in + 1,
	        'offset_sec_str': "%.3f" % (float(seq_in - head) // -fps),
	        #'path_root':      projectdir,
	        'post_silence':   post_silence,
	        'seq_audio_in':   seq_in  - head - seq_offset,
	        'seq_audio_out':  seq_out + tail - seq_offset,
	        'seq_in':         seq_in         - seq_offset,
	        'seq_out':        seq_out        - seq_offset,
	        'shot_audio_in':  take_in + pre_silence,
	        'shot_audio_out': take_out - post_silence,
	        'take_in':        take_in},
	}
	if 'audio_seq' in paths:
		#data['audio_shot']      = Path(paths['audio_shot'] % (data['seq_audio_in'], data['seq_audio_out'], head, tail))
		data['audio_seq']      = Path(paths['audio_seq'])
		data['audio_shot']      = Path(paths['audio_shot'])
		data['audio_shot_name'] = data['audio_shot'].name
	data['length_audio']    = data['all_data']['length_take'] - pre_silence - post_silence


##	assert take_out == pre_silence + head + length_shot + tail + post_silence + shot_offset
##	assert data['length_take'] == length_shot + HEAD + TAIL
##	assert data['length_audio'] == data['length_shot'] + HEAD + TAIL - pre_silence - post_silence


	calculations = {
	    #'take_out':       ('%i + %i + %i + %i + %i + %i = %i' % (pre_silence, head, length_shot, tail, post_silence, shot_offset, data['take_out'])),
	    'take_out':       ('%i + %i + %i = %i'      % (shot_out,    tail,          post_silence, data['take_out'])),
	    'seq_audio_in':   (('seq_in - head - seq_offset: '
	                        '%i - %i - %i = %i')    % (seq_in,      head,          seq_offset,   data['all_data']['seq_audio_in'])),
	    'shot_audio_in':  ('%i + %i = %i'           % (take_in,     pre_silence,                 data['all_data']['shot_audio_in'])),
	    'shot_audio_out': ('%i - %i = %i'           % (take_out,    post_silence,                data['all_data']['shot_audio_out'])),
	    'seq_audio_out':  (('seq_out - tail - seq_offset: '
	                        '%i + %i %i = %i')      % (seq_out,     tail,          seq_offset,   data['all_data']['seq_audio_out'])),
	    'shot_in':        ('%i + %i + %i = %i'      % (pre_silence, head,          shot_offset,  data['shot_in'])),
	    'shot_out':       ('%i + %i = %i'           % (shot_in,     length_shot,                 data['shot_out'])),
	    'length_shot':    ('%i + %i = %i'           % (shot_in,     length_shot,                 data['all_data']['length_shot'])),
	    'length_take':    ('%i - %i + 1 = %i'       % (take_out,    take_in,                     data['all_data']['length_take'])),
	    'offset_sec':     ('(%i - %i) / -%i = %s'   % (seq_in,      head,         fps,           data['all_data']['offset_sec_str']))
	}
	data['calculations'] = {}#calculations

	return data



def setup_ipython():
	return wing, table, task_summary, display, HTML

if __name__=='__main__':
	PROJECT, SEQNAME = 'hakkebakke', 'q020.0'
	from IPython.core.display import display, HTML
	import qshot
	qshot.debug.WARNINGS['api'] = False
	import qshot.api as api
	from qshot.lib.debug import wing

	def table(obj, **kwargs):
		display(HTML(obj._html(**kwargs)))

	def task_summary(tasks):
		bid_hours = sum([t.bid_days for t in tasks if t.bid_days])
		worked_hours = sum([t.worked for t in tasks if t.worked])
		print('%i tasks       ' % len(tasks))
		print('Bid Days:    %s' % round(bid_hours // 7.5, 2))
		print('Worked Days: %s' % round(worked_hours // 7.5, 2))
	#import qshot.lib.refresh
	#qshot.lib.refresh.refresh()

	api.find('Project','hakkebakke')
	tm = time.time()
	cuts = CutList(PROJECT, SEQNAME)
	print(table(cuts))
	shots = cuts.shots

	print(round(time.time()-tm, 3))
	#print cuts.shots