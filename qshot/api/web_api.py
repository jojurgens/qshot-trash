#!/usr/bin/python
# -*- coding: utf-8-*-
import os, sys, datetime
import pprint
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from flask import Flask
from flask.json import JSONEncoder
from flask import render_template, jsonify
app = Flask(__name__)#, static_folder='S:/pipeline/qshot_storage/'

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
##			if isinstance(obj, unicode):
##				try:
##					obj = str(obj)
##				except:
##					obj = 'unicode schunicode'
##				return obj

			return list(iterable)

		return JSONEncoder.default(self, obj)

@app.route('/')
def index():
	return render_template("index.html")

import qshot.reader2 as qreader

@app.route('/shots1')
def shots1():
	shots = qreader.find_shots(sequences=[{'id': 2485}])
##	for s in shots:
##		for k,v in s.items():
##			s[str(k)] = v
##
##			if isinstance(v, basestring):
##				try:
##					s[k] = v.decode('utf8')
##				except:
##					try:
##						#s[k] = 'unicode:: '+v.decode('ISO-8859-1').encode("utf-8")
##						s[k] = 'unicode:: '+v.decode('latin1').encode("utf-8")
##					except Exception as err:
##						#import urllib
##						#s[k] = urllib.quote(v)
##						s[k] = 'unicode '+str(err)


	#return jsonify({'shots': shots})
	return unicode(shots)

@app.route('/shots2')
def shots2():
	shots = qreader.find_shots(conditions={'conditions': [
	                                           {'conditions': [['shoot_week', 'is', u'8']],
	                                            'operator': 'all',
	                                            'uid': 1414459566,
	                                            'what': 'shot_solan_filters'}],
	                            'operator': 'all'})
	return unicode(shots)

@app.route('/shot/<code>')
def shot(code):
	return render_template("shot.html", shot=SHOTS[code])

if __name__ == '__main__':
	app.debug = True
	app.json_encoder = CustomJSONEncoder
	app.run(port=1234)