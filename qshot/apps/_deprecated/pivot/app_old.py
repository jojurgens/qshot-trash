import pprint
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path
import datetime

from flask import Flask
from flask.json import JSONEncoder
from flask import render_template, jsonify
flaskapp = Flask(__name__)#, static_folder='S:/pipeline/qshot_storage/'

from qshot.sql.model import Shot, Sequence
"""
EXTACT RECURSE ERROR
PROJECT = Project.find_one(Project.code=='solan2')
SEQS = PROJECT.sequences
SHOTS = PROJECT.shots

PROJECT.extract()
SEQS = [q.extract() for q in SEQS]
SHOTS = [s.extract() for s in SHOTS]
"""
# C:\qvisten_pipeline\qshot-dev\qshot\apps\solan_flask\static mklink /D C:\qvisten_pipeline\qshot-dev\qshot\apps\solan_flask\static\storage S:\pipeline\qshot_storage\

class CustomJSONEncoder(JSONEncoder):
	def default(self, obj):
		try:
			if isinstance(obj, datetime):
				if obj.utcoffset() is not None:
					obj = obj - obj.utcoffset()
				millis = int(
					calendar.timegm(obj.timetuple()) * 1000 +
					obj.microsecond / 1000
				)
				return millis
			iterable = iter(obj)
		except TypeError:
			pass
		else:
			return list(iterable)
		return JSONEncoder.default(self, obj)

SHOTS = Shot.find(Shot.projectname=='solan2', joinedload=['sequence'])
SEQS = [s.sequence.extract() for s in SHOTS]
PROJECT = SHOTS[0].project.extract()

SHOTS = dict((s['code'], s) for s in SHOTS)
SEQS = dict((s['code'], s) for s in SEQS).values()
SEQS = sorted(SEQS, key=lambda x:x['code'])

for q in SEQS:
	if q['thumbnail'].get('thumbnail_path'):
		if '%' in q['thumbnail']['thumbnail_path']:
			q['thumbnail_path'] = q['thumbnail']['thumbnail_path']%64
		else:
			q['thumbnail_path'] = q['thumbnail']['thumbnail_path']
		q['thumbnail_path'] = q['thumbnail_path'].replace('//','/').replace('S:/pipeline/qshot_storage','static/storage')
	else:
		q['thumbnail_path'] = ''
for s in SHOTS:
	if '%' in q['thumbnail']['thumbnail_path']:
		q['thumbnail_path'] = q['thumbnail']['thumbnail_path']%64
	else:
		q['thumbnail_path'] = q['thumbnail']['thumbnail_path']
	q['thumbnail_path'] = q['thumbnail_path'].replace('//','/').replace('S:/pipeline/qshot_storage','static/storage')

@flaskapp.route('/')
def index():
	return render_template("index.html", seqs=SEQS)

@flaskapp.route('/query')
def query():
	return jsonify({
	    'project': PROJECT,
	    'seqs':    SEQS,
	    'shots':   SHOTS
	    })

"""
{% for shot in seq.shots %}
<ul><li>
	<a href="shot/{{ shot.code }}">{{ shot.code }}</a>
	<tt>(status: {{ shot.status_list}})</tt>
</li></ul>
{% endfor %}
"""

@flaskapp.route('/shot/<code>')
def shot(code):
	return render_template("shot.html", shot=SHOTS[code])



if __name__ == '__main__':
	flaskapp.debug = True
	flaskapp.json_encoder = CustomJSONEncoder
	flaskapp.run(port=1234)