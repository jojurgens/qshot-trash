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
from flask import Flask
from flask.json import JSONEncoder
from flask import render_template, jsonify
flaskapp = Flask(__name__)

import _demo_data as _demo
#import _demo_data_gantt as _demo_gantt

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

@flaskapp.route('/kendo_gantt.html')
def kendo_gantt():
	return render_template("kendo_gantt.html")

@flaskapp.route('/PIVOT_DATA')
def PIVOT_DATA():
	jsondata = json.dumps(_demo.TASKS)
	return "var pissekuk = " + jsondata


@flaskapp.route('/PIVOT_QUBE_DATA')
def PIVOT_QUBE_DATA():
	jsondata = json.dumps(_demo.qube_jobs())
	return "var pissekuk = " + jsondata


HQ_GANTT = False

@flaskapp.route('/GANTT_TASKS')
def GanttTasks(*x):
	if HQ_GANTT:
		return jsonify(_demo_gantt.GANTT_TASKS)
	else:
		return jsonify(_demo.GANTT_TASKS)

@flaskapp.route('/GANTT_DEPENDENCIES')
def GanttDependencies():
	if HQ_GANTT:
		return jsonify(_demo_gantt.GANTT_DEPENDENCIES)
	else:
		return jsonify(_demo.GANTT_DEPENDENCIES)


if __name__ == '__main__':
	flaskapp.debug = True
	flaskapp.json_encoder = CustomJSONEncoder
	#flaskapp.run(host='10.1.1.70', port=1234)
	flaskapp.run()