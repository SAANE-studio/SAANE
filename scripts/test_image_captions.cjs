// Run with Node, Playwright and Hugo available. All generated files stay in TEMP.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const http = require('node:http');
const assert = require('node:assert/strict');
const {spawnSync} = require('node:child_process');
const {chromium} = require('playwright');
const root = path.resolve(__dirname, '..');
const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'saane-caption-test-'));
const fixture = path.join(root, 'docs/fixtures/image-captions');
let browser, server;
(async () => {
  for (const folder of ['layouts', 'static']) fs.cpSync(path.join(root, folder), path.join(temp, folder), {recursive:true});
  fs.copyFileSync(path.join(root, 'hugo.toml'), path.join(temp, 'hugo.toml'));
  fs.mkdirSync(path.join(temp, 'content/projects/captions'), {recursive:true});
  fs.mkdirSync(path.join(temp, 'content/research'), {recursive:true});
  fs.copyFileSync(path.join(fixture, 'project.md'), path.join(temp, 'content/projects/captions/index.md'));
  fs.copyFileSync(path.join(fixture, 'research.md'), path.join(temp, 'content/research/captions.md'));
  for (const align of ['left','center','right']) {
    fs.appendFileSync(path.join(temp, 'content/projects/captions/index.md'), `\n\n{{< editorial-image src="image.svg" caption="[${align}] Image" caption-align="${align}" >}}\n\n{{< image-slider images="image.svg,hero.svg" caption="[${align}] Slider" caption-align="${align}" >}}\n`);
    fs.appendFileSync(path.join(temp, 'content/research/captions.md'), `\n\n{{< research-image src="/images/caption.svg" caption="[${align}] Research" caption-align="${align}" >}}\n\n{{< research-comparison on_src="/images/caption.svg" off_src="/images/caption.svg" on_caption="[${align}] On" off_caption="[${align}] Off" caption-align="${align}" >}}\n`);
  }
  for (const name of ['image.svg','hero.svg']) fs.copyFileSync(path.join(fixture, 'image.svg'), path.join(temp, 'content/projects/captions', name));
  fs.mkdirSync(path.join(temp, 'static/images'), {recursive:true});
  fs.copyFileSync(path.join(fixture, 'image.svg'), path.join(temp, 'static/images/caption.svg'));
  const build = spawnSync('hugo', ['--source',temp,'--baseURL','http://localhost/'], {encoding:'utf8'});
  assert.equal(build.status, 0, build.stderr || String(build.error));
  server = http.createServer((req,res) => {
    let name = decodeURIComponent(req.url.split('?')[0]);
    if (name.endsWith('/')) name += 'index.html';
    const file = path.join(temp, 'public', name);
    if (!file.startsWith(path.join(temp, 'public') + path.sep) || !fs.existsSync(file)) {res.writeHead(404);res.end();return;}
    const type = {'.html':'text/html','.css':'text/css','.js':'text/javascript','.svg':'image/svg+xml','.woff2':'font/woff2'}[path.extname(file)];
    res.setHeader('Content-Type', type || 'application/octet-stream');
    fs.createReadStream(file).pipe(res);
  });
  await new Promise(resolve => server.listen(0,'127.0.0.1',resolve));
  browser = await chromium.launch({headless:true, ...(process.env.PLAYWRIGHT_CHANNEL ? {channel:process.env.PLAYWRIGHT_CHANNEL} : {})});
  let checked = 0;
  for (const width of [1440,1024,768,390]) {
    const page = await browser.newPage({viewport:{width,height:1000}});
    await page.route('**/*', route => route.request().url().startsWith('http://127.0.0.1:') ? route.continue() : route.abort());
    for (const section of ['projects','research']) {
      await page.goto(`http://127.0.0.1:${server.address().port}/${section}/captions/`);
      await page.evaluate(async () => {
        document.querySelectorAll('img').forEach(img => img.loading='eager');
        await Promise.all([...document.images].map(img => img.decode().catch(()=>{})));
        await document.fonts.ready;
      });
      const result = await page.evaluate(() => {
        const selectors = '.ep-image > figcaption,.ep-caption,.sr-figure > figcaption';
        const captions = [...document.querySelectorAll(selectors)].map(caption => {
          const unit=caption.parentElement;
          const img=unit.querySelector('.ep-slide.is-active img') || unit.querySelector('img');
          const c=caption.getBoundingClientRect(), i=img.getBoundingClientRect(), s=getComputedStyle(caption);
          return {text:caption.textContent.trim(),align:s.textAlign,style:s.fontStyle,size:s.fontSize,weight:s.fontWeight,line:s.lineHeight,color:s.color,gap:c.top-i.bottom,center:(c.left+c.right-i.left-i.right)/2,unit:unit.tagName};
        });
        // Table captions, legends and media captions must not receive image rules.
        const table=document.querySelector('table');
        if(table) {const caption=document.createElement('caption');caption.textContent='Table caption';table.append(caption);}
        const unaffected=[...document.querySelectorAll('caption,.sr-legend')];
        const props=['fontSize','fontStyle','fontWeight','lineHeight','color','textAlign','marginTop'];
        const styles=() => unaffected.map(el => props.map(prop=>getComputedStyle(el)[prop]));
        const after=styles();
        const sheet=[...document.styleSheets].find(s=>s.href?.includes('image-captions.css'));
        const imageWidths=[...document.images].map(img=>img.getBoundingClientRect().width);
        sheet.disabled=true;
        const before=styles();
        const oldWidths=[...document.images].map(img=>img.getBoundingClientRect().width);
        sheet.disabled=false;
        return {captions,after,before,imageWidths,oldWidths};
      });
      assert.ok(result.captions.length >= 5, section);
      assert.deepEqual(result.after,result.before,'Unrelated caption/legend style changed');
      assert.deepEqual(result.imageWidths,result.oldWidths,'Image widths changed');
      for (const c of result.captions) {
        const context=`${section} ${width}px: ${c.text}`;
        const expectedAlign = c.text.match(/^\[(left|center|right)\]/)?.[1] || 'center';
        assert.equal(c.align,expectedAlign,context);
        assert.equal(c.style,'italic',context);
        assert.equal(c.size,'13.6px',context);
        assert.equal(c.weight,'400',context);
        assert.equal(c.line,'20.4px',context);
        assert.equal(c.color,'rgb(102, 102, 102)',context);
        assert.ok(Math.abs(c.gap-8)<0.6,context+' gap='+c.gap);
        assert.ok(Math.abs(c.center)<0.6,context+' center='+c.center);
        checked++;
      }
      if (width===390) await page.screenshot({path:path.join(temp,section+'-mobile.png'),fullPage:true});
    }
    await page.close();
  }
  console.log(`PASS: ${checked} caption measurements across four viewport widths; image widths, table captions and legends preserved.`);
  console.log('Artifacts: '+temp);
})().catch(error=>{console.error(error);process.exitCode=1;}).finally(async()=>{
  if(browser) await browser.close();
  if(server) await new Promise(resolve=>server.close(resolve));
});
