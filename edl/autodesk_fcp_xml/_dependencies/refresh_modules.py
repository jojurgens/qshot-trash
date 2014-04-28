import __main__
def refresh(*modules):
	for md in modules:
		# Print if set in global config
		if __main__.__dict__.get('STARTUP', {}).get('print_reloads'):
				print 'Refreshing module', md

		# reload the module
		try:
			reload(md)
		except Exception as err:
			# todo (optional) traceback. Or maybe the trace should always be on; user
			# called refresh onpurpose, so we might as well tell him what went south
			print 'Reloading module failed for', md
			print 'Error message:', err.__str__()

		# Call the refresh methods in each module
		try:
			md.refresh()
		except AttributeError as err:
			#print 'No refresh method in', md
			if __main__.__dict__.get('STARTUP', {}).get('print_reloads'):
				print 'No refresh method in', md

def track_imports(name):
	'''Probably decrepate'''
	main = __main__.__dict__
	main.setdefault('imports', {})
	main.setdefault('import_order', [])
	main['imports'].setdefault(name, 0)
	main['imports'][name] = main['imports'][name] + 1
	main['import_order'].append(name)
	#print len(main['import_order']), '- loaded %s (%s)' % (name, main['imports'][name])