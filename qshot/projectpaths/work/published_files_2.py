from qshot.sql.model import PublishEvent, ProjectFile

pub = PublishEvent('odd_model_pub01')
X = 'N:/odd/asset/char/odd/'
f_work = ProjectFile(X+'odd/dev/odd_model_v001.ma', category='workfile')
f_work.publish_events.append(pub)

f_snapshot = ProjectFile(X+'odd/model/dev/snapshots/odd_model_v001_snapshot.ma', 
                        category='snapshot', publish_event=pub)
f_release1 = ProjectFile(X+'odd/model/odd_model.mb',  category='release', publish_event=pub)
f_release2 = ProjectFile(X+'odd/model/odd_model.abc', category='release', publish_event=pub)
f_public   = ProjectFile(X+'odd.mb',                  category='public',  publish_event=pub)
pub.add_to_session()
pub.commit()
