// Lightbox for photo grids and seek chips for videos.
(function () {
  document.querySelectorAll("[data-seek]").forEach((b) => {
    b.addEventListener("click", () => {
      const v = b.closest(".video-card").querySelector("video");
      v.currentTime = parseFloat(b.dataset.seek);
      v.play();
    });
  });

  const box = document.getElementById("lightbox");
  if (!box) return;
  const img = box.querySelector("img");
  const dl = box.querySelector("[data-dl]");
  const orig = box.querySelector("[data-orig]");
  const links = Array.from(document.querySelectorAll("[data-gallery] a[data-full]"));
  let i = -1;

  function show(n) {
    if (!links.length) return;
    i = (n + links.length) % links.length;
    const a = links[i];
    img.src = a.getAttribute("href");
    dl.href = a.dataset.full;
    orig.hidden = !a.dataset.original;
    if (a.dataset.original) orig.href = a.dataset.original;
    box.classList.add("open");
  }
  function close() { box.classList.remove("open"); img.removeAttribute("src"); i = -1; }

  links.forEach((a, n) => a.addEventListener("click", (e) => { e.preventDefault(); show(n); }));
  box.querySelector(".close").addEventListener("click", close);
  box.querySelector(".prev").addEventListener("click", () => show(i - 1));
  box.querySelector(".next").addEventListener("click", () => show(i + 1));
  box.addEventListener("click", (e) => { if (e.target === box) close(); });
  document.addEventListener("keydown", (e) => {
    if (i < 0) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowLeft") show(i - 1);
    if (e.key === "ArrowRight") show(i + 1);
  });
  let x0 = null;
  box.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  box.addEventListener("touchend", (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1));
    x0 = null;
  });
})();
