import os
import json
import pprint

from datetime import datetime
import math

import time

try:
	# Py3
	_PY3 = True
	from urllib.request import Request, urlopen
	from urllib.error import HTTPError
except ImportError:
	# Py2
	_PY3 = False
	from urllib2 import (
		Request,
		HTTPError,
		urlopen
	)


start = time.time()

base_url = 'https://api.tidsbanken.net/dev'

projectid = "1"

#http://api.tidsbanken.net/dev/Timelister/Slett/100&key=bab1cfeb-bd9c-43c2-9a1c-ee5275edc00a
# headers
PARAMS = {'key': 'bab1cfeb-bd9c-43c2-9a1c-ee5275edc00a',
			'Content-Type': 'application/json'}


def restFactory(url, headers, payload=None):
	r = Request(url)

	for header in headers:
		r.add_header(header, headers[header])
		#r.add_header('Ocp-Apim-Subscription-Key', '7b81f1451f934a94a79e6dc62d8b49b6')
		#r.add_header('Content-Type', 'application/json')

	data = None
	if payload:
		data = json.dumps(payload)

	if _PY3:
		data = data.encode('utf-8')

	response = urlopen(r, data=data) # type: ignore
	incoming = response.read()

	return incoming

def getProjects():
	"""
	list all tidsbanken projects
	"""
	data = dict(PARAMS)
	#data['$Select'] = 'tm_stemple_inn,tm_stemple_ut,tm_virk_inn,tm_virk_ut'

	url = '%s/Prosjekter/Finn' % base_url
	r = restFactory(url, data)
	#r = requests.get(url = '%s/Prosjekter/Finn' % base_url, params = data)

	# extracting data in json format
	return r


def getProjectsLines():
	data = dict(PARAMS)
	#data['$Select'] = 'tm_stemple_inn,tm_stemple_ut,tm_virk_inn,tm_virk_ut'

	#r = requests.get(url = '%s/Prosjektlinjer/Finn' % base_url, params = data)
	url = '%s/Prosjektlinjer/Finn' % base_url
	r = restFactory(url, data)

	# extracting data in json format
	return r


def getProjectsActivites():
	data = dict(PARAMS)
	#data['$Select'] = 'tm_stemple_inn,tm_stemple_ut,tm_virk_inn,tm_virk_ut'


	url = '%s/Aktiviteter/Finn' % base_url
	r = restFactory(url, data)
	#r = requests.get(url = '%s/Aktiviteter/Finn' % base_url, params = data)

	# extracting data in json format
	return r


def getProjectsHours():

	data = dict(PARAMS)
	#data['$Select'] = 'tm_stemple_inn,tm_stemple_ut,tm_virk_inn,tm_virk_ut'

	url = '%s/Timelister/Finn' % base_url
	from urllib import quote

	"""
	https://api.tidsbanken.net/dok/Dok/Generelt

	http://api.tidsbanken.net/dev/Timelister/Finn?$filter=Dato gt datetime('2016-01-31') and Dato lt datetime('2016-03-01')
	http://api.tidsbanken.net/dev/Timelister/Finn?$filter=Dato gt datetime('2023-01-01') and Dato lt datetime('2023-01-01')
	"""

	#url += "?$filter=" + quote("Dato eq datetime('2023-01-01')") # )# and Dato lt datetime('2023-01-03')"))
	#url += ( "?$filter=" + quote("Dato gt 2023-01-01 and Dato lt 2023-01-02"))
	#print(url)

	#http://api.tidsbanken.net/dev/Timelister/Finn?Dato__gt=2016-01-31&Dato__lt=2016-03-01
	#htpp://api.qvisten.no/qshot/v1/find
	#POST PARAMS = [['Dato', 'gt', '2016-01-31'], ['Dato', 'lt', '2016-01-31']]
	#eller [['Dato', 'larger', '2016-01-31'], ['Dato', 'smaller', '2016-01-31']]

	start = '2024-01-03'
	end = '2024-01-04'
	url = quote(
		"http://api.tidsbanken.net/dev/Timelister/Finn?$filter="
		"Dato gt datetime('{start}')"
		" and Dato lt datetime('{end}')"
	).format(**locals())

	#url = ''.join([
	#	"http://api.tidsbanken.net/dev/Timelister/Finn?$filter=",
	#	quote(
	#		"Dato gt datetime('{start}')"
	#		" and Dato lt datetime('{end}')"
	#		.format(**locals())
	#	)
	#])
	url = "http://api.tidsbanken.net/dev/Timelister/Finn?fra={start}&til={end}"
	r = restFactory(url, data)

	# extracting data in json format
	return r

def getEmployees():

	data = dict(PARAMS)
	data['$Select'] = 'Ansattnummer'

	url = '%s/Ansatte/Finn' % base_url
	r = restFactory(url, data)

	# extracting data in json format
	return r

def createProjects(projectid, projectname, ansvarlig, department, startdate):
	""" Create and updates the tidsbanken project

	https://api.tidsbanken.net/dev/Prosjekter/LagreEllerOppdater

	projectid, a uniq id  this should be the same as the qshot id
	projectname, projectname
	ansvarlig,  the id for the employee in charge of the project
	department, what deparment is this project in. 1 Drift, 2 Drama, 3 XTND
	startdate, startdate

	"""

	payload = {
		"oppgavenr": projectid,
		"oppgavenavn": projectname,
		"ansvarlig": ansvarlig,
		"Kundenummer": "123456",
		"Avdeling": department,
		"Startet": True,
		"StartDato": startdate,
		"Ferdig": False,
		"Utfort": False
	}

	#from urllib.request import Request, urlopen
	#import requests
	#r = requests.post(url = '%s/Prosjekter/LagreEllerOppdater' % base_url, params = data, data=payload)

	url = '%s/Prosjekter/LagreEllerOppdater' % base_url
	r = restFactory(url, PARAMS, payload)

	# extracting data in json format
	return r

#createProjects('5','Pipe Path Test 2023','100','2','2023-02-15')

def createProjectLine(projectid, projectlineid, name, nfinum=None):
	""" Create and updates the tidsbanken project linjer

	https://api.tidsbanken.net/dev/Prosjektlinjer/LagreEllerOppdater

	projectid: projectid / qshot project id
	projectlineid: Give this a uniq id
	name: the new name of the project line, this should be the nfi code - nfi name
	nfinum: what nfi number should this projectline have
	"""


	#TODO  add nfi number to custom data field, ask tidsbanken about this
	payload = {
		"oppgavenr": projectid,
		"avsnittsnr": projectlineid,
		"avsnittnavn": name,
		"startet": True
	}

	#r = requests.post(url = '%s/Prosjektlinjer/LagreEllerOppdater' % base_url, params = PARAMS, data=payload)

	url = '%s/Prosjektlinjer/LagreEllerOppdater' % base_url
	r = restFactory(url, PARAMS, payload)

	# extracting data in json format
	return r

#createProjectLine('3323', '1','jau')

def createActivity(projectid, projectlineid, activityid, name, timebudget):
	""" Create and updates the tidsbanken project linjer

	https://api.tidsbanken.net/dev/Prosjektlinjer/LagreEllerOppdater

	projectid,  projectid / qshot project id
	projectlineid, the id of the projectline
	activityid, give it a uniq id
	name, Activity name
	timer, Timebudsjett for aktiviteten

	"""

	payload = {
		"jobbnr": activityid,
		"avsnittsnr": projectlineid,
		"oppgavenr": projectid,
		"aktivitetsnavn": name,
		"timer": timebudget,
		"startet": True
	}

	url = '%s/Aktiviteter/LagreEllerOppdater' % base_url
	r = restFactory(url, PARAMS, payload)
	#r = restFactory(url, PARAMS, payload)
	#r = requests.post(url = '%s/Aktiviteter/LagreEllerOppdater' % base_url, params = PARAMS, data=payload)

	# extracting data in json format
	return r


#createActivity(projectid, '1','1','klara - rig', 25)

def createTimeEntry_old(id, projectid, projectlineid, activityid, ansattid, timeEntry, comment=""):
	""" Create or update a time entry

	http://api.tidsbanken.net/dev/Timelister/LagreEllerOppdater

	time format 2023-01-26T20:13:00
				2023-02-02T00:00:01


			"example": {
				"ApiKey": "string",
				"AnsattId": "string",
				"TidDatoInn": "string",
				"TidDatoUt": "string",
				"Dato": "string",
				"BeskrivelseTimer": "string",
				"Arbeidstypekode": "string",
				"ProsjektId": "string",
				"AktivitetId": "string",
				"ProsjektlinjeId": "string",
				"SkalFaktureres": false,
				"AntallFakturerbareTimer": 0
			}
	"""

	now = datetime.now()

	hours = str(math.floor(timeEntry)).zfill(2)
	#Time hack, for some reason clocking in at 00:00:00 does not work, so i add 1 minute
	minutes = str(timeEntry % 1 * 60 + 1).zfill(2)[0:2]

	timein = now.strftime("%Y-%m-%dT01:01:00")
	timeout = now.strftime("%Y-%m-%dT") + "%s:%s:00" % (hours, minutes)

	payload = {
		"id" : id,
		"dato": timein,
		"oppgavenr": projectid,
		"avsnitts": projectlineid,
		"Jobbnr": activityid,
		"tm_stemple_inn": timein,
		"tm_stemple_ut": timeout,
		"ma_Timer": str(timeEntry),
		"arbeidsartnr":  "100",
		"art": "70",
		"notat": comment
	}

	#r = requests.post(url = '%s/Timelister/LagreEllerOppdater' % base_url, params = PARAMS, data=payload)
	url = '%s/Timelister/LagreEllerOppdater' % base_url
	r = restFactory(url, PARAMS, payload)
	# extracting data in json format
	return r

def createTimeEntry(id, projectid, projectlineid, activityid, ansattid, timeEntry, comment=""):
	now = datetime.now()

	hours = str(math.floor(timeEntry)).split('.')[0].zfill(2)

	minutes = str(timeEntry % 1 * 60 +1).zfill(2)[0:2]


	timein = now.strftime("%Y-%m-%dT00:01:00")
	timeout = now.strftime("%Y-%m-%dT") + "%s:%s:00" % (hours, minutes)


	payload = {
	"ApiKey": "bab1cfeb-bd9c-43c2-9a1c-ee5275edc00a",
	"Id": id,
	"AnsattId":"100",
	"TidDatoInn": timein,
	"TidDatoUt":timeout,
	"Dato": timein,
	"BeskrivelseTimer": comment,
	"TimeType":  1,
	"ProjectId": projectid,
	"ProjectLinjueId": projectlineid,
	"AktivitetId": activityid,
	"Arbeidstypekode":"100"
	}


	r = Request('https://api.tidsbanken.net/function-neas-tidsbanken/NeasTimerInn')
	r.add_header('Ocp-Apim-Subscription-Key', '7b81f1451f934a94a79e6dc62d8b49b6')
	r.add_header('Content-Type', 'application/json')

	data = json.dumps(payload)

	if _PY3:
		data = data.encode('utf-8')



	response = urlopen(r, data=data) # type: ignore
	incoming = response.read()

	return incoming

#print (createTimeEntry("1823", projectid, "2","4","100", 2.5, "Sjekket mail")	)
#print (createTimeEntry_old("5", projectid,"2","4", "100", 4.5, "aSW"))
# Get stuff
#result = getProjects()

#result = getProjectsLines()

#result = getProjectsActivites()


# Create stuff


# Create Project
#result = createProjects(projectid, "new test", "100", "2", "02/02/2023")

# Create Projectline
#result = createProjectLine(projectid, "1", "asser", "222")

# Create Activity equal to qshot task
#result = createActivity(projectid, "2", "1", "klara - model", 25)


#result = createTimeEntry2(1, projectid, "1", "92271", "100", 40.5, "bla bla bla")
#print (result)

#test()

###print (getProjectsHours())
##import json
##j = json.loads(getEmployees())
##import csv
##for s in j:
##	print ("%s, %s, %s, %s" % (s['Ansattnummer'], s['EpostAdresse'] , s['Etternavn'] , s['Fornavn']))
