// Highlight the current authored heading in both desktop and mobile contents.
const links = [...document.querySelectorAll('.sr-toc a[href^="#"]')];
const targets = [...new Set(links.map(link => document.getElementById(decodeURIComponent(link.hash.slice(1)))).filter(Boolean))];
let pending = false;
function updateCurrentSection() {
  pending = false;
  let current = null;
  for (const heading of targets) {
    if (heading.getBoundingClientRect().top <= 40) current = heading;
  }
  for (const link of links) {
    if (current && decodeURIComponent(link.hash.slice(1)) === current.id) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
}
function scheduleUpdate() {
  if (!pending) { pending = true; requestAnimationFrame(updateCurrentSection); }
}
window.addEventListener('scroll', scheduleUpdate, {passive:true});
window.addEventListener('resize', scheduleUpdate);
window.addEventListener('hashchange', scheduleUpdate);
document.addEventListener('load', scheduleUpdate, true);
document.fonts.ready.then(scheduleUpdate);
updateCurrentSection();
