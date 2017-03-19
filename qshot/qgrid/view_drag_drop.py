def drag_to_nuke(entity_type, sourcedata, mimeData):
	i = 0
	nuke_readNode_text = []
	passes = []
	if isinstance(sourcedata, list):
		sourcedata = sourcedata[0] # TODO 2015-08-28: should be able to drag more than one
	if entity_type=='Shot':
		sourcedata = sourcedata['version_latest']
		if not sourcedata:
			return
		if sourcedata['projectname'] == 'solan2':
			passes = ['X1']
		else:
			passes = ['beauty']
	else:
		if sourcedata['projectname'] == 'solan2':
			passes = ['X1']
		else:
			passes = sourcedata['_render_passes'] or ''
			passes = passes.split(',')
			if 'beauty' not in passes:
				passes.append('beauty')

	for rpass in passes:
		if sourcedata['step']=='animatic' and 'solan' in sourcedata['projectname']:
			return
		footage = sourcedata['path_fullres'].replace('-beauty', '-%s'%rpass).replace('\\','/')
		layer = ''
		if sourcedata['layer']:
			layer = sourcedata['layer']+'_'

		# @project_config
		if sourcedata['projectname']:
			if sourcedata['step'] == 'shoot':
				footage = sourcedata['path_proxy'].replace('.jpg','.cr2')
			if sourcedata['step'] == 'comp':
				format = "1998 1080 0 0 1998 1080 1 "
			else:
				format = "2103 1401 0 0 2103 1401 1 "
		else:
			format = "1440 811 0 0 1440 811 1 "


		#   format "1440 811 0 0 1440 811 1 "
		entry = '''Read [[
	                     inputs 0
	                     file {file}
	                     first {first}
	                     last {last}
	                     format "{format}"
	                     origfirst {first}
	                     origlast {last}
	                     name Read_{code}
	                     origset true
	                     selected true
	                     xpos {i}
	                     ypos 50
	            ]]'''.format(
	                 file = footage,
	                 first = sourcedata['source_in'],
	                 last = sourcedata['source_out'],
		             format = format,
	                 #code = 'Read_%s%s-%s' % (sourcedata['name'], layer, rpass),
	                 code = sourcedata['code'],
	                 i = i)
		entry = entry.replace('[[', '{')
		entry = entry.replace(']]', '}')
		entry = entry.replace('\n','').replace('\t','')
		while '  ' in entry:
			entry = entry.replace('  ', ' ')
		i += 150
		nuke_readNode_text.append(entry)
		print entry

	mimeData.setText('\n'.join(nuke_readNode_text))

