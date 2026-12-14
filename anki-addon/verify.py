"""Focused verification using Anki's Python backend and a disposable collection.

Run with Anki app_packages on PYTHONPATH and its matching Python version.
Never opens the user's live collection.
"""
import sys, types, tempfile, shutil
from pathlib import Path
from anki.collection import Collection
ROOT=Path(__file__).resolve().parents[1]
pkg=types.ModuleType('jfz_furigana');pkg.__path__=[str(ROOT/'anki-addon/jfz_furigana')];sys.modules['jfz_furigana']=pkg
from jfz_furigana.collection import setup_and_refresh, refresh
from jfz_furigana.words import written_text
from anki.import_export_pb2 import ImportCsvRequest

tmp=Path(tempfile.mkdtemp(prefix='jfz-six-decks-'))
c=Collection(str(tmp/'collection.anki2'))
for model_name,fields in [('JFZ Vocab',['Front','Back','TTS','Audio']),('JFZ Kanji',['Front','Back'])]:
 m=c.models.new(model_name)
 for f in fields:c.models.add_field(m,c.models.new_field(f))
 t=c.models.new_template('Recognition');t['qfmt']='{{Front}}'+ ('{{Audio}}' if model_name=='JFZ Vocab' else '');t['afmt']='{{FrontSide}}<hr id=answer>{{Back}}';c.models.add_template(m,t);c.models.add(m)

def add(model,front,back,priority='high'):
 n=c.new_note(c.models.by_name(model));n['Front']=front;n['Back']=back;n.tags=[f'priority::{priority}']
 if model=='JFZ Vocab':n['TTS']='食べる';n['Audio']='[sound:existing.mp3]'
 d=('Japanese From Zero' if model=='JFZ Vocab' else 'Japanese From Zero Kanji')+'::'+('20 Medium' if priority=='medium' else '10 High')
 c.add_note(n,c.decks.id(d));return n.id
back='<b>Meaning:</b> to eat<br><b>Reading:</b> たべる<br><b>Lesson:</b> JFZ2-5<br><b>Priority:</b> high'
food=add('JFZ Vocab','<ruby>食<rt>た</rt></ruby>べる',back)
compound=add('JFZ Vocab','<ruby>食物<rt>しょくもつ</rt></ruby>',back.replace('to eat','food'),'medium')
kana=add('JFZ Vocab','こんにちは',back.replace('to eat','hello'))
kanji={ch:add('JFZ Kanji',f'<img src="jfz-kanji-{ord(ch):05x}.svg">',f'<b>Meaning:</b> {gloss}<br><b>Readings:</b><ruby>食物<rt>しょくもつ</rt></ruby> (food)<br><b>Lesson:</b> JFZ1-A<br><b>Priority:</b> high') for ch,gloss in [('食','eat'),('物','thing')]}
for ch in kanji:
 file=f'jfz-kanji-{ord(ch):05x}.svg';shutil.copyfile(ROOT/'kanji/assets'/file,Path(c.media.dir())/file)
originals={n: (tuple(c.get_note(n).fields),c.get_note(n).cards()[0].id) for n in [food,compound,kana,*kanji.values()]}
def state(n,ord,value):
 card=next(x for x in c.get_note(n).cards() if x.ord==ord);card.type=value;card.queue=2 if value==2 else 1;card.ivl=10;card.reps=7;c.update_card(card)
def snapshot():
 return {x[0]:x[1:] for x in c.db.all('select id,nid,ord,type,queue,due,ivl,factor,reps,lapses,left,odue,odid from cards where ord=0')}
state(food,0,2);state(compound,0,2);state(kana,0,2);state(kanji['食'],0,3)
saved=snapshot();r=setup_and_refresh(c)
print('Setup generated',r.generated)
assert r.generated['JFZ Vocab Reversed']==3 and r.generated['JFZ Kanji Reversed']==1 and r.generated['JFZ Kanji Words']==1
assert snapshot()==saved
assert '<rt>' not in c.get_note(food)['StudyFront']
assert '<rt>しょくもつ' in c.get_note(compound)['StudyFront']
assert c.get_note(kana)['JFZWordsReady']==''
assert 'jfz-kana-03079.svg' in c.get_note(food)['JFZWordsFront']
for nid,(fields,cid) in originals.items():
 note=c.get_note(nid);assert tuple(note.fields[:len(fields)])==fields;assert note.cards()[0].id==cid
for nid in [food,compound,kana,*kanji.values()]:
 for card in c.get_note(nid).cards():
  q=card.question();a=card.answer();assert 'Invalid' not in q
  if card.ord in (1,3):
   assert '<ruby>' not in q and '[sound:' not in q and 'jfz-kanji-' not in q
   assert any(getattr(tag, 'filename', '') == 'existing.mp3' for tag in card.answer_av_tags()) if nid in (food,compound,kana) else 'jfz-kanji-' in a
   assert not card.question_av_tags()
# All kanji learned is insufficient while vocabulary is still New.
state(compound,0,0);state(kanji['物'],0,2)
# Clear only this disposable fixture's remembered vocabulary graduation.
n=c.get_note(compound);n['JFZLearned']='';c.update_note(n)
r=refresh(c);assert r.generated['JFZ Kanji Words']==0
state(compound,0,2);r=refresh(c);assert r.generated['JFZ Kanji Words']==1
assert '<rt>' not in c.get_note(compound)['StudyFront']
state(food,2,2);r=refresh(c);assert r.generated['JFZ Kanji Words Reversed']==1
# Mixed kanji and kana are individually replayable above the typeset answer.
reverse_food = next(card for card in c.get_note(food).cards() if card.ord == 3)
animation = c.get_note(food)['JFZWordsFront']
assert 'jfz-kanji-098df.svg' in animation and 'jfz-kana-03079.svg' in animation
assert animation.count('onclick=') == 3
assert animation in reverse_food.answer() and animation not in reverse_food.question()
state(food,0,3);state(kanji['食'],0,3);state(food,2,3)
r=refresh(c);assert not any(r.generated.values());assert '<rt>' not in c.get_note(food)['StudyFront']
assert len(c.get_note(food).cards())==4
for nid in [food,compound,kana,*kanji.values()]:
 note=c.get_note(nid)
 for card in note.cards():
  if card.ord>0: assert c.decks.get(card.did)['name'].startswith(card.template()['name']+'::')
r=refresh(c);assert r.updated==0 and not any(r.generated.values())
r=setup_and_refresh(c);assert r.updated==0 and not any(r.generated.values())
# Source correction and new notes via actual TSV import; derived and Audio unmapped.
path=tmp/'import.tsv'
path.write_text('#separator:Tab\n#html:true\n#notetype:JFZ Vocab\n#tags column:4\n#deck column:5\n#columns:Front\tBack\tTTS\tTags\tDeck\n'+c.get_note(food)['Front']+'\t'+back.replace('to eat','eat corrected')+'\tたべる\tpriority::high\tJFZ Vocab::10 High\nおはよう\t'+back.replace('to eat','good morning')+'\tおはよう\tpriority::high\tJFZ Vocab::10 High\n')
meta=c.get_csv_metadata(str(path),None);print('Import mappings:',list(meta.global_notetype.field_columns));assert list(meta.global_notetype.field_columns)[:4]==[1,2,3,0]
c.import_csv(ImportCsvRequest(path=str(path),metadata=meta));refresh(c)
assert c.get_note(food)['JFZMeaning']=='eat corrected';assert c.get_note(food)['Audio']=='[sound:existing.mp3]'
assert c.get_note(food).cards()[0].id==originals[food][1]
assert c.get_note(c.find_notes('Front:おはよう')[0])['StudyFront']=='おはよう'
n=c.get_note(kanji['食']);n.tags=['priority::very-high'];c.update_note(n);refresh(c)
assert c.decks.get(c.get_note(kanji['食']).cards()[1].did)['name']=='JFZ Kanji Reversed::05 Very High'
# Each generated direction has independent state; refreshing preserves all schedules.
all_schedule=c.db.all('select id,type,queue,due,ivl,factor,reps,lapses from cards order by id')
for card in c.get_note(food).cards():
 if card.ord in (1,3):
  assert not card.question_av_tags() and '<ruby>' not in card.question()
  assert any(getattr(t,'filename','')=='existing.mp3' for t in card.answer_av_tags())
count=c.card_count();c.import_csv(ImportCsvRequest(path=str(path),metadata=meta));refresh(c);assert c.card_count()==count
assert refresh(c).updated==0
assert c.db.all('select id,type,queue,due,ivl,factor,reps,lapses from cards order by id')==all_schedule
# No-op reviews/imports must not be reported as add-on updates.
for note_id, ordinal in [(food, 0), (food, 1), (food, 2), (food, 3), (kanji['食'], 0), (kanji['食'], 1)]:
 undo=c.add_custom_undo_entry('Ordinary review')
 card=next(x for x in c.get_note(note_id).cards() if x.ord==ordinal)
 card.reps+=1;c.update_card(card);c.merge_undo_entries(undo)
 r=refresh(c,undo)
 assert r.updated==0 and not any(r.generated.values())
 assert not any((r.changes.card,r.changes.note,r.changes.notetype,r.changes.deck))
 assert c.undo_status().last_step==undo
# An unchanged import must not trigger the same false-positive result.
undo=c.add_custom_undo_entry('Unchanged TSV import')
c.import_csv(ImportCsvRequest(path=str(path),metadata=meta));c.merge_undo_entries(undo)
r=refresh(c,undo);assert r.updated==0 and not r.changes.card and not r.changes.note
# Real source corrections still report an update.
n=c.get_note(food);n['Back']=n['Back'].replace('eat corrected','eat updated');c.update_note(n)
r=refresh(c);assert r.updated>0 and r.changes.note
# Routing-only refreshes must not swallow a separate edit after an older review.
review=c.add_custom_undo_entry('Earlier review')
card=next(x for x in c.get_note(food).cards() if x.ord==0)
card.reps+=1;c.update_card(card);c.merge_undo_entries(review)
edit=c.add_custom_undo_entry('Separate user edit')
n=c.get_note(food);n['TTS']='別の編集';c.update_note(n)
card=next(x for x in n.cards() if x.ord==1)
card.did=c.decks.id('JFZ Vocab Reversed::30 Low');c.update_card(card);c.merge_undo_entries(edit)
r=refresh(c,review)
assert r.updated==0 and r.changes.card
assert c.undo_status().undo=='Route JFZ Study Companion cards'
c.undo();assert c.get_note(food)['TTS']=='別の編集'
assert c.undo_status().undo=='Separate user edit'
c.undo();assert c.get_note(food)['TTS']=='たべる'
print('PASS: ordinary reviews in all six directions and unchanged imports stay silent; real updates report changes; independent Undo preserved')
# Use Anki's actual scheduler to verify graduation and its associated Undo.
from anki.scheduler.v3 import CardAnswer
nid=c.find_notes('Front:おはよう')[0]
card=c.get_note(nid).cards()[0];card.start_timer()
states=c._backend.get_scheduling_states(card.id)
c.sched.answer_card(c.sched.build_answer(card=card,states=states,rating=CardAnswer.Rating.EASY))
assert c.get_card(card.id).type==2
r=refresh(c,c.undo_status().last_step)
assert r.generated['JFZ Vocab Reversed']==1
assert c.get_note(nid)['JFZLearned']=='1'
c.undo()
assert c.get_card(card.id).type==0 and c.get_note(nid)['JFZLearned']==''
assert len(c.get_note(nid).cards())==1 and refresh(c).updated==0
print('PASS: actual graduation and generated card undo together without regenerating the reverse')
print('PASS: migration, both prerequisites, kana exclusion, shared ruby, relearning permanence, all directions, answer/audio safety, independent scheduling, repeat Setup/Refresh/import, source corrections, TSV compatibility')
# Verify version 2 six-deck notes upgrade in place, including existing derived cards.
from jfz_furigana.collection import display_field, extra_templates

upgrade = Collection(str(tmp/'upgrade.anki2'))
legacy_fields = ['Front','Back','TTS','Audio','StudyFront','JFZLearned','JFZMeaning',
                 'JFZWordsFront','JFZWordsReady','JFZWordsLearned','JFZWordsBack','JFZWordsText']
model = upgrade.models.new('JFZ Vocab')
for name in legacy_fields:
    upgrade.models.add_field(model, upgrade.models.new_field(name))
template = upgrade.models.new_template('Recognition')
template['qfmt'] = display_field('{{Front}}{{Audio}}', 'Front', 'StudyFront')
template['afmt'] = '<section class="custom">{{Front}}<hr>{{Back}}</section>{{Audio}}'
upgrade.models.add_template(model, template)
for title, question, answer in extra_templates('JFZ Vocab', '{{Audio}}'):
    template = upgrade.models.new_template(title)
    if title == 'JFZ Vocab Reversed':
        answer = '<div>{{Front}}</div><hr id=answer>{{Back}}{{Audio}}'
    elif title == 'JFZ Kanji Words':
        answer = '{{JFZWordsFront}}<hr id=answer>{{JFZWordsBack}}{{Audio}}'
    else:
        answer = '{{JFZWordsText}}<hr id=answer>{{JFZWordsBack}}{{Audio}}'
    template.update(qfmt=question, afmt=answer)
    upgrade.models.add_template(model, template)
upgrade.models.add(model)
model = upgrade.models.new('JFZ Kanji')
for name in ['Front','Back']:
    upgrade.models.add_field(model, upgrade.models.new_field(name))
template = upgrade.models.new_template('Recognition')
template.update(qfmt='{{Front}}', afmt='{{FrontSide}}<hr>{{Back}}')
upgrade.models.add_template(model, template)
upgrade.models.add(model)

split = '<ruby>喫<rt>きつ</rt></ruby> (consume) + <ruby>煙<rt>えん</rt></ruby> (smoke)<br>→ Inhaling smoke'
group = '<ruby>昨日<rt>きのう</rt></ruby> (yesterday)'
mixed = '<ruby>乗<rt>の</rt></ruby>り (ride) + <ruby>換<rt>か</rt></ruby>え (change)<br>→ Changing rides'
fronts = ['<ruby>喫<rt>きつ</rt></ruby><ruby>煙<rt>えん</rt></ruby>',
          '<ruby>昨日<rt>きのう</rt></ruby>',
          '<ruby>乗<rt>の</rt></ruby>り<ruby>換<rt>か</rt></ruby>え',
          '<ruby>食<rt>た</rt></ruby>べる']
notes = []
for front, section in zip(fronts, [split, group, mixed, None]):
    note = upgrade.new_note(upgrade.models.by_name('JFZ Vocab'))
    note['Front'] = front
    note['Back'] = '<b>Reading:</b> complete pronunciation<br><b>Meaning:</b> original English'
    if section is not None:
        note['Back'] += '<br><b>Deconstruction:</b> ' + section
    note['Back'] += '<br><b>Usage:</b> <ruby>外<rt>そと</rt></ruby><ruby>喫<rt>きつ</rt></ruby><br><b>Lesson:</b> JFZ2-6<br><b>Priority:</b> high'
    note['TTS'] = '保存';note['Audio'] = '[sound:preserved.mp3]'
    for flag in ['JFZLearned','JFZWordsReady','JFZWordsLearned']:
        note[flag] = '1'
    note['JFZMeaning'] = 'original English';note['JFZWordsFront'] = 'existing animation'
    note.tags = ['priority::high']
    upgrade.add_note(note, upgrade.decks.id('JFZ Vocab::10 High'))
    notes.append(note.id)
kanji_notes = {}
for char in '喫煙昨日乗換':
    note = upgrade.new_note(upgrade.models.by_name('JFZ Kanji'))
    # Anki matches image Fronts by filename. Distinguish these synthetic
    # notes from the real TSV rows imported later in this collection.
    note['Front'] = f'fixture <img src="jfz-kanji-{ord(char):05x}.svg">'
    note['Back'] = '<b>Meaning:</b> original kanji<br><b>Readings:</b> original example'
    note.tags = ['priority::high']
    upgrade.add_note(note, upgrade.decks.id('JFZ Kanji::10 High'))
    kanji_notes[char] = note.id

source_snapshot = {nid: tuple(upgrade.get_note(nid)[f] for f in ['Front','Back','TTS','Audio']) for nid in notes}
# Card identities/scheduling are independent of their allowed one-time priority routing.
schedule_sql = 'select id,nid,ord,type,queue,due,ivl,factor,reps,lapses,left,odue from cards order by id'
schedules = upgrade.db.all(schedule_sql)
model_id = upgrade.models.by_name('JFZ Vocab')['id']
other_templates = [dict(t) for t in upgrade.models.by_name('JFZ Vocab')['tmpls'][2:]]
setup_and_refresh(upgrade)
assert upgrade.models.by_name('JFZ Vocab')['id'] == model_id
assert upgrade.db.all(schedule_sql) == schedules
assert upgrade.models.by_name('JFZ Vocab')['tmpls'][0]['afmt'].startswith('<section class="custom">{{Front}}<hr>')
assert len(upgrade.get_note(notes[0]).cards()) == 4
assert [f['name'] for f in upgrade.models.by_name('JFZ Vocab')['flds']][:-3] == legacy_fields
assert [f['name'] for f in upgrade.models.by_name('JFZ Vocab')['flds']][-3:] == ['StudyBack', 'JFZReverseBack', 'JFZWordsReverseBack']
for before, after in zip(other_templates, upgrade.models.by_name('JFZ Vocab')['tmpls'][2:]):
    assert {k:v for k,v in before.items() if k != 'afmt'} == {k:v for k,v in after.items() if k != 'afmt'}
    assert before['afmt'] != after['afmt']

def check_deconstruction_state(expected_sections):
    for nid, expected in zip(notes, expected_sections):
        note = upgrade.get_note(nid)
        assert tuple(note[f] for f in ['Front','Back','TTS','Audio']) == source_snapshot[nid]
        if expected is None:
            assert note['StudyBack'] == note['Back']
            assert 'Deconstruction:' not in note['JFZWordsBack']
        else:
            assert '<b>Deconstruction:</b> ' + expected + '<br><b>Usage:' in note['StudyBack']
            assert '<b>Deconstruction:</b> ' + expected + '<br><b>Usage:' in note['JFZWordsBack']
        # Source Reading stays intact. Both reversed vocabulary directions use
        # the original fully annotated Front under the Japanese label.
        assert '<ruby>外<rt>そと</rt></ruby><ruby>喫<rt>きつ</rt></ruby>' in note['StudyBack']
        assert '<ruby>外' not in note['JFZWordsBack']
        assert 'Reading:</b> complete pronunciation' in note['StudyBack']
        for card in note.cards():
            question, answer = card.question(), card.answer()
            assert 'Deconstruction:' not in question and 'Inhaling smoke' not in question
            if card.ord in (1, 3):
                heading, details = answer.split('<hr id=answer>', 1)
                assert 'original English' in heading
                assert '<b>Japanese:</b>' in details and note['Front'] in details
                assert '<b>Reading:</b>' not in details and '<b>Meaning:</b>' not in details
                assert 'complete pronunciation' not in details
                if card.ord == 1:
                    assert '<ruby>外<rt>そと</rt></ruby><ruby>喫<rt>きつ</rt></ruby>' in details
                else:
                    assert '<ruby>外' not in details
            else:
                assert 'complete pronunciation' in answer
            assert any(getattr(tag, 'filename', '') == 'preserved.mp3' for tag in card.answer_av_tags())
            if expected is not None:
                assert '<b>Deconstruction:</b> ' + expected + '<br><b>Usage:' in answer
            else:
                assert 'Deconstruction:' not in answer
            if card.ord in (1, 3):
                assert 'original English' in question and not card.question_av_tags()

check_deconstruction_state([split, group, mixed, None])
for char in '喫昨乗':
    card = upgrade.get_note(kanji_notes[char]).cards()[0]
    card.type = 2;card.queue = 2;upgrade.update_card(card)
refresh(upgrade)
partial = [split.replace('<ruby>喫<rt>きつ</rt></ruby>', '喫'), group,
           mixed.replace('<ruby>乗<rt>の</rt></ruby>', '乗'), None]
check_deconstruction_state(partial)
# Forgetting never restores a previously hidden constituent's reading.
card = upgrade.get_note(kanji_notes['喫']).cards()[0]
card.type = 3;card.queue = 1;upgrade.update_card(card)
refresh(upgrade);check_deconstruction_state(partial)
for char in '煙日換':
    card = upgrade.get_note(kanji_notes[char]).cards()[0]
    card.type = 2;card.queue = 2;upgrade.update_card(card)
refresh(upgrade)
complete = ['喫 (consume) + 煙 (smoke)<br>→ Inhaling smoke', '昨日 (yesterday)',
            '乗り (ride) + 換え (change)<br>→ Changing rides', None]
check_deconstruction_state(complete)
for nid in kanji_notes.values():
    for card in upgrade.get_note(nid).cards():
        assert 'Deconstruction:' not in card.question() and 'Deconstruction:' not in card.answer()
count = upgrade.card_count();schedules = upgrade.db.all(schedule_sql)
assert refresh(upgrade).updated == 0
setup_and_refresh(upgrade)
assert refresh(upgrade).updated == 0 and upgrade.card_count() == count
assert upgrade.db.all(schedule_sql) == schedules
# Reimport a corrected section, preserving all other mapped fields and Audio.
import csv
import_path = tmp/'deconstruction-import.tsv'
note = upgrade.get_note(notes[0])
corrected = note['Back'].replace('Inhaling smoke', 'Consuming smoke')
with import_path.open('w', newline='') as stream:
    stream.write('#separator:Tab\n#html:true\n#notetype:JFZ Vocab\n#tags column:4\n#deck column:5\n#columns:Front\tBack\tTTS\tTags\tDeck\n')
    csv.writer(stream, delimiter='\t', lineterminator='\n').writerow([note['Front'], corrected, note['TTS'], 'priority::high', 'JFZ Vocab::10 High'])
metadata = upgrade.get_csv_metadata(str(import_path), None)
assert list(metadata.global_notetype.field_columns) == [1,2,3] + [0]*12
upgrade.import_csv(ImportCsvRequest(path=str(import_path),metadata=metadata));refresh(upgrade)
assert upgrade.get_note(note.id)['Audio'] == '[sound:preserved.mp3]'
assert 'Consuming smoke' in upgrade.get_note(note.id)['StudyBack']
assert 'Consuming smoke' in upgrade.get_note(note.id)['JFZReverseBack']
assert 'Consuming smoke' in upgrade.get_note(note.id)['JFZWordsReverseBack']
assert 'Inhaling smoke' not in upgrade.get_note(note.id)['JFZWordsBack']
assert upgrade.db.all(schedule_sql) == schedules and upgrade.card_count() == count
upgrade.import_csv(ImportCsvRequest(path=str(import_path),metadata=metadata))
assert refresh(upgrade).updated == 0
assert upgrade.card_count() == count
# Test Anki's actual R replay path, rather than only inspecting template text.
from aqt.reviewer import replay_audio
from aqt.sound import av_player, av_refs_to_play_icons, play_clicked_audio

def replayed(card, question_side):
    played=[]
    original=av_player.play_tags
    av_player.play_tags=lambda tags: played.extend(tags)
    try:
        replay_audio(card, question_side)
    finally:
        av_player.play_tags=original
    return [getattr(tag,'filename','') for tag in played]

# Native audio on both sides preserves reveal autoplay. Anki's documented
# replay policy controls whether R includes the question again on the answer.
card=upgrade.get_note(notes[0]).cards()[0]
config=upgrade.decks.config_dict_for_deck_id(card.current_deck_id())
config['replayq']=True;upgrade.decks.update_config(config)
assert replayed(card,False)==['preserved.mp3']*2
reversed_card = next(c for c in upgrade.get_note(notes[0]).cards() if c.ord == 1)
assert replayed(reversed_card,False)==['preserved.mp3']
config['replayq']=False;upgrade.decks.update_config(config)
for nid in notes:
    for card in upgrade.get_note(nid).cards():
        assert replayed(card,False)==['preserved.mp3']
        assert replayed(card,True)==(['preserved.mp3'] if card.ord==0 else [])
        assert card.autoplay() and len(card.answer_av_tags())==1
        import re
        html=av_refs_to_play_icons(card.answer())
        commands=re.findall(r"pycmd\('([^']+)'\)",html)
        assert len(commands)==1 and 'replay-button soundLink' in html
        if card.ord == 2:
            assert html.index('replay-button') < html.index(upgrade.get_note(nid)['JFZWordsFront'])
        played=[];original=av_player.play_tags
        av_player.play_tags=lambda tags:played.extend(tags)
        try:play_clicked_audio(commands[0],card)
        finally:av_player.play_tags=original
        assert [getattr(tag,'filename','') for tag in played]==['preserved.mp3']

# Reproduce the actual saved left-audio layout, corrupted by each bad release.
question_row='<div class="front-row"><span class="front-audio">{{Audio}}</span><span class="front-text">{{Front}}</span></div>'
answer_row=question_row+'<hr>{{Back}}'
before_schedule=upgrade.db.all(schedule_sql)
before_fields={nid:tuple(upgrade.get_note(nid).fields) for nid in notes}
configs_before=upgrade.decks.all_config()
for version in ('2.1.1','2.1.2'):
    model=upgrade.models.by_name('JFZ Vocab')
    model['tmpls'][0]['qfmt']=display_field(question_row,'Front','StudyFront')
    broken=answer_row.replace('{{Audio}}','')
    if version=='2.1.2':
        broken=broken.replace('{{Front}}','{{Front}}{{#Audio}}[anki:play:q:0]{{/Audio}}')
    model['tmpls'][0]['afmt']=display_field(broken,'Back','StudyBack')
    upgrade.models.update_dict(model)
    setup_and_refresh(upgrade)
    model=upgrade.models.by_name('JFZ Vocab')
    assert model['tmpls'][0]['afmt']==display_field(answer_row,'Back','StudyBack')
    card=upgrade.get_note(notes[0]).cards()[0]
    html=av_refs_to_play_icons(card.answer())
    assert html.index('replay-button')<html.index('<ruby>')
    assert card.autoplay() and len(card.answer_av_tags())==1
    assert replayed(card,False)==['preserved.mp3']
    assert upgrade.db.all(schedule_sql)==before_schedule
    assert all(tuple(upgrade.get_note(nid).fields)==values for nid,values in before_fields.items())
    assert upgrade.decks.all_config()==configs_before
    setup_and_refresh(upgrade)
    assert upgrade.models.by_name('JFZ Vocab')==model

note=upgrade.get_note(notes[0]);saved_audio=note['Audio'];note['Audio']='';upgrade.update_note(note)
card=upgrade.get_note(notes[0]).cards()[0]
assert 'replay-button' not in av_refs_to_play_icons(card.answer()) and replayed(card,False)==[]
note['Audio']='[sound:first.mp3][sound:second.mp3]';upgrade.update_note(note)
card=upgrade.get_note(notes[0]).cards()[0]
assert replayed(card,False)==['first.mp3','second.mp3']
assert len(card.answer_av_tags())==2 and av_refs_to_play_icons(card.answer()).count('replay-button soundLink')==2
note['Audio']=saved_audio;upgrade.update_note(note)
# An answer-only template remains untouched and playable.
model=upgrade.models.by_name('JFZ Vocab')
model['tmpls'][0]['qfmt']=model['tmpls'][0]['qfmt'].replace('{{Audio}}','')
upgrade.models.update_dict(model);setup_and_refresh(upgrade)
card=upgrade.get_note(notes[0]).cards()[0]
assert replayed(card,True)==[] and replayed(card,False)==['preserved.mp3']
assert 'replay-button' in av_refs_to_play_icons(card.answer())
assert upgrade.db.all(schedule_sql)==before_schedule and upgrade.decks.all_config()==configs_before
print('PASS: original audio position, answer autoplay, clickable native buttons, native R policy, all vocabulary directions, 2.1.1/2.1.2 repair, idempotence, empty/multiple/answer-only clips; source, scheduling and presets preserved')

# Apply the requested reversed layouts to every actual vocabulary spelling,
# including all existing ruby alternatives and Reading-only pronunciation notes.
from jfz_furigana.words import meaning
corpus = []
for path in sorted((ROOT/'vocabs').glob('*.tsv')):
    for row in csv.reader([line for line in path.read_text().splitlines() if not line.startswith('#')], delimiter='\t'):
        if len(row) != 5:
            continue
        note = upgrade.new_note(upgrade.models.by_name('JFZ Vocab'))
        for field, value in zip(['Front','Back','TTS'], row):
            note[field] = value
        note['Audio'] = '[sound:corpus.mp3]'
        note['JFZLearned'] = '1'
        if any('\u3400' <= ch <= '\u9fff' for ch in written_text(row[0])):
            note['JFZWordsReady'] = note['JFZWordsLearned'] = '1'
        note.tags = row[3].split()
        upgrade.add_note(note, upgrade.decks.id(row[4]))
        corpus.append((note.id, tuple(note[f] for f in ['Front','Back','TTS','Audio']), note.guid))
refresh(upgrade)
corpus_schedules = upgrade.db.all(schedule_sql)
for nid, original, guid in corpus:
    note = upgrade.get_note(nid)
    assert tuple(note[f] for f in ['Front','Back','TTS','Audio']) == original and note.guid == guid
    for card in note.cards():
        if card.ord not in (1, 3):
            continue
        question, answer = card.question(), card.answer()
        heading, details = answer.split('<hr id=answer>', 1)
        assert meaning(note['Back']) in question and meaning(note['Back']) in heading
        assert 'class="jfz-word"' not in question + heading
        japanese_row = '<b>Japanese:</b> [anki:play:a:0] ' + note['Front']
        if card.ord == 3:
            animation = note['JFZWordsFront']
            assert animation and details.count(animation) == 1
            assert details.startswith('<div>' + animation + '</div>' + japanese_row)
        else:
            assert 'class="jfz-word"' not in details and details.startswith(japanese_row)
        assert '<b>Reading:</b>' not in details and '<b>Meaning:</b>' not in details
        for label in ['Deconstruction','Usage','Lesson','Priority']:
            assert ('<b>'+label+':</b>' in details) == ('<b>'+label+':</b>' in note['Back'])
        assert not card.question_av_tags() and len(card.answer_av_tags()) == 1
        assert replayed(card,False) == ['corpus.mp3']
        icons = av_refs_to_play_icons(answer)
        japanese = icons.index('<b>Japanese:</b>')
        assert icons.index('replay-button', japanese) < icons.index(note['Front'], japanese)
assert len(corpus) > 0
# Migrate existing notes in place with Anki's actual TSV importer. All kanji
# are learned in this fixture so both directions and every toggle are present.
from jfz_furigana.collection import kanji_character, kanji_displays
sys.path.insert(0, str(ROOT/'scripts'))
from generate_kanji import read_vocabulary
expected_kanji = read_vocabulary(ROOT/'vocabs')
kanji_corpus = []
import_path = tmp/'kanji-context.tsv'
with import_path.open('w') as stream:
    for path in sorted((ROOT/'kanji').glob('jfz*-lesson-*.tsv')):
        lines = path.read_text().splitlines(keepends=True)
        if not kanji_corpus:
            stream.writelines(lines[:6])
        stream.writelines(lines[6:])
        for front, back, tags, deck in csv.reader(lines[6:], delimiter='\t'):
            char = kanji_character(front)
            expected = expected_kanji.pop(char)
            assert expected['file'] == path.name
            assert back.split('<br><b>Dictionary:')[0].split('<br>')[1:] == expected['examples']
            dictionary = back.split('<b>Dictionary:</b> ')[1].split('<br>')[0]
            senses = list(dict.fromkeys(expected['glosses']))
            assert dictionary.split(', ')[:len(senses)] == senses
            assert '<' not in dictionary
            assert all('<strong>' not in line and '<b>' not in line for line in expected['examples'])
            note = upgrade.new_note(upgrade.models.by_name('JFZ Kanji'))
            note['Front'] = front
            note['Back'] = f'<b>Meaning:</b> {dictionary}<br><b>Readings:</b> legacy'
            note['JFZLearned'] = '1'
            note.tags = tags.split()
            upgrade.add_note(note, upgrade.decks.id(deck))
            kanji_corpus.append((note.id, front, back, note.guid, dictionary))
assert not expected_kanji
refresh(upgrade)
assert all(upgrade.get_note(nid)['JFZMeaning'] == gloss for nid, _, _, _, gloss in kanji_corpus)
metadata = upgrade.get_csv_metadata(str(import_path), None)
assert list(metadata.global_notetype.field_columns) == [1,2,0,0,0,0]
assert (metadata.tags_column, metadata.deck_column) == (3, 4)
request = ImportCsvRequest(path=str(import_path), metadata=metadata)
schedule_sql = schedule_sql.replace('select id,', 'select id,did,odid,')
corpus_schedules = upgrade.db.all(schedule_sql)
for _ in range(2):
    upgrade.import_csv(request)
    refresh(upgrade)
    assert upgrade.db.all(schedule_sql) == corpus_schedules
for nid, front, back, guid, dictionary in kanji_corpus:
    note = upgrade.get_note(nid)
    assert note['Front'] == front and note['Back'] == back and note.guid == guid
    assert note['JFZLearned'] == '1' and note['JFZMeaning'] == dictionary
    regular, reverse = sorted(note.cards(), key=lambda c: c.ord)
    heading, details = reverse.answer().split('<hr id=answer>', 1)
    assert dictionary in heading and dictionary in reverse.question()
    assert '<ruby>' not in heading and '<strong>' not in heading and front not in heading
    assert '<b>Dictionary:</b>' not in details
    assert '<b>Dictionary:</b> ' + dictionary in regular.answer()
    lines = back.split('<br><b>Dictionary:')[0].split('<br>')[1:]
    assert 1 <= len(lines) <= 5
    for answer in (regular.answer(), details):
        assert front in answer and '<b>Meaning:</b>' in answer
        assert 'Original readings' not in answer and '<b>Readings:</b>' not in answer
        assert answer.count('<details class="jfz-context">') == len(lines)
        assert all('<span class="jfz-full">' + line + '</span>' in answer for line in lines)
        assert back[back.index("<b>Kun'yomi:"):] in answer
    assert not reverse.question_av_tags() and not reverse.answer_av_tags()

# Split ruby hides only the learned character. Shared ruby stays visible.
sample = ('<b>Meaning:</b><br><ruby>大<rt>おお</rt></ruby>きい'
          '<br><ruby>大<rt>だい</rt></ruby><ruby>学<rt>がく</rt></ruby>'
          '<br><ruby>大根<rt>だいこん</rt></ruby><br><b>Dictionary:</b> large, big<br>tail')
assert '<details' not in kanji_displays(sample, set())[1]
prompt, forward, reverse = kanji_displays(sample, {'大'})
assert prompt == 'large, big'
for answer in (forward, reverse):
    assert answer.count('<details') == 2
    assert '<span class="jfz-progressive">大<ruby>学<rt>がく</rt></ruby></span>' in answer
    assert '<ruby>大根<rt>だいこん</rt></ruby>' in answer
print(f'PASS: repeated context import, stable prompts, IDs, decks and schedules for {len(kanji_corpus)} kanji')
# Appending corpus fixtures may unlock more Words cards; snapshot after refresh.
corpus_schedules = upgrade.db.all(schedule_sql)
count = upgrade.card_count()
assert refresh(upgrade).updated == 0
setup_and_refresh(upgrade)
assert refresh(upgrade).updated == 0 and upgrade.card_count() == count
assert upgrade.db.all(schedule_sql) == corpus_schedules
print(f'PASS: both vocabulary reverse layouts across {len(corpus)} actual notes and kanji reverse across {len(kanji_corpus)} actual notes; complete original ruby/alternatives, English headings, retained answer details, native audio placement, unchanged source/GUIDs/scheduling and repeat Setup/Refresh')
upgrade.close()
print('PASS: existing six-deck schema/template upgrade, source preservation, deconstruction in all four answers only, unknown/partial/full/grouped/mixed readings, persistent Relearning, repeat imports/Setup/Refresh, mappings, IDs/scheduling/audio')

print('Disposable collection:',tmp)
c.close()
