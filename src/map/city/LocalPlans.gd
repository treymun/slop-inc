extends RefCounted

## Foreground civic works, by the place they serve. Each plan describes
## a structure, profile, material palette, height in metres and equipment.
## A desk in another town must move to that town's landing.

const CURRENT := {
	"afg": ["gate", "earthen", "clay", 6.1, "fabric"],  # Kabul
	"ago": ["port", "pedestal", "rust", 7.4, "crate"],  # Luanda
	"arg": ["port", "travelling", "black", 8.4, "lamp"],  # Buenos Aires
	"arm": ["gate", "star", "rose", 6.9, "fountain"],  # Yerevan
	"aus": ["shell", "sails", "ivory", 7.3, "belt"],  # Sydney
	"aut": ["civic", "metro", "jade", 5.4, "clock"],  # Vienna
	"aze": ["piece", "wave", "milk", 6.1, "lamp"],  # Baku
	"bdi": ["port", "outriggers", "blue", 4.2, "baskets"],  # Bujumbura
	"bel": ["civic", "iron", "black", 6.5, "flower"],  # Brussels
	"ben": ["market", "cones", "indigo", 4.2, "baskets"],  # Cotonou
	"bfa": ["gate", "spines", "brick", 5.3, "pots"],  # Ouagadougou
	"bgd": ["port", "scull", "green", 5.1, "baskets"],  # Dhaka
	"bgr": ["civic", "tram", "saffron", 4.8, "timetable"],  # Sofia
	"bih": ["civic", "fountain", "green", 5.9, "lamp"],  # Sarajevo
	"blr": ["tower", "radio", "cream", 7.9, "timetable"],  # Minsk
	"blz": ["port", "bridge", "white", 6.4, "tyres"],  # Belize City
	"bol": ["tower", "lift", "blue", 7.9, "trolley"],  # La Paz
	"bra": ["shell", "petals", "red", 4.9, "surf"],  # Rio
	"btn": ["gate", "timber", "milk", 6.8, "tile"],  # Thimphu
	"bwa": ["tower", "tank", "azure", 7.9, "pipe"],  # Gaborone
	"caf": ["port", "raft", "pine", 3.9, "rig"],  # Bangui
	"can": ["shell", "folded", "slate", 6.5, "canoe"],  # Toronto
	"cbn": ["port", "travelling", "red", 7.7, "kegs"],  # Kingston
	"che": ["cabin", "ferry", "slate", 4.7, "bench"],  # Zurich
	"chl": ["shell", "wings", "stone", 5.9, "bench"],  # Santiago
	"chn": ["shell", "arc", "red", 6.9, "lantern"],  # Shanghai
	"civ": ["shell", "truss", "cream", 5.2, "kegs"],  # Abidjan
	"cmr": ["port", "pedestal", "indigo", 6.3, "kegs"],  # Douala
	"cod": ["port", "boom", "rust", 7.6, "tyres"],  # Kinshasa
	"cog": ["tower", "spiral", "rust", 6.8, "bench"],  # Brazzaville
	"col": ["shell", "terrace", "brick", 4.9, "flower"],  # Bogotá
	"cri": ["market", "flower", "red", 4.1, "tulips"],  # San José
	"cub": ["cabin", "arcade", "teal", 5.8, "bench"],  # Havana
	"cyp": ["civic", "spring", "milk", 4.3, "pots"],  # Nicosia
	"cze": ["civic", "iron", "oxblood", 5.8, "news"],  # Prague
	"deu": ["bespoke", "hall", "sandstone", 7.0, "clock"],  # Berlin
	"dji": ["tower", "quay", "white", 6.4, "anchor"],  # Djibouti
	"dnk": ["port", "scull", "red", 4.6, "cycle"],  # Copenhagen
	"dom": ["civic", "gazebo", "ivory", 5.8, "cafe"],  # Santo Domingo
	"dza": ["gate", "arch", "honey", 6.7, "tile"],  # Algiers
	"ecu": ["cabin", "arcade", "honey", 6.2, "clock"],  # Guayaquil
	"egy": ["port", "bows", "ivory", 7.3, "sails"],  # Cairo
	"eri": ["shell", "petrol", "red", 4.2, "meter"],  # Asmara
	"esp": ["civic", "subway", "red", 4.4, "cafe"],  # Madrid
	"est": ["gate", "step", "dark", 6.7, "news"],  # Tallinn
	"eth": ["civic", "melon", "forest", 4.1, "metal"],  # Addis Ababa
	"fin": ["cabin", "gable", "ochre", 5.7, "cycle"],  # Helsinki
	"fra": ["civic", "metro", "jade", 4.8, "books"],  # Paris
	"gab": ["port", "outriggers", "fern", 4.8, "crate"],  # Libreville
	"gbr": ["civic", "tube", "oxblood", 5.6, "box"],  # London
	"geo": ["cabin", "balcony", "jade", 6.4, "pots"],  # Tbilisi
	"gha": ["gate", "lintel", "gold", 6.8, "pennants"],  # Accra
	"gin": ["port", "nets", "rust", 5.5, "baskets"],  # Conakry
	"gnb": ["market", "stall", "green", 4.9, "fabric"],  # Bissau
	"gnq": ["tower", "watch", "terracotta", 6.1, "belt"],  # Malabo
	"grc": ["gate", "colonnade", "milk", 5.7, "flower"],  # Athens
	"grl": ["cabin", "twin", "red", 5.2, "kayak"],  # Nuuk
	"gtm": ["gate", "crown", "ochre", 6.6, "pennants"],  # Guatemala City
	"gul": ["port", "pearl", "teal", 6.4, "baskets"],  # Dubai
	"guy": ["cabin", "fret", "white", 6.4, "planter"],  # Georgetown
	"hnd": ["civic", "gazebo", "blue", 4.9, "pennants"],  # Tegucigalpa
	"hrv": ["market", "flower", "crimson", 3.9, "lamp"],  # Zagreb
	"hti": ["market", "iron", "red", 6.1, "pots"],  # Port-au-Prince
	"hun": ["cabin", "station", "jade", 6.6, "lamp"],  # Budapest
	"idn": ["shell", "folded", "rust", 5.4, "pennants"],  # Jakarta
	"ind": ["gate", "arch", "honey", 7.8, "belt"],  # Mumbai
	"irl": ["port", "drawbridge", "black", 5.4, "cycle"],  # Dublin
	"irn": ["gate", "star", "lapis", 8.4, "books"],  # Tehran
	"irq": ["gate", "dome", "brick", 7.8, "pots"],  # Baghdad
	"isl": ["port", "drydock", "blue", 6.3, "buoys"],  # Reykjavík
	"isr": ["shell", "terrace", "milk", 5.6, "pots"],  # Tel Aviv
	"ita": ["civic", "arcade", "green", 6.4, "cafe"],  # Milan
	"jor": ["gate", "earthen", "rose", 7.0, "pipe"],  # Amman
	"jpn": ["bespoke", "alley", "ink", 7.0, "lantern"],  # Tokyo
	"kaz": ["shell", "facets", "lapis", 6.8, "bench"],  # Almaty
	"ken": ["tower", "spiral", "clay", 8.8, "news"],  # Nairobi
	"kgz": ["tower", "clock", "jade", 7.3, "poster"],  # Bishkek
	"khm": ["civic", "pagoda", "copper", 7.6, "pots"],  # Phnom Penh
	"kor": ["shell", "wings", "teal", 6.6, "lantern"],  # Seoul
	"lao": ["port", "shrine", "gold", 5.3, "flower"],  # Vientiane
	"lbn": ["civic", "rotunda", "ink", 6.3, "cafe"],  # Beirut
	"lbr": ["port", "gantry", "red", 6.6, "kegs"],  # Monrovia
	"lby": ["gate", "parapet", "ivory", 6.0, "anchor"],  # Tripoli
	"lka": ["cabin", "station", "red", 5.1, "parcels"],  # Colombo
	"lso": ["market", "iron", "teal", 4.9, "fabric"],  # Maseru
	"ltu": ["tower", "bell", "milk", 7.4, "lamp"],  # Vilnius
	"lva": ["cabin", "dormer", "jade", 7.0, "clock"],  # Riga
	"mar": ["gate", "screen", "milk", 7.2, "tile"],  # Casablanca
	"mda": ["gate", "crown", "cream", 5.8, "books"],  # Chisinau
	"mdg": ["cabin", "gable", "brick", 6.9, "planter"],  # Antananarivo
	"mex": ["market", "arcade", "red", 5.3, "pennants"],  # Mexico City
	"mli": ["cabin", "earthen", "clay", 5.8, "pots"],  # Bamako
	"mmr": ["civic", "pagoda", "gold", 8.0, "flower"],  # Yangon
	"mng": ["cabin", "round", "azure", 4.4, "rails"],  # Ulaanbaatar
	"moz": ["civic", "iron", "jade", 5.7, "clock"],  # Maputo
	"mrt": ["market", "sails", "indigo", 5.4, "fabric"],  # Nouakchott
	"mwi": ["market", "stall", "rust", 3.6, "baskets"],  # Lilongwe
	"mys": ["gate", "arch", "ivory", 7.4, "lamp"],  # Kuala Lumpur
	"nam": ["tower", "wind", "rust", 8.4, "pipe"],  # Windhoek
	"ner": ["port", "nets", "fern", 4.2, "canoe"],  # Niamey
	"nga": ["port", "ramp", "ochre", 6.4, "tyres"],  # Lagos
	"nic": ["tower", "bell", "ivory", 7.2, "pots"],  # Managua
	"nld": ["port", "drawbridge", "ivory", 6.8, "tulips"],  # Amsterdam
	"nor": ["port", "winch", "slate", 6.6, "tyres"],  # Oslo
	"npl": ["civic", "pagoda", "brick", 7.3, "lamp"],  # Kathmandu
	"nzl": ["port", "jib", "ink", 8.3, "sails"],  # Auckland
	"omn": ["cabin", "windtower", "honey", 8.4, "pots"],  # Muscat
	"pac": ["cabin", "woven", "cane", 6.2, "basket"],  # Suva
	"pak": ["gate", "dome", "saffron", 7.2, "parcels"],  # Karachi
	"pan": ["tower", "lift", "mint", 7.8, "belt"],  # Panama City
	"per": ["cabin", "balcony", "ochre", 6.8, "cafe"],  # Lima
	"phl": ["port", "steam", "rust", 5.4, "lamp"],  # Manila
	"png": ["cabin", "woven", "rust", 6.8, "canoe"],  # Port Moresby
	"pol": ["tower", "clock", "red", 8.3, "timetable"],  # Warsaw
	"prk": ["piece", "torch", "brick", 8.7, "lamp"],  # Pyongyang
	"prt": ["civic", "tram", "gold", 4.5, "tile"],  # Lisbon
	"pry": ["cabin", "arcade", "ochre", 4.8, "cafe"],  # Asunción
	"rou": ["civic", "iron", "green", 4.7, "books"],  # Bucharest
	"rus": ["shell", "spire", "jade", 8.2, "bench"],  # Moscow
	"rwa": ["shell", "sails", "green", 6.3, "cycle"],  # Kigali
	"sau": ["shell", "needles", "cream", 8.8, "lamp"],  # Riyadh
	"sdn": ["port", "jib", "rust", 7.2, "metal"],  # Khartoum
	"sen": ["piece", "star", "gold", 6.2, "bench"],  # Dakar
	"sle": ["cabin", "saltbox", "blue", 5.3, "baskets"],  # Freetown
	"slv": ["piece", "wave", "mint", 5.8, "fountain"],  # San Salvador
	"som": ["cabin", "coral", "milk", 5.2, "rig"],  # Mogadishu
	"srb": ["tower", "mine", "rust", 6.1, "clock"],  # Belgrade
	"ssd": ["port", "raft", "indigo", 4.3, "baskets"],  # Juba
	"sur": ["cabin", "twin", "white", 6.7, "crate"],  # Paramaribo
	"svk": ["gate", "watch", "rust", 7.1, "clock"],  # Bratislava
	"svn": ["civic", "rotunda", "milk", 5.1, "flower"],  # Ljubljana
	"swe": ["tower", "turret", "copper", 7.2, "cycle"],  # Stockholm
	"swz": ["market", "cones", "red", 5.3, "pots"],  # Mbabane
	"syr": ["gate", "lattice", "ochre", 7.9, "metal"],  # Damascus
	"tcd": ["tower", "tank", "brick", 6.7, "pots"],  # N'Djamena
	"tgo": ["market", "arcade", "azure", 4.1, "fabric"],  # Lomé
	"tha": ["port", "shrine", "crimson", 6.7, "lantern"],  # Bangkok
	"tjk": ["civic", "melon", "jade", 5.6, "fountain"],  # Dushanbe
	"tkm": ["piece", "torch", "milk", 8.0, "rails"],  # Ashgabat
	"tls": ["port", "bows", "indigo", 4.6, "rig"],  # Dili
	"tun": ["gate", "star", "jade", 5.6, "pots"],  # Tunis
	"tur": ["cabin", "ferry", "green", 6.1, "clock"],  # Istanbul
	"twn": ["gate", "timber", "crimson", 7.7, "lantern"],  # Taipei
	"tza": ["port", "sail", "teal", 6.9, "parcels"],  # Dar es Salaam
	"uga": ["market", "flower", "green", 5.1, "baskets"],  # Kampala
	"ukr": ["tower", "turret", "jade", 7.7, "flower"],  # Kyiv
	"ury": ["tower", "spiral", "blue", 7.6, "belt"],  # Montevideo
	"usa": ["civic", "subway", "black", 4.0, "news"],  # New York
	"uzb": ["civic", "melon", "lapis", 7.1, "tile"],  # Tashkent
	"ven": ["shell", "petals", "amber", 6.3, "trolley"],  # Caracas
	"vnm": ["civic", "pagoda", "red", 6.6, "lantern"],  # Hanoi
	"wbk": ["piece", "needles", "oxblood", 7.0, "bench"],  # Tirana
	"yem": ["gate", "watch", "clay", 6.1, "kegs"],  # Aden
	"zaf": ["tower", "mine", "ochre", 8.3, "pipe"],  # Johannesburg
	"zmb": ["shell", "petals", "teal", 5.7, "books"],  # Lusaka
	"zwe": ["shell", "truss", "teal", 6.7, "poster"],  # Harare
}

const ARCHIVE := {
	"afg": ["gate", "earthen", "clay", 5.6, "fabric"],  # Kabul
	"ago": ["port", "jib", "rust", 7.6, "kegs"],  # Luanda
	"arg": ["port", "pedestal", "red", 7.3, "parcels"],  # Buenos Aires
	"arm": ["civic", "spring", "rose", 5.1, "flower"],  # Erivan
	"aus": ["cabin", "station", "cream", 6.4, "belt"],  # Sydney
	"aut": ["civic", "metro", "mint", 5.8, "poster"],  # Vienna
	"aze": ["tower", "mine", "black", 8.7, "pipe"],  # Baku
	"bel": ["gate", "step", "oxblood", 6.1, "news"],  # Antwerp
	"bgr": ["civic", "fountain", "lapis", 6.4, "books"],  # Sofia
	"blr": ["tower", "tank", "brick", 8.4, "lamp"],  # Minsk
	"blz": ["port", "bridge", "black", 5.1, "kegs"],  # Belize
	"bol": ["gate", "arch", "brick", 7.1, "fabric"],  # La Paz
	"bra": ["civic", "gazebo", "jade", 5.6, "cycle"],  # Rio de Janeiro
	"bri": ["port", "bows", "cane", 5.3, "net"],  # Berbera
	"btn": ["gate", "timber", "white", 7.1, "lantern"],  # Punakha
	"bwa": ["tower", "tank", "ochre", 7.4, "pipe"],  # Mafeking
	"can": ["port", "jib", "black", 8.6, "tyres"],  # Montreal
	"cbn": ["cabin", "fret", "azure", 6.2, "kegs"],  # Kingston
	"che": ["port", "steam", "black", 5.6, "clock"],  # Geneva
	"chl": ["tower", "lift", "slate", 8.4, "trolley"],  # Valparaíso
	"chn": ["cabin", "station", "ink", 5.8, "lantern"],  # Shanghai
	"cmr": ["port", "winch", "slate", 5.6, "parcels"],  # Douala
	"cod": ["port", "steam", "rust", 6.9, "pipe"],  # Léopoldville
	"col": ["civic", "spring", "red", 4.4, "planter"],  # Bogotá
	"cri": ["market", "stall", "red", 4.3, "tulips"],  # San José
	"cub": ["cabin", "arcade", "mint", 6.3, "bench"],  # Havana
	"cyp": ["civic", "fountain", "jade", 5.3, "pots"],  # Nicosia
	"cze": ["civic", "tram", "black", 4.3, "lantern"],  # Prague
	"deu": ["bespoke", "hall", "cream", 7.0, "clock"],  # Berlin
	"dji": ["tower", "watch", "blue", 6.7, "lamp"],  # Djibouti
	"dnk": ["port", "winch", "rust", 4.8, "buoys"],  # Copenhagen
	"dom": ["gate", "colonnade", "ochre", 5.7, "pennants"],  # Santo Domingo
	"dza": ["gate", "screen", "milk", 6.1, "metal"],  # Algiers
	"ecu": ["cabin", "balcony", "jade", 5.3, "parcels"],  # Guayaquil
	"egy": ["port", "bows", "green", 7.7, "sails"],  # Cairo
	"eri": ["civic", "arcade", "terracotta", 5.6, "metal"],  # Asmara
	"esp": ["civic", "iron", "oxblood", 5.6, "news"],  # Madrid
	"est": ["gate", "step", "brick", 7.2, "lamp"],  # Reval
	"eth": ["gate", "timber", "ochre", 5.8, "baskets"],  # Addis Ababa
	"fin": ["cabin", "twin", "ochre", 6.2, "crate"],  # Helsingfors
	"fra": ["civic", "metro", "jade", 4.0, "lamp"],  # Paris
	"fre": ["cabin", "fret", "teal", 5.3, "pots"],  # Cayenne
	"gbr": ["civic", "tube", "oxblood", 4.6, "news"],  # London
	"geo": ["cabin", "balcony", "lapis", 7.5, "cafe"],  # Tiflis
	"gha": ["port", "gantry", "rust", 5.7, "baskets"],  # Accra
	"gnb": ["port", "nets", "ink", 4.9, "rig"],  # Bissau
	"gnq": ["cabin", "fret", "ivory", 5.9, "flower"],  # Santa Isabel
	"grc": ["tower", "quay", "ivory", 7.3, "anchor"],  # Salonika
	"grl": ["cabin", "saltbox", "ochre", 4.8, "kayak"],  # Godthaab
	"gtm": ["civic", "rotunda", "honey", 6.2, "cafe"],  # Guatemala City
	"gul": ["cabin", "windtower", "clay", 6.9, "baskets"],  # Dubai
	"guy": ["cabin", "fret", "honey", 7.2, "baskets"],  # Georgetown
	"hnd": ["market", "stall", "blue", 4.6, "pots"],  # Tegucigalpa
	"hti": ["market", "iron", "red", 5.9, "pots"],  # Port-au-Prince
	"hun": ["cabin", "station", "rust", 5.9, "bench"],  # Budapest
	"idn": ["port", "bridge", "cream", 6.3, "parcels"],  # Batavia
	"ind": ["gate", "dome", "honey", 7.3, "clock"],  # Bombay
	"irn": ["gate", "star", "lapis", 7.3, "tile"],  # Tehran
	"irq": ["gate", "dome", "clay", 6.6, "pots"],  # Baghdad
	"isl": ["port", "drydock", "ink", 5.4, "buoys"],  # Reykjavík
	"isr": ["tower", "bell", "honey", 7.6, "clock"],  # Jaffa
	"ita": ["cabin", "arcade", "ochre", 5.1, "cafe"],  # Naples
	"jpn": ["civic", "pagoda", "ink", 5.8, "lantern"],  # Tokyo
	"ken": ["gate", "parapet", "cream", 6.4, "lamp"],  # Mombasa
	"lbr": ["port", "raft", "red", 4.8, "canoe"],  # Monrovia
	"lby": ["gate", "arch", "honey", 5.8, "pots"],  # Tripoli
	"lka": ["cabin", "gable", "jade", 5.1, "clock"],  # Colombo
	"lso": ["market", "cones", "cane", 4.1, "fabric"],  # Maseru
	"ltu": ["tower", "watch", "clay", 6.3, "crate"],  # Kovno
	"lva": ["cabin", "dormer", "clay", 6.8, "crate"],  # Riga
	"mar": ["gate", "arch", "chalk", 6.3, "tile"],  # Tangier
	"mdg": ["cabin", "gable", "terracotta", 6.3, "baskets"],  # Tananarive
	"mex": ["civic", "gazebo", "green", 6.8, "pennants"],  # Mexico City
	"mli": ["port", "nets", "rust", 4.6, "baskets"],  # Dakar
	"mng": ["cabin", "round", "white", 5.2, "pennants"],  # Urga
	"moz": ["civic", "iron", "jade", 6.0, "lamp"],  # Lourenço Marques
	"mwi": ["cabin", "gable", "brick", 5.3, "parcels"],  # Blantyre
	"mys": ["cabin", "arcade", "white", 5.7, "cycle"],  # Singapore
	"nej": ["gate", "watch", "clay", 7.8, "pennants"],  # Riyadh
	"new": ["cabin", "twin", "red", 6.2, "net"],  # St John's
	"nga": ["port", "boom", "red", 6.8, "kegs"],  # Lagos
	"nic": ["tower", "turret", "ochre", 6.9, "bench"],  # Managua
	"nld": ["port", "drawbridge", "green", 7.4, "cycle"],  # Amsterdam
	"nor": ["cabin", "gable", "oxblood", 6.1, "buoys"],  # Christiania
	"npl": ["civic", "pagoda", "red", 7.7, "pots"],  # Kathmandu
	"nzl": ["tower", "clock", "ivory", 7.1, "belt"],  # Wellington
	"omn": ["cabin", "windtower", "cream", 7.7, "pots"],  # Muscat
	"pac": ["cabin", "woven", "fern", 6.2, "baskets"],  # Suva
	"pan": ["port", "travelling", "rust", 8.6, "tyres"],  # Colón
	"per": ["cabin", "balcony", "honey", 7.4, "flower"],  # Lima
	"phl": ["cabin", "balcony", "terracotta", 5.9, "bench"],  # Manila
	"png": ["port", "outriggers", "rust", 4.7, "net"],  # Port Moresby
	"pol": ["civic", "tram", "crimson", 4.7, "parcels"],  # Warsaw
	"prt": ["market", "iron", "slate", 5.7, "tile"],  # Lisbon
	"pry": ["tower", "bell", "brick", 6.0, "planter"],  # Asunción
	"rou": ["gate", "crown", "honey", 6.4, "clock"],  # Bucharest
	"rus": ["port", "drawbridge", "slate", 7.9, "lamp"],  # Petrograd
	"rwa": ["cabin", "woven", "cane", 5.2, "canoe"],  # Usumbura
	"sau": ["cabin", "coral", "green", 7.6, "pots"],  # Jeddah
	"sdn": ["port", "gantry", "blue", 6.4, "metal"],  # Khartoum
	"sle": ["cabin", "saltbox", "green", 6.4, "baskets"],  # Freetown
	"slv": ["market", "arcade", "saffron", 5.3, "fabric"],  # San Salvador
	"som": ["cabin", "coral", "honey", 5.3, "rig"],  # Mogadishu
	"spa": ["gate", "earthen", "cream", 5.7, "crate"],  # Villa Cisneros
	"srb": ["gate", "crown", "cream", 6.1, "lamp"],  # Belgrade
	"sur": ["cabin", "twin", "mint", 5.5, "lamp"],  # Paramaribo
	"swe": ["tower", "turret", "red", 8.4, "lamp"],  # Stockholm
	"swz": ["tower", "wind", "rust", 7.7, "baskets"],  # Mbabane
	"syr": ["gate", "lattice", "honey", 7.3, "metal"],  # Damascus
	"tcd": ["port", "raft", "cane", 4.0, "kegs"],  # Brazzaville
	"tgo": ["port", "boom", "blue", 5.4, "baskets"],  # Lomé
	"tha": ["port", "shrine", "gold", 5.7, "flower"],  # Bangkok
	"tib": ["gate", "spines", "ivory", 6.2, "pennants"],  # Lhasa
	"tun": ["gate", "crown", "jade", 6.1, "pots"],  # Tunis
	"tur": ["cabin", "ferry", "milk", 5.7, "clock"],  # Constantinople
	"tza": ["port", "sail", "green", 7.3, "parcels"],  # Dar es Salaam
	"uga": ["market", "flower", "forest", 4.6, "baskets"],  # Kampala
	"ukr": ["tower", "turret", "green", 8.3, "bell"],  # Kiev
	"ury": ["port", "pedestal", "black", 7.9, "clock"],  # Montevideo
	"usa": ["tower", "tank", "rust", 8.3, "news"],  # New York
	"ven": ["tower", "bell", "ivory", 8.2, "fountain"],  # Caracas
	"vnm": ["port", "scull", "green", 4.6, "lantern"],  # Saigon
	"wbk": ["gate", "parapet", "slate", 6.2, "parcels"],  # Durazzo
	"yem": ["gate", "watch", "clay", 6.9, "kegs"],  # Aden
	"zaf": ["port", "travelling", "black", 7.3, "crate"],  # Cape Town
	"zmb": ["tower", "wind", "black", 8.3, "crate"],  # Livingstone
	"zwe": ["tower", "clock", "brick", 7.1, "bench"],  # Salisbury
}

const OUTPOST := {
	"Hobart": ["port", "drydock", "slate", 6.3, "anchor"],
	"Antwerp": ["gate", "step", "red", 7.7, "timetable"],
	"Recife": ["port", "bridge", "green", 6.1, "cycle"],
	"Surabaya": ["port", "boom", "black", 6.8, "rig"],
	"Kolkata": ["port", "ramp", "dark", 6.4, "parcels"],
	"Yokohama": ["port", "signal", "red", 8.3, "clock"],
	"Toamasina": ["port", "outriggers", "azure", 4.1, "net"],
	"Ciudad Juárez": ["tower", "tank", "teal", 6.8, "poster"],
	"George Town": ["market", "arcade", "jade", 5.5, "lantern"],
	"Rotterdam": ["port", "gantry", "red", 8.7, "belt"],
	"Bergen": ["cabin", "twin", "oxblood", 6.7, "buoys"],
	"Lyttelton": ["port", "travelling", "ochre", 7.6, "pipe"],
	"Arequipa": ["gate", "arch", "milk", 6.5, "pots"],
	"Porto": ["cabin", "dormer", "rust", 5.7, "tile"],
	"El Paso": ["gate", "lintel", "clay", 6.1, "timetable"],
}

const HISTORIC_OUTPOST := {
	"Hobart": ["port", "winch", "ochre", 5.4, "belt"],
	"Recife": ["port", "bridge", "dark", 5.2, "anchor"],
	"Surabaya": ["port", "jib", "jade", 6.5, "parcels"],
	"Calcutta": ["port", "ramp", "oxblood", 6.9, "baskets"],
	"Yokohama": ["port", "customs", "ink", 7.1, "lantern"],
	"Tamatave": ["port", "outriggers", "cane", 4.4, "net"],
	"Ciudad Juárez": ["market", "stall", "terracotta", 4.6, "metal"],
	"George Town": ["market", "arcade", "mint", 4.7, "lantern"],
	"Rotterdam": ["port", "drawbridge", "black", 6.9, "crate"],
	"Bergen": ["cabin", "twin", "red", 6.2, "kegs"],
	"Lyttelton": ["port", "gantry", "rust", 6.1, "pipe"],
	"Arequipa": ["gate", "arch", "ivory", 6.3, "metal"],
	"Porto": ["cabin", "dormer", "ochre", 6.3, "tile"],
	"El Paso": ["tower", "wind", "dark", 7.1, "crate"],
}

static func get_plan(place:Dictionary) -> Array:
	var alternate:Dictionary=HISTORIC_OUTPOST if place.archive else OUTPOST
	if alternate.has(place.city):return alternate[place.city]
	var primary:Dictionary=ARCHIVE if place.archive else CURRENT
	return primary.get(place.region,[])
