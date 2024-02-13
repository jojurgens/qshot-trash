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

