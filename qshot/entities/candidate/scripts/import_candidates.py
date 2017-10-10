from qshot import Path
import qshot.lib.helpers as h
import datetime as dt

if __name__=='__main__':
	data = Path(r"C:\GigaPy\canditates.pickle").read(pickle=True)

	for i, entry in enumerate(data[1:]):
		#print entry['additional_info']
		entry['url_showreel'] =  entry.pop('url_showreel:')
		entry['additional_info'] =  entry.pop('additional_info:')
		entry['job_ad'] = entry.pop('position')
		if entry['nationality']:
			entry['nationality'] =  entry['nationality'].capitalize()
			if 'India' in entry['nationality']:
				entry['category'] = 'Outside Europe'

		entry['code'] = h.str_safe(entry['name'].strip()).lower()
		for k in ('submitted','from_when'):
			if entry[k]:
				x = dt.datetime.strptime(entry[k].split(' ')[0], '%d.%m.%Y').date()
				entry[k] = x
		for k in entry.keys():
			if entry[k] is None and k not in ('submitted','from_when'):
				entry[k] = ''

	from qshot.sql.model import Candidate
	import qshot.sql.events
	qshot.sql.events.NO_EVENTS2 = True
	result = []
	for entry in data[1:]:
		print entry['email']
		cand = Candidate(**entry)
		cand.add_to_session()
		result.append((data, cand))
		#if entry['email'] in ('hanawrighty@hotmail.co.uk','dam.inf@hotmail.fr'):
		#	print ['%s %s' % (k, len(unicode(entry[k]))) for k in entry.keys()]
		#	entry['from_when']
	Candidate.commit()