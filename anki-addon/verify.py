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
print('Disposable collection:',tmp)
c.close()
