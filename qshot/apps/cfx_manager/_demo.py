

# Data structure representing assets and their configurations
assets = {
    'ludvig': {
        'groom': {
            'shots': {
                'q014.0_s001.0': (0, False),
                'q014.0_s002.0': (1, True),
                'q014.0_s003.0': (2, True),
                'q014.0_s005.0': (0, True),
            },
            'frustum': True,
        },
        'cloth': {
            'shots': {
                'q014.0_s004.0': (1, True),
                'q014.0_s001.0': (2, False),
                'q014.0_s008.0': (0, True),
                'q014.0_s010.0': (1, True),
            },
            'frustum': True,
        }
    },
    'reodor': {
        'groom': {
            'shots': {
                'q014.0_s001.0': (2, True),
                'q014.0_s003.0': (1, True),
                'q014.0_s005.0': (0, False),
                'q014.0_s008.0': (1, True),
            },
            'frustum': False,
        },
        'cloth': {
            'shots': {
                'q014.0_s001.0': (1, True),
                'q014.0_s002.0': (0, True),
                'q014.0_s004.0': (2, True),
                'q014.0_s011.0': (0, True),
            },
            'frustum': True,
        }
    },
    'solan': {
        'groom': {
            'shots': {
                'q014.0_s001.0': (2, True),
                'q014.0_s003.0': (1, True),
                'q014.0_s005.0': (0, True),
                'q014.0_s008.0': (1, True),
            },
            'frustum': False,
        },
        'cloth': {
            'shots': {
                'q014.0_s001.0': (1, True),
                'q014.0_s002.0': (0, True),
                'q014.0_s004.0': (2, True),
                'q014.0_s011.0': (0, True),
            },
            'frustum': True,
        }
    },
}

# List of shot names used in the table
shotnames: list = [
    'q014.0_s001.0', 'q014.0_s002.0', 'q014.0_s003.0', 'q014.0_s004.0',
    'q014.0_s005.0', 'q014.0_s006.0', 'q014.0_s007.0', 'q014.0_s008.0',
    'q014.0_s009.0', 'q014.0_s010.0', 'q014.0_s011.0'
]