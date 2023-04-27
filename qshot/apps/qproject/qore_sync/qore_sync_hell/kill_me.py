
##from qshot.sql import events
##events.NO_EVENTS2 = True

def prettify(what, value):
    if value is None:
        return ''
    if what=='category':
        value = ' '.join(value.split(' ')[1:])
    return value.replace(' / ', '/').capitalize()

def chunks(lst, n):
    """Yield successive n-sized chunks from lst."""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

FUCK_THIS = None


# Reset everything:
"""
UPDATE      qshot4_dev.taskwork SET taskgroup_id=NULL;
UPDATE      qshot4_dev.task     SET taskgroup_id=NULL;
DELETE FROM qshot4_dev.taskgroup;
ALTER TABLE qshot4_dev.taskgroup AUTO_INCREMENT=1;
"""