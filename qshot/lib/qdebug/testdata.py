# Various data used when debugging stuff
ANIMALS = '''aardvark alligator anteater antelope ape armadillo ass baboon
	badger bat bear beaver bighorn bison boar buffalo bull bunny burro camel
	canary cat chameleon chamois cheetah chimpanzee chinchilla chipmunk cow
	coyote crocodile crow deer dingo doe dog donkey dromedary duckbill
	elephant elk fawn ferret finch fish fox frog gazelle giraffe gnu goat
	gopher gorilla grizzly@bear ground@hog guanaco guinea@pig hamster hare
	hedgehog hippopotamus hog horse hyena ibex iguana impala jackal jaguar
	jerboa kangaroo kid kitten koala koodoo lamb lemur leopard lion lizard
	llama lovebird lynx mandrill mare mink mole mongoose monkey moose
	mountain@goat mouse mule musk@deer musk@ox muskrat mustang mynah@bird
	newt ocelot opossum orangutan otter ox panda panther parakeet parrot
	peccary pig platypus polar pony porcupine porpoise prairie@dog puma
	puppy rabbit raccoon ram rat reindeer reptile rhinoceros salamander seal
	sheep silver@fox skunk sloth snake springbok squirrel stallion steer
	tapir tiger toad turtle walrus warthog waterbuck weasel whale wildcat
	wolf wolverine wombat woodchuck'''

ANIMALS = ANIMALS.replace('\n', ' ').split(' ')
ANIMALS = sorted(
	[w.strip().replace('@',' ') for w in ANIMALS if w],
	key=lambda x: str(x).lower()
)

##ANIMALS_STR = (
##	'aardvark,alligator,anteater,antelope,ape,armadillo,ass,baboon,badger,bat,bear,beaver,bighorn,bison,boar,buffalo,bull,bunny,burro,camel,canary,cat,chameleon,chamois,cheetah,chimpanzee,chinchilla,'
##	'chipmunk,cow,coyote,crocodile,crow,deer,dingo,doe,dog,donkey,dromedary,duckbill,elephant,elk,fawn,ferret,finch,fish,fox,frog,gazelle,giraffe,gnu,goat,gopher,gorilla,grizzly_bear,'
##	'ground_hog,guanaco,guinea,pig,hamster,hare,hedgehog,hippopotamus,hog,horse,hyena,ibex,iguana,impala,jackal,jaguar,jerboa,kangaroo,kid,kitten,koala,koodoo,lamb,lemur,leopard,lion,lizard,'
##	'llama,lovebird,lynx,mandrill,mare,mink,mole,mongoose,monkey,moose,mountain_goat,mouse,mule,musk_deer,musk_ox,muskrat,mustang,mynah_bird,newt,ocelot,opossum,orangutan,otter,ox,panda,panther,'
##	'parakeet,parrot,peccary,pig,platypus,polar,pony,porcupine,porpoise,prairie_dog,puma,puppy,rabbit,raccoon,ram,rat,reindeer,reptile,rhinoceros,salamander,seal,sheep,silver_fox,skunk,sloth,snake,'
##	'springbok,squirrel,stallion,steer,tapir,tiger,toad,turtle,walrus,warthog,waterbuck,weasel,whale,wildcat,wolf,wolverine,wombat,woodchuck'
##)

ASSET_CATEGORIES = [
	'accessories', 'accessory', 'airplane', 'animal', 'appliance',
	'architecture', 'background', 'bike', 'building', 'car', 'cargo',
	'cartoon_animal', 'cartoon_human', 'Character', 'city', 'clothes', 'comp',
	'electronics', 'environment', 'exterior', 'extra', 'food', 'furniture',
	'hero', 'hospital', 'human', 'instrument', 'interior', 'kitchen',
	'kitchenware', 'leisure', 'liquid', 'lowpoly', 'machine', 'main',
	'medical', 'minor', 'misc', 'money', 'nature', 'none', 'robot', 'scene',
	'setdress', 'stationary', 'stationery', 'tool', 'toy', 'trash',
	'vegetation', 'vehicle', 'weapon'
]



CARTOON_ANIMALS = [
	{'Name': 'Donald Duck',     'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'A. platyrhynchos', 'Family': 'Anatidae', 'Year': 1934, 'Genus': 'Anas', 'Character': 'Duck', 'Class': 'Aves', 'Order': 'Anseriformes'},
	{'Name': 'Baloo',           'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'U. arctos', 'Family': 'Ursidae', 'Year': 1967, 'Genus': 'Ursus', 'Character': 'Bear', 'Class': 'Mammalia', 'Order': 'Carnivora'},
	{'Name': 'Tigger',          'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'P. tigris', 'Family': 'Felidae', 'Year': 1968, 'Genus': 'Panthera', 'Character': 'Tiger', 'Class': 'Mammalia', 'Order': 'Carnivora'},
	{'Name': 'Jerry',           'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'M. musculus', 'Family': 'Muridae', 'Year': 1940, 'Genus': 'Mus', 'Character': 'Mouse', 'Class': 'Mammalia', 'Order': 'Rodentia'},
	{'Name': 'Mickey Mouse',    'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'M. musculus', 'Family': 'Muridae', 'Year': 1928, 'Genus': 'Mus', 'Character': 'Mouse', 'Class': 'Mammalia', 'Order': 'Rodentia'},
	{'Name': 'Flik',            'Kingdom': 'Animalia', 'Phylum': 'Arthropoda', 'Species': 'F. rufa', 'Family': 'Formicidae', 'Year': 1998, 'Genus': 'Formica', 'Character': 'Ant', 'Class': 'Insecta', 'Order': 'Hymenoptera'},
	{'Name': 'Winnie the Pooh', 'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'U. teddy', 'Family': 'Ursidae', 'Year': 1926, 'Genus': 'Ursus', 'Character': 'Bear', 'Class': 'Mammalia', 'Order': 'Carnivora'},
	{'Name': 'Jiminy Cricket',  'Kingdom': 'Animalia', 'Phylum': 'Arthropoda', 'Species': 'G. campestris', 'Family': 'Gryllidae', 'Year': 1940, 'Genus': 'Gryllus', 'Character': 'Cricket', 'Class': 'Insecta', 'Order': 'Orthoptera'},
	{'Name': 'Scooby-Doo',      'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'C. lupus', 'Family': 'Canidae', 'Year': 1969, 'Subspecies': 'C. l. familiaris', 'Genus': 'Canis', 'Character': 'Dog', 'Class': 'Mammalia', 'Order': 'Carnivora'},
	{'Name': 'Nemo',            'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'A. ocellaris', 'Family': 'Pomacentridae', 'Year': 2003, 'Genus': 'Amphiprion', 'Character': 'Clownfish', 'Class': 'Actinopterygii', 'Order': 'Perciformes'},
	{'Name': 'Dory',            'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'P. hepatus', 'Family': 'Pomacentridae', 'Year': 2003, 'Genus': 'Paracanthurus', 'Character': 'Regal Blue Tang', 'Class': 'Actinopterygii', 'Order': 'Perciformes'},
	{'Name': 'SpongeBobs',       'Kingdom': 'Animalia', 'Phylum': 'Porifera', 'Species': 'S. officinalis', 'Family': 'Spongiidae', 'Year': 1999, 'Genus': 'Spongia', 'Character': 'Sea Sponge', 'Class': 'Demospongiae', 'Order': 'Dictyoceratida'},
	{'Name': 'Simba',           'Kingdom': 'Animalia', 'Phylum': 'Chordata', 'Species': 'P. leo', 'Family': 'Felidae', 'Year': 1994, 'Genus': 'Panthera', 'Character': 'Lion', 'Class': 'Mammalia', 'Order': 'Carnivora'}
]