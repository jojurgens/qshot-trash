EVENTS = """"
id"	"created_at"	"user"	"description"	"event_type"	"entity_type"	"entity_name"	"attribute_name"	"old_value"	"new_value"	"created_by"	"meta"	"entity_id"	"projectname"	"from_shotgun"	"attribute_id"	"project_id"	"table_id"
"18635388"	"2019-02-08 12:36:42"	"Carl"	"Carl changed 'newest' on Version 'q144.0_s005.0-animatic3.5-v002' from None to 2019-02-08 12:36:20.000004"	"update"	"Version"	"q144.0_s005.0-animatic3.5-v002"	"newest"	""	"2019-02-08 12:36:20"	""	"{'new_value': datetime.datetime(2019, 2, 8, 12, 36, 20, 4), 'old_value': None}"	"108764"	"sabeltann"	""	""	"1003"	"21"
"18635330"	"2019-02-08 12:36:42"	"Carl"	"Carl changed 'newest' on Version 'q144.0_s001.0-animatic3.5-v002' from None to 2019-02-08 12:36:20.000004"	"update"	"Version"	"q144.0_s001.0-animatic3.5-v002"	"newest"	""	"2019-02-08 12:36:20"	""	"{'new_value': datetime.datetime(2019, 2, 8, 12, 36, 20, 4), 'old_value': None}"	"108761"	"sabeltann"	""	""	"1003"	"21"
"17779094"	"2018-12-10 14:17:06"	"kristian.karijord"	"kristian.karijord changed 'newest' on Version 'sabeltann/q063.0_s013.0-assetsim-hair-v001' from None to 2018-12-10 00:03:32"	"update"	"Version"	"q063.0_s013.0-assetsim-hair-v001"	"newest"	""	"2018-12-10 00:03:32"	""	"{'new_value': datetime.datetime(2018, 12, 10, 0, 3, 32), 'old_value': None}"	"101523"	"sabeltann"	""	""	"1003"	"21"
"17839286"	"2018-12-15 21:54:37"	"raymond"	"raymond changed 'newest' on Version 'sabeltann/q078.0_s002.0-assetsim-main-v001' from None to 2018-12-15 15:19:32.000005"	"update"	"Version"	"q078.0_s002.0-assetsim-main-v001"	"newest"	""	"2018-12-15 15:19:32"	""	"{'new_value': datetime.datetime(2018, 12, 15, 15, 19, 32, 5), 'old_value': None}"	"102019"	"sabeltann"	""	""	"1003"	"21"
"18009324"	"2019-01-04 15:40:54"	"raymond"	"raymond changed 'newest' on Version 'sabeltann/q100.0_s001.0-assetsim-main-v001' from None to 2019-01-04 15:31:14.000004"	"update"	"Version"	"q100.0_s001.0-assetsim-main-v001"	"newest"	""	"2019-01-04 15:31:14"	""	"{'new_value': datetime.datetime(2019, 1, 4, 15, 31, 14, 4), 'old_value': None}"	"102931"	"sabeltann"	""	""	"1003"	"21"
"18188614"	"2019-01-16 09:13:33"	"kristian.karijord"	"kristian.karijord changed 'newest' on Version 'sabeltann/q100.0_s001.0-assetsim-main-v001' from 2019-01-04 15:31:14 to 2019-01-16 01:38:50.000002"	"update"	"Version"	"q100.0_s001.0-assetsim-main-v001"	"newest"	"2019-01-04 15:31:14"	"2019-01-16 01:38:50"	""	"{'new_value': datetime.datetime(2019, 1, 16, 1, 38, 50, 2), 'old_value': datetime.datetime(2019, 1, 4, 15, 31, 14)}"	"102931"	"sabeltann"	""	""	"1003"	"21"
"18210108"	"2019-01-17 08:50:13"	"kristian.karijord"	"kristian.karijord changed 'newest' on Version 'sabeltann/q100.0_s001.0-assetsim-main-v001' from 2019-01-16 01:38:50 to 2019-01-16 18:11:59.000002"	"update"	"Version"	"q100.0_s001.0-assetsim-main-v001"	"newest"	"2019-01-16 01:38:50"	"2019-01-16 18:11:59"	""	"{'new_value': datetime.datetime(2019, 1, 16, 18, 11, 59, 2), 'old_value': datetime.datetime(2019, 1, 16, 1, 38, 50)}"	"102931"	"sabeltann"	""	""	"1003"	"21"

"""
import datetime
from StringIO import StringIO
import csv
csv.register_dialect('BOLS', delimiter='\t', quotechar='"')

f = StringIO(EVENTS.strip())
reader = csv.reader(f, dialect='BOLS')
rows = [row for row in reader]
rows = [dict(zip(rows[0], row)) for row in rows[1:]]

for row in rows:
    try:
        row['meta'] = eval(row['meta'])
    except:
        row['meta'] = None
    print('\t'.join(row))

class Plugin(object):
    entity_type = ''
    attribute_name = ''

    def __init__(self, event):
        from qshot import api
        self.event = event
        entities = api.find(self.entity_type, id=int(self.event['entity_id']))
        self.entity = entities[0] if entities else None

class VersionNewest(Plugin):
    entity_type = 'Version'
    attribute_name = 'newest'

    def execute(self):
        if not self.entity:
            print('Found no Version with id %s' % self.event['entity_id'])
        elif self.entity.step=='assetsim':
            print('\nHandling assetsim version %s' % self.entity)

            # Find clothsim task on same shot
            from qshot import api
            tasks = api.find('Task',
                             shot_id=self.entity['shot_id'],
                             step='clothsim')
            if tasks:
                task = tasks[0]
                print(("    Found clothsim task: %s\n"
                       "    %s, %s") % (task, task.usernames, task.status))
            else:
                print("    Found no clothsim task")


PLUGINS = {
    (VersionNewest.entity_type, VersionNewest.attribute_name): VersionNewest
    }

for row in rows:
    ent, attr = row['entity_type'], row['attribute_name']
    if (ent, attr) in PLUGINS:
        cls = PLUGINS[ent, attr]
        processor = cls(row)
        processor.execute()