extends RefCounted
## The dates on the envelopes are the dates of the letters, not file labels.
## Each pair is a separate incident. A common zero is the first frame for
## which both sources have a picture, never a fixed fraction of the clip.
const Bench := preload("res://src/ui/TapeBench.gd")
const Notes := preload("res://src/ui/TapeNotes.gd")
const ENCLOSURE := 3
const LETTERS := [
	{
		"id":"pipes", "title":"The pipes", "date":"17 APR 1997", "from":"Kit",
		"a":["tape:sy_sweating",46], "b":["tape:tx_water",56], "margin":.49,
		"clue":"Mark the knock when the fridge starts and the tap stops.",
		"a_hint":"Listen for a motor in the kitchen.",
		"b_hint":"Watch the water above the glass.",
		"letter":"Dear Edie,\n\nYou left the gas bill in the chute again. You owe three shillings and sixpence. I slid it under the door of No. 6 and the man there opened up in his socks to tell me there hadn't been gas in this building since the war.\n\nWhich war, Edie?"
	},
	{
		"id":"cup", "title":"One drop", "date":"28 JUN 1919", "from":"Edie",
		"a":["film:sy_sweating",29], "b":["film:sy_sneezing",83], "margin":.51,
		"clue":"Mark the drop in the cup that coincides with a blast.",
		"a_hint":"Find the sound of tin on wood.",
		"b_hint":"Look for earth hitting canvas.",
		"letter":"Dear Kit,\n\nIt was kind of you to return the bill. Six is a washhouse. My brother Tom sleeps up there between turns. When he came back from the line he used to put his tin cup upside down over the drain.\n\nHe says you have a terribly loud kitchen."
	},
	{
		"id":"latch", "title":"The landing", "date":"13 MAY 1997", "from":"Kit",
		"a":["tape:sy_paranoia",59], "b":["film:sy_paranoia",97], "margin":.5,
		"clue":"Mark the sound of one door opening as a latch drops.",
		"a_hint":"Catch the creak of the spring.",
		"b_hint":"The runner pulls the gate behind him.",
		"letter":"Dear Edie,\n\nI know what the brass flap is for now. You can drop a note down it and get an answer before you take your fingers out. I tried to keep hold of the corner.\n\nSomeone on your landing put their thumb on mine and waited very politely for me to let go."
	},
	{
		"id":"turn", "title":"Inspection", "date":"06 DEC 1919", "from":"Edie",
		"a":["film:ab_hive",46], "b":["tape:ab_hive",57], "margin":.58,
		"clue":"Mark the first turn when three straps tighten at once.",
		"a_hint":"Listen for the straps, before the boots.",
		"b_hint":"Three breaths answer the first ring.",
		"letter":"Dear Kit,\n\nThree men came to count the tenants this morning. Tom said they were the same ones he saw out on the range. The first one looked up at the chute. The other two had their backs to it and looked up at the same instant.\n\nI put you down as my sister."
	},
	{
		"id":"wire", "title":"Reception", "date":"04 NOV 1920", "from":"Edie",
		"a":["tape:ev_discovered",108], "b":["film:hi_wireless",67], "margin":.59,
		"clue":"Mark the broken voice when the living room goes dark.",
		"a_hint":"Wait for the lamp to go out.",
		"b_hint":"It comes after the whistle.",
		"letter":"Dear Kit,\n\nTom has a crystal set now. He says your end is all right again. Last night a lady put a piece of paper down on her desk and read out the names of every family on our stairs.\n\nShe called us the Vale girls. I liked that so much I missed the rest."
	},
	{
		"id":"bell", "title":"Night delivery", "date":"16 MAY 1997", "from":"Kit",
		"a":["tape:ab_risen",149], "b":["film:ev_all_infected",132], "margin":.63,
		"clue":"Mark the third ring at the desk when a bell answers at sea.",
		"a_hint":"Skip the first two rings. Wait for the squeak.",
		"b_hint":"The bell follows the horn.",
		"letter":"Dear Edie,\n\nIf you hear three rings, stay inside. They've been collecting things from empty flats and leaving little blue tickets behind. Someone has written my name on the ticket on your door.\n\nIt says to bring my half to the desk. Do you suppose they mean you?"
	},
	{
		"id":"face", "title":"A forwarding address", "date":"14 MAR 2055", "from":"Both hands",
		"a":["tape:ns_relay",146], "b":["tape:ns_berlin",146], "margin":.70,
		"clue":"Mark the face that looks out of B04 on just one copy.",
		"a_hint":"Look behind the woman as she sits up.",
		"b_hint":"On this copy the drawer stays shut.",
		"letter":"Postmaster,\n\nPlease deliver our letters to the address below. You can keep the key. We found that if we both lean on the landing door from our own sides at once, it opens on to a very ordinary little street.\n\nThere is a place here that does our hair for half price on Tuesdays."
	}
]



# Facts about the sleeve and the route to it. These can be printed while
# sealed. Never consult the tape title, transcript, thumbnails or field note.
const ROUTES := {
	"tape:sy_sweating":"After 1919, look through Symptoms in Evolve. Think of heat.",
	"tape:tx_water":"After 1919, check the water icons in Transmission.",
	"film:sy_sweating":"Open Symptoms in a 1919 campaign. Look for a damp collar.",
	"film:sy_sneezing":"In 1919, check Symptoms for a sneeze.",
	"tape:sy_paranoia":"After 1919, look for a fearful mind in Symptoms.",
	"film:sy_paranoia":"In 1919, look for fear in Symptoms.",
	"film:ab_hive":"Choose Parasite in 1919. Inspect Neural Hooks in Abilities.",
	"tape:ab_hive":"After 1919, inspect Neural Hooks as Parasite.",
	"tape:ev_discovered":"After 1919, watch the report when the illness is named.",
	"film:hi_wireless":"In a 1919 game, find the wireless report of 2 November 1920.",
	"tape:ab_risen":"After 1919, choose Revenant. Inspect Restless Dead in Undeath.",
	"film:ev_all_infected":"Check the report when every nation has cases in 1919.",
	"tape:ns_relay":"Open the copy from Vienna in the Night Shift case file.",
	"tape:ns_berlin":"Open the inventory in Night Shift's case file."
}


# A route is a suggestion for a new game. It carries the public envelope
# number through setup, never a clip, title, hidden answer or campaign save.
static func find_letter(source:String) -> int:
	for i in LETTERS.size():
		if source in [LETTERS[i].a[0],LETTERS[i].b[0]]:return i
	return -1


static func missing(letter:Dictionary,side:=-1) -> String:
	for i in 2:
		if side!=-1 and side!=i:continue
		var entry:Array=letter.a if i==0 else letter.b
		if not Notes.seen(_source(entry)):return str(entry[0])
	return ""


static func route(source:String) -> Dictionary:
	var i:=find_letter(source)
	if i<0:return {}
	var letter:Dictionary=LETTERS[i]
	if letter.id=="face":return {"button":"Find Night Shift","request":"night_shift"}
	var film:=source.begins_with("film:")
	var era:="e1919" if film else ("modern" if GameState.career.get("last_era","")=="modern" else "e2019")
	var year:="1919" if film else (str(SimData.get_shared().era_start_year(era)) if era=="modern" else "2019")
	var role:="parasite" if source.ends_with("ab_hive") else ("revenant" if source.ends_with("ab_risen") else "")
	return {"button":"Set up "+year,"request":source,"era":era,"role":role,"year":year,"title":letter.title}


static func delivery_slip(letter:Dictionary) -> String:
	var lines:=PackedStringArray()
	for index in 2:
		var source:Array=letter.a if index==0 else letter.b
		var found:=Notes.seen(_source(source))
		var route:=str(ROUTES.get(source[0],"Look in the archive."))
		lines.append(("A     " if index==0 else "B     ")+("Already in your archive." if found else route))
	return "\n".join(lines)


static func archive_hint() -> String:
	var n:=count_waiting()
	if n==0:return "Inspect recordings side by side or look for Dead Letters."
	if n==1:return "One letter is ready. Choose Letters in the archive."
	return "%d letters are ready. Choose Letters in the archive."%n


static func _source(entry: Array) -> Dictionary:
	var parts:=str(entry[0]).split(":")
	return {"id":parts[1],"film":parts[0]=="film"}


static func ready(letter: Dictionary) -> bool:
	return Notes.seen(_source(letter.a)) and Notes.seen(_source(letter.b))


static func filed(letter: Dictionary) -> bool:
	var records=Notes.get_pref("letters",{})
	var record=records.get(letter.id) if records is Dictionary else null
	return record is Dictionary and typeof(record.get("at")) in [TYPE_INT,TYPE_FLOAT] and is_finite(float(record.at)) and ready(letter)


static func replay_position(letter:Dictionary,pair:Dictionary) -> float:
	if not filed(letter):return 0.
	var at:=float(Notes.get_pref("letters",{})[letter.id].at)
	return at if absf(at-pair.at)<=pair.margin+.00001 else float(pair.at)


static func replay_source(letter:Dictionary) -> int:
	if not filed(letter):return 0
	return 1 if Notes.get_pref("letters",{})[letter.id].get("ear")==1 else 0


static func count_filed() -> int:
	var count:=0
	for letter in LETTERS:
		if filed(letter):count+=1
	return count


static func count_waiting() -> int:
	var count:=0
	for letter in LETTERS:
		if ready(letter) and not filed(letter):count+=1
	return count


static func address(entry:Array) -> Dictionary:
	var source:=_source(entry)
	if not Notes.seen(source):
		var data:Dictionary=preload("res://src/ui/TapeMonitor.gd").index_entries(source.film).get(source.id,{})
		var shelf:="1919 film" if source.film else "Video"
		if data.has("case8"):shelf="Case file"
		return {"sealed":true,"ref":"%s  %03d"%[shelf,int(data.get("no",0))]}
	var row:=Bench.describe(source)
	row.sealed=false
	return row


static func _time(row: Dictionary, frame: int) -> float:
	# The original acting clock starts at 1 and runs at 30 Hz for both
	# cameras. Choose the nearest projected frame on a film print.
	return roundf(float(frame-1)*row.rate/30.)/row.rate


static func match_pair(letter:Dictionary) -> Dictionary:
	if not ready(letter):return {}
	var a:=address(letter.a)
	var b:=address(letter.b)
	if not Bench.valid(a) or not Bench.valid(b):return {}
	var aa:=_time(a,letter.a[1])
	var bb:=_time(b,letter.b[1])
	if aa>=a.seconds or bb>=b.seconds:return {}
	var when:=minf(aa,bb)
	a.offset=aa-when
	b.offset=bb-when
	return {"a":a,"b":b,"at":when,"margin":letter.margin}


# Pull only the marked frame out of the print file. The short header is
# followed by little-endian byte positions and one JPEG per accepted frame.
static func photograph(letter:Dictionary,pair:Dictionary,side:int) -> Dictionary:
	if not filed(letter) or pair.is_empty() or side not in [0,1]:return {}
	var row:Dictionary=pair.a if side==0 else pair.b
	var fps:=int(row.rate)
	var clock:=replay_position(letter,pair)+float(row.offset)
	var frame:=floori(clock*fps+.001)
	var path:="res://assets/letters/proofs/%s_%d.bin"%[letter.id,side]
	var f:=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()<24:return {}
	if f.get_buffer(4).get_string_from_ascii()!="SLP8" or f.get_32()!=fps:return {}
	var index:=frame-f.get_32()
	var count:=f.get_32()
	if count>64 or index<0 or index>=count:return {}
	f.seek(16+4*index)
	var first:=f.get_32()
	var end:=f.get_32()
	if first<16+4*(count+1) or first>=end or end>f.get_length() or end-first>=262144:return {}
	f.seek(first)
	var image:=Image.new()
	if image.load_jpg_from_buffer(f.get_buffer(end-first))!=OK:return {}
	if image.get_size()!=Vector2i(288,216):return {}
	return {"print":ImageTexture.create_from_image(image),"local":frame,"fps":fps}


static func file(letter:Dictionary, time:float, active:=0) -> bool:
	if not is_finite(time) or time<0.:return false
	var pair:=match_pair(letter)
	if pair.is_empty() or absf(pair.at-time)>float(pair.margin):return false
	if not filed(letter):
		var records=Notes.get_pref("letters",{})
		if not records is Dictionary:records={}
		records=records.duplicate()
		records[letter.id]={"at":time,"ear":1 if active==1 else 0}
		Notes.set_pref("letters",records)
	return true

