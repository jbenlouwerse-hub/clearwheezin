import unittest,tempfile,json,sys,importlib.util,shutil
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import gallery_import as gallery
from build_site import registration,render

class GalleryTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(prefix='.gallery-stage-tests-',dir=ROOT);self.root=Path(self.temp.name);self.previous=gallery.ROOT;gallery.ROOT=self.root
  self.source=self.root/'gallery-source/2026';self.source.mkdir(parents=True)
  photo=Image.new('RGB',(80,120),'red');exif=Image.Exif();exif[274]=6;exif[315]='private metadata'
  photo.save(self.source/'first.jpg',exif=exif)
 def tearDown(self):gallery.ROOT=self.previous;self.temp.cleanup()
 def manifest(self,year=2026):return json.loads((self.root/f'gallery-manifests/{year}.json').read_text())
 def test_import_orientation_metadata_dedup_repeat_and_rename(self):
  shutil.copy2(self.source/'first.jpg',self.source/'duplicate.JPG')
  self.assertEqual(gallery.run(2026)['count'],1)
  entry=self.manifest()['images'][0]
  self.assertEqual((entry['width'],entry['height']),(120,80))
  with Image.open(self.root/entry['large']) as image:self.assertFalse(image.getexif())
  self.assertEqual(gallery.run(2026)['generated'],0)
  (self.root/'gallery-metadata').mkdir();(self.root/'gallery-metadata/2026.json').write_text(json.dumps({'images':{entry['id']:{'photographer':'Confirmed Photographer'}}}))
  gallery.run(2026)
  (self.source/'first.jpg').rename(self.source/'renamed.jpg');(self.source/'duplicate.JPG').unlink()
  gallery.run(2026);new=self.manifest()['images'][0]
  self.assertEqual(new['id'],entry['id']);self.assertEqual(new['photographer'],'Confirmed Photographer')
 def test_add_delete_replace_new_year_and_corrupt_rollback(self):
  gallery.run(2026)
  Image.new('RGB',(20,20),'blue').save(self.source/'second.png');self.assertEqual(gallery.run(2026)['count'],2)
  Image.new('RGB',(30,20),'green').save(self.source/'second.png');self.assertEqual(gallery.run(2026)['count'],2)
  before=(self.root/'gallery-manifests/2026.json').read_bytes();(self.source/'broken.jpg').write_bytes(b'not an image')
  with self.assertRaises(Exception):gallery.run(2026)
  self.assertEqual((self.root/'gallery-manifests/2026.json').read_bytes(),before)
  (self.source/'broken.jpg').unlink();(self.source/'second.png').unlink();self.assertEqual(gallery.run(2026)['count'],1)
  new=self.root/'gallery-source/2027';new.mkdir();shutil.copy2(self.source/'first.jpg',new/'new.jpg');gallery.run(2027)
  index=json.loads((self.root/'gallery-manifests/index.json').read_text());self.assertEqual([y['year'] for y in index['years']],[2027,2026])
  (new/'new.jpg').unlink();gallery.run(2027);self.assertEqual(len(json.loads((self.root/'gallery-manifests/index.json').read_text())['years']),1)

class BuildTests(unittest.TestCase):
 def test_registration_states_and_invalid_open(self):
  c=json.loads((ROOT/'event-config.json').read_text());c['registrationStatus']='coming-soon';self.assertNotIn('href=',registration(c))
  c['registrationStatus']='open'
  for url in ('','javascript:alert(1)','http://example.org','https:///missing-host'):
   c['registrationURL']=url
   with self.assertRaises(ValueError):registration(c)
  c['registrationURL']='https://example.org/register';self.assertIn('href=',registration(c))
  c['registrationStatus']='closed';self.assertIn('Registration Closed',registration(c));self.assertNotIn('href=',registration(c))
 def test_registration_links_by_status(self):
  c=json.loads((ROOT/'event-config.json').read_text())
  c.update(registrationStatus='open',registrationURL='https://example.org/register')
  for page,html in render(c,[]).items():
   self.assertIn('class="register-small" href="https://example.org/register"',html)
   self.assertIn('href="https://example.org/register">Registration</a>',html)
   self.assertNotIn('Registration Opens in January 2027',html)
  for status in ('coming-soon','closed'):
   c['registrationStatus']=status
   for html in render(c,[]).values():
    self.assertIn('class="register-small" href="index.html#registration"',html)
    self.assertNotIn('href="https://example.org/register"',html)
 def test_current_race_formats(self):
  c=json.loads((ROOT/'event-config.json').read_text())
  self.assertEqual([r['name'] for r in c['races']],['5 km Race','24-Hour Challenge'])
  pages=render(c,[])
  for html in pages.values():
   self.assertNotRegex(html,r'(?i)\b10\s*km\b')
   self.assertNotIn('Three levels of questionable decision making',html)
  for page in ('index.html','rules.html'):
   self.assertEqual(pages[page].count('class="card race-card"'),2)
  self.assertIn('5 km Race and 24-Hour Challenge start together',pages['schedule.html'])
 def test_sponsor_years_missing_logo_and_empty_sections(self):
  c=json.loads((ROOT/'event-config.json').read_text())
  self.assertNotIn('2027 Sponsors',render(c,[])['sponsors.html'])
  html=render(c,[{'name':'Real & Confirmed','years':[2026,2027],'logo':'missing.webp'}])['sponsors.html']
  self.assertLess(html.index('2027 Sponsors'),html.index('2026 Sponsors'));self.assertIn('Real &amp; Confirmed',html);self.assertNotIn('src="missing.webp"',html)

if __name__=='__main__':unittest.main()
