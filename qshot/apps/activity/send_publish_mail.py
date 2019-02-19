ASSET_STEPS = ('design',
               'model',
               'look',
               'fur',
               'shapes',
               'setdress',
               'rig',
               'cloth',
               'assfx')

# If any step is published, send message to stakeholders for any defined steps
# where status isn't waiting/not ready or approved/final
# Stakeholders are normally the artist assigned to given task - and anyone
# defined as stakeholder in some table or something, dont know yet


ASSET_DEPENDENCIES = {
    'design': ['model'],
    'model': [st for st in ASSET_STEPS if st not in ('design', 'model')],
    'look': ['model'],
    'shapes': ['model', 'rig']
	}

# Overlords need to be told about every publish. Usually this will be the
# production manager and perhaps the Cg supervisor
OVERLORDS = ['martina']

# Supervisors is just that - wo ever is responsible for each step. For rig and
# sshapes, this will usually include the animation supervisor as well
SUPERVISORS = {
    'design': ['are'],
    'model': ['randi'],
    'shapes': ['randi', 'morten'],
    'rig': ['frode', 'morten'],
    'look': ['raymond', 'are']
    }

# Stakeholders are defined on a per-step basis as users that need to be told publishes.
# This should *at least* be the supervisors for the current step.
STAKEHOLDERS = {
    'design': ['rasmus'], # Actually, we have no publish functionality for design, but anyway
    'model': ['randi'],
    'rig': ['frode', 'gregor', 'morten'],
    'look': ['raymond', 'henrik.linnes']
    }

# -----------------------------------------------------------------------------

# Let's say someone published a model
entity_type, projectname, entity_name, step = \
    ('Asset', 'sabeltann', 'dingbat', 'model')

# Always add the overlords to list of recipients
recipients = [OVERLORDS]

# Then add the supervisors
recipients.extend(SUPERVISORS.get(step, []))

# Now, the stakeholders
recipients.append(STAKEHOLDERS.get(step, []))

# Look for the user assigned to the curent step. Normally this would be the same
# person as the one that published the file, but you never know
assignees = get_task_users(entity_type, projectname, entity_name, step)
recipients.extend(assignees)

# For each dependent step...
# 1. Check if the step has a `working` status (meaning not wtg, rdy, apr, fin)
# 2. Get all supes and assignees for that step
# 3. Merge with existing list of recipients
