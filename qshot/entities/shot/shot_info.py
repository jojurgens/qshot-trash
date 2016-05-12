

def get_reel_summary_html(cutdata):
	if not cutdata:
		return ''
	from qshot.lib.edl.timecode import f2t
	keys = ['reel', 'number', 'edit_in', 'edit_out', 'source_in', 'source_out', 'clip_name']
	text = []
	for cut in cutdata:
		try:
			dct = dict(zip(keys, cut))
			dct['edit_in'] = f2t(dct['edit_in'])
			dct['edit_out'] = f2t(dct['edit_out'])
			dct.update({'grey': '<font color=grey>',
				                '/font': '</font>'})
			TABLE = False
			if TABLE:
				text.append("""
					<table>
					  <tr><td>{grey}Reel/Cut:{/font} </td><td> {reel}/{number}</td></tr>
					  <tr><td>{grey}Source in/out:{/font} </td><td> {source_in} - {source_out}</td></tr>
					  <tr><td>{grey}Edit in/out:{/font} </td><td> {edit_in} - {edit_out}</td></tr>
					</table>
					""".format(**dct))
			else:
				text.append(('{grey}Reel/Cut:{/font} {reel}/{number}, '
					             '{grey}Source:{/font} {source_in} - {source_out}, '
					             '{grey}Edit:{/font} {edit_in} - {edit_out}').format(**dct))
		except Exception as err:
			text.append('<font color=grey>%s</font>' % repr(err))
	return '<br>'.join(text)
