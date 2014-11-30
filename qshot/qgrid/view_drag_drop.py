def drag_to_nuke(entity_type, sourcedata, mimeData):
	i = 0
	nuke_readNode_text = []
	passes = []
	if entity_type=='Shot':
		sourcedata = sourcedata['version_latest']
		if sourcedata['projectname'] == 'solan2':
			passes = ['X1']
		else:
			passes = ['beauty']
	elif sourcedata['_render_passes']:
		passes = sourcedata['_render_passes'].split(',')
		passes.append('beauty')

	for rpass in passes:
		layer = ''
		if sourcedata['layer']:
			layer = sourcedata['layer']+'_'
		entry = '''Read [[
	                     inputs 0
	                     file {file}
	                     format "1440 811 0 0 1440 811 1 "
	                     first {first}
	                     last {last}
	                     origfirst {first}
	                     origlast {last}
	                     origset true
	                     name {code}
	                     selected true
	                     xpos {i}
	                     ypos 50
	            ]]'''.format(
	                 file = sourcedata['path_fullres'].replace('-beauty', '-%s'%rpass).replace('\\','/'),
	                 first = sourcedata['source_in'],
	                 last = sourcedata['source_out'],
	                 code = 'Read_%s%s-%s' % (sourcedata['name'], layer, rpass),
	                 i = i)
		entry = entry.replace('[[', '{')
		entry = entry.replace(']]', '}')
		entry = entry.replace('\n','').replace('\t','')
		while '  ' in entry:
			entry = entry.replace('  ', ' ')
		i += 150
		nuke_readNode_text.append(entry)

	mimeData.setText('\n'.join(nuke_readNode_text))