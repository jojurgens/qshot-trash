"""
The activity table is used for storing arbitrary log data about thisngs that have happened.

This module isn't used yet, and hasn't been tested. It can be called by ``db.batch_update``.

Sql Activity example, from ``set_bid_days``:
::

  Activity(code = 'update_bid_days_'+dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'),
           name = 'Update task default days',
           project_id = shots.records[0].project_id,
           projectname = 'knutsen',
           text = '\n'.join(text),
           data = CHANGES)
"""
import datetime as dt
import qshot

ACTIONS = {
    'project_gallery-add': [
        'project_gallery', 'Project Gallery - Add items',
        "{u} added {count} file{s} to {p}'s Project Gallery"],

	'project_gallery-remove': [
		'project_gallery', 'Project Gallery - Remove items',
		"{u} removed {count} entries{s} from {p}'s Project Gallery"],

    'gallery-show_as_imseq': [
        'gallery', 'Show as image sequence',
        "fisk"]
}
    

def create(changes, result, what, uuid='', entities=None):
	u = username = qshot.LoggedInUser.name.capitalize()
	p = project = entities[0]['projectname'].capitalize()
	count = len(set([x['id'] for x in changes]))
	s = ['','s'][len(entities)>1]
	
	entry = ACTIONS.get(what)
	if not entry:
		raise qshot.ArgumentError('Unknown activity type: '+what)
	group, name, description = entry

	name = entry[0].format(**locals())
	description = entry[1].format(**locals())
	code = '%s-%s' % (group, dt.datetime.now())

	print '.'*80
	print '{group} - {code} - {name}\n{description}'.format(**locals())
	print '.'*80