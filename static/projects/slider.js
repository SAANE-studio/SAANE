document.querySelectorAll(".ep-slider").forEach(slider => {
  const slides = [...slider.querySelectorAll(".ep-slide")];
  if (!slides.length) return;
  const thumbs = [...slider.querySelectorAll("[data-slide]")];
  let current = 0, start = null;
  const show = index => {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      slide.classList.toggle("is-active", i === current);
      slide.setAttribute("aria-hidden", String(i !== current));
    });
    thumbs.forEach((button, i) => button.setAttribute("aria-current", String(i === current)));
    slider.querySelector("[data-counter]").textContent = (current + 1) + " / " + slides.length;
  };
  show(0); slider.classList.add("is-ready");
  slider.querySelectorAll("[hidden]").forEach(el => { el.hidden = false; });
  slider.querySelector("[data-prev]").addEventListener("click", () => show(current - 1));
  slider.querySelector("[data-next]").addEventListener("click", () => show(current + 1));
  thumbs.forEach((button, i) => button.addEventListener("click", () => show(i)));
  slider.addEventListener("keydown", event => {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
    event.preventDefault();
    show(event.key === "Home" ? 0 : event.key === "End" ? slides.length - 1 : current + (event.key === "ArrowRight" ? 1 : -1));
  });
  const frame = slider.querySelector(".ep-slides");
  frame.addEventListener("pointerdown", event => { if (event.pointerType !== "mouse") start = {x:event.clientX,y:event.clientY}; });
  frame.addEventListener("pointerup", event => {
    if (!start) return;
    const dx=event.clientX-start.x, dy=event.clientY-start.y;
    if (Math.abs(dx)>45 && Math.abs(dx)>Math.abs(dy)) show(current+(dx<0?1:-1));
    start=null;
  });
  frame.addEventListener("pointercancel", () => { start=null; });
});
