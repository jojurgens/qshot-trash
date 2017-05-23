import pprint
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import datetime
import json
from flask import Flask, request
from flask.json import JSONEncoder
from flask import render_template, jsonify
flaskapp = Flask(__name__)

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

def wing():
	import os, sys
	if os.path.exists(r'C:\Program Files (x86)\Wing IDE 5.1'):
		sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
	else:
		sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')

	try:
		import wingdbstub
		Ensure = wingdbstub.Ensure
		Ensure()
	except Exception as err:
		print 'CONNECTING TO WING FAILED:'
		print repr(err)
		def Ensure():
			print 'fail whale'

@flaskapp.route('/')
@flaskapp.route('/index.html')
def index():
	return render_template("index.html")

@flaskapp.route('/jobs_by_sequence.html')
def jobs_by_sequence():
	return render_template("jobs_by_sequence.html")

@flaskapp.route('/jobs_by_host.html')
def jobs_by_host():
	return render_template("jobs_by_host.html")

@flaskapp.route('/save_report', methods=['POST'])
def save_report():
	wing()
	return render_template("index.html")

if __name__ == '__main__':
	flaskapp.debug = True
	flaskapp.json_encoder = CustomJSONEncoder
	flaskapp.run(host='10.1.1.70', port=1234)
	#flaskapp.run()