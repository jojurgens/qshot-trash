import json
from datetime import datetime

# ------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot.programs.tidsbanken.tidsbanken_rest as dritten

def get_timedelta(data):
	date_format = '%Y-%m-%dT%H:%M:%S'
	start_time = datetime.strptime(data['Tm_Stemple_inn'], date_format)
	end_time = datetime.strptime(data['Tm_Stemple_ut'], date_format)

	virk_start_time = datetime.strptime(data['Tm_Virk_inn'], date_format)
	virk_end_time = datetime.strptime(data['Tm_Virk_ut'], date_format)

	stemple_delta = (end_time - start_time).total_seconds() / 3600
	virk_delta = (virk_end_time - virk_start_time).total_seconds() / 3600

	return {
        'HOURS_STEMPLE': stemple_delta,
        'HOURS_VIRKE': virk_delta
    }

def remove_empty_keys(list_of_dicts, extra_keys=None):
	extra_keys = extra_keys or []
	keys_to_remove = set()

	# Identify keys with empty values in all dicts
	for key in list_of_dicts[0].keys():
		if all(d.get(key) in [None, "", True, False] for d in list_of_dicts):
			keys_to_remove.add(key)

	# Remove identified keys from all dicts
	for d in list_of_dicts:
		for key in keys_to_remove:
			d.pop(key, None)
		for k in extra_keys:
			d.pop(k, None)

	return list_of_dicts


def save_projects():
	projects = dritten.getProjects()
	projects = [x for x in json.loads(projects)]
	with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken-prosjekter.json', 'w') as f:
		json.dump(projects, f, indent=4, sort_keys=True)

def save_employees():
	employees = dritten.getEmployees()
	employees = [empl for empl in json.loads(employees)]
	with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken-employees.json', 'w') as f:
		json.dump(employees, f, indent=4, sort_keys=True)

def save_activities():
	_activities = [x for x in json.loads(dritten.getProjectsActivites())]
	with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken-aktiviteter.json', 'w') as f:
		json.dump(_activities, f, indent=4, sort_keys=True)


def save_timelogs():
	_timelister = [x for x in json.loads(dritten.getProjectsHours())]
	with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken.json', 'w') as f:
		json.dump(_timelister, f, indent=4, sort_keys=True)

	for tml in _timelister:
		hours = get_timedelta(tml)
		tml.update(hours)

	# remove data from timelogs
	timelogs_reduced = remove_empty_keys(_timelister, ['TidsBankenMelding'])
	with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken2.json', 'w') as f:
		json.dump(timelogs_reduced, f, indent=4, sort_keys=True)

if __name__=='__main__':
	save_projects()
	save_employees()
	save_activities()
	save_timelogs()

"""





with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken.json', 'r') as f:
	timelogs = json.load(f)

with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken-employees.json', 'r') as f:
	employees = json.load(f)
	employee_dict = {x['Ansattnummer']: x for x in employees}



activities_by_JobbNr = {}
ac_dupes = []
for ac in activities:
	if ac['JobbNr'] in activities_by_JobbNr:
		ac_dupes.append(ac)
	else:
		activities_by_JobbNr[ac['JobbNr']] = ac

match, nomatch = [], []

for tml in timelogs:
	#if tml['AnsattID']==1:
	if tml['Jobbnr'] in activities_by_JobbNr:
		ac = activities_by_JobbNr[tml['Jobbnr']]
		ac.setdefault('TIMELOGS', [])
		ac['TIMELOGS'].append(tml)
		tml['ACTIVITY'] = ac
		tml['USER'] = employee_dict[tml['AnsattID']]
		tml['USER'].setdefault('TIMELOGS', [])
		tml['USER']['TIMELOGS'].append(tml)
		match.append(tml)
	else:
		nomatch.append(tml)

for I_HATE_TIDSBANKEN in match:
	ac, tml = I_HATE_TIDSBANKEN
	print(ac['AktivitetsNavn'], tml['Dato'], tml['HOURS_STEMPLE'], tml['HOURS_VIRKE'])

#print (createTimeEntry("1823", projectid, "2","4","100", 2.5, "Sjekket mail")	)
#print (createTimeEntry_old("5", projectid,"2","4", "100", 4.5, "aSW"))
# Get stuff
#result = getProjects()

#result = getProjectsLines()

json
# Create stuff


# Create Project
#result = createProjects(projectid, "new test", "100", "2", "02/02/2023")

# Create Projectline
#result = createProjectLine(projectid, "1", "asser", "222")

# Create Aktivitet equal to qshot task
#result = createActivity(projectid, "2", "1", "klara - model", 25)


#result = createTimeEntry2(1, projectid, "1", "92271", "100", 40.5, "bla bla bla")
#print (result)

#test()
## =
##_hours_text  = getProjectsHours("?$filter{_}eq{_}Ansattnummer{_}%1".format(_='%20lt', ))
##_hours_list = json.loads(_hours_text)
##[x for x in json.loads(
##
##	#getProjectsHours("?$filter=Dato gt 2023-01-31 and Dato lt 2016-02-02")
##	getProjectsHours("?$filter{_}eq{_}Ansattnummer{_}%1".format(_='%20lt', ))
##)]
##with open(r'S:\Schedule\qshot\tidsbanken_csv\tidsbanken.json', 'w') as f:
##	json.dump(_hours, f, indent=4, sort_keys=True)
##json.dumps(_hours)
##HOURS = {int(x['id']): x for x in _activities}
##
##j = json.loads(getEmployees())
##import csv
##for s in j:
##	print ("%s, %s, %s, %s" % (s['Ansattnummer'], s['EpostAdresse'] , s['Etternavn'] , s['Fornavn']))
"""