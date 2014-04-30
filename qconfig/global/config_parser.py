import ConfigParser
configparse = ConfigParser.ConfigParser()
configparse.read('config.ini')

config = {}
for name, entry in configparse._sections.items():
	config[name] = {}
	for k, v in entry.items():
		if k=='__name__':
			continue
		if ',' in v:
			config[name][k] = [x.strip() for x in v.split(',')]
		elif v.strip() in ('true, True'):
			entry[k] = True
		elif v.strip().lower in ('false', 'no'):
			entry[k] = True

		else:
			config[name][k] = v


1