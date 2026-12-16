
import itertools, shutil, subprocess, tempfile, unittest
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
class Elements(HTMLParser):
    def __init__(self,text):
        super().__init__();self.cells=[];self.feed(text)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='div' and 'ep-cell' in attrs.get('class','').split():self.cells.append(attrs)
@unittest.skipUnless(shutil.which('hugo'),'Hugo required')
class CellTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        shutil.copytree(ROOT/'layouts/shortcodes',self.root/'layouts/shortcodes')
        shutil.copytree(ROOT/'layouts/partials/projects',self.root/'layouts/partials/projects')
        shutil.copyfile(ROOT/'layouts/partials/image-caption-align.html',self.root/'layouts/partials/image-caption-align.html')
        (self.root/'layouts/_default').mkdir()
        (self.root/'layouts/_default/single.html').write_text('{{ .Content }}')
        (self.root/'hugo.toml').write_text('baseURL="http://example.test/"')
        self.bundle=self.root/'content/check';self.bundle.mkdir(parents=True)
        (self.bundle/'image.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50"/>')
    def build(self,body):
        (self.bundle/'index.md').write_text('---\ntitle: Test\n---\n{{< editorial-grid >}}\n'+body+'\n{{< /editorial-grid >}}',encoding='utf-8')
        result=subprocess.run(['hugo','--source',str(self.root)],capture_output=True,text=True,encoding='utf-8')
        html=(self.root/'public/check/index.html').read_text(encoding='utf-8') if result.returncode==0 else ''
        return result,html
    def test_old_syntax_and_all_independent_combinations(self):
        options=[('align','right'),('valign','center'),('font-size','18px'),('font-family','sans-serif')]
        bodies=[];expected=[]
        for count in range(5):
            for combination in itertools.combinations(options,count):
                attrs=' '.join(k+'="'+v+'"' for k,v in combination)
                bodies.append('{{< cell span="2" '+attrs+' >}}\nText **bold**.\n{{< /cell >}}')
                expected.append(dict(combination))
        result,html=self.build('\n'.join(bodies));self.assertEqual(result.returncode,0,result.stderr)
        cells=Elements(html).cells;self.assertEqual(len(cells),16)
        self.assertEqual(cells[0],{'class':'ep-cell ep-span-2'})
        for attrs,wanted in zip(cells,expected):
            for key,prefix in [('align','ep-cell-align-'),('valign','ep-cell-valign-'),('font-family','ep-cell-font-')]:
                if key in wanted:self.assertIn(prefix+wanted[key],attrs['class'])
                else:self.assertNotIn(prefix,attrs['class'])
            self.assertEqual(attrs.get('style'), 'font-size:18px' if 'font-size' in wanted else None)
        self.assertEqual(html.count('<strong>bold</strong>'),16)
        self.assertNotIn('ZgotmplZ',html)
    def test_all_values_units_and_local_fonts(self):
        bodies=[]
        for key,values in {'span':['1','2','3','4'],'align':['left','center','right','justify'],'valign':['top','center','bottom'],
                           'font-size':['14px','1rem','1.2em','.8rem'],'font-family':['sans-serif','Arial','Helvetica','Jost','Poppins']}.items():
            bodies+=['{{< cell '+key+'="'+v+'" >}}Text{{< /cell >}}' for v in values]
        result,html=self.build('\n'.join(bodies));self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(len(Elements(html).cells),20);self.assertNotIn('ZgotmplZ',html)
    def test_invalid_caption_alignment_fails_clearly(self):
        result,_=self.build('{{< cell >}}{{< editorial-image src="image.svg" caption="Caption" caption-align="justify" >}}{{< /cell >}}')
        self.assertNotEqual(result.returncode,0)
        self.assertIn('caption-align must be left, center or right',result.stderr+result.stdout)
    def test_invalid_values_fail_clearly(self):
        cases=[('span','5'),('align','middle'),('valign','stretch'),('font-family','Futura'),
               ('font-family','Arial; color:red'),('font-size','18px;color:red'),('font-size','calc(1rem)'),
               ('font-size','0px'),('font-size','-1em'),('font-size','100%'),('font-size','18'),
               ('font-size',''),('align','')]
        for key,value in cases:
            with self.subTest(key=key,value=value):
                result,_=self.build('{{< cell '+key+'="'+value+'" >}}Text{{< /cell >}}')
                self.assertNotEqual(result.returncode,0)
                self.assertIn('cell',result.stderr+result.stdout)
                self.assertIn(key,result.stderr+result.stdout)
    def test_markdown_and_media_in_styled_cell(self):
        body='''{{< cell span="3" valign="bottom" align="center" font-size="1.2em" font-family="Jost" >}}
## Heading

Paragraph with *italic* and **bold**.

- First
- Second

{{< editorial-image src="image.svg" alt="Diagram" caption="Drawing" >}}

{{< image-slider images="image.svg,image.svg" alts="One|Two" thumbnails="true" >}}

{{< /cell >}}'''
        result,html=self.build(body);self.assertEqual(result.returncode,0,result.stderr)
        for token in ['<h2','<p>Paragraph','<ul>','ep-image','ep-slider','Show image 2','<strong>bold</strong>']:
            self.assertIn(token,html)
        self.assertNotIn('EPCOMPONENT',html)
        self.assertNotIn('raw HTML omitted',result.stderr)
    def test_alignment_css_preserves_grid_and_default_cells(self):
        css=(ROOT/'static/projects/editorial.css').read_text(encoding='utf-8')
        for token in ['grid-template-columns:repeat(4,minmax(0,1fr))','grid-auto-flow:row',
                      '.ep-cell-valign-center{align-self:center}', '.ep-cell-valign-bottom{align-self:end}',
                      'grid-template-columns:repeat(2,minmax(0,1fr))','grid-template-columns:minmax(0,1fr)']:
            self.assertIn(token,css)
        self.assertNotIn('grid-auto-flow:dense',css)
if __name__=='__main__':unittest.main()
