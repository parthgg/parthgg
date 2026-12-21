// Live scan progress on the admin event page.
(function () {
  const box = document.getElementById("scan-status");
  if (!box || box.dataset.busy !== "1") return;
  const tick = async () => {
    try {
      const r = await fetch(box.dataset.url, { credentials: "same-origin" });
      const s = await r.json();
      if (!s.busy) return location.reload();
      const p = document.getElementById("scan-progress");
      const bar = document.getElementById("scan-bar");
      if (p && s.total) p.textContent = `${s.done} / ${s.total} files · ${s.faces} faces`;
      if (bar && s.total) { bar.max = s.total; bar.value = s.done; }
    } catch (e) { /* retry next tick */ }
    setTimeout(tick, 2000);
  };
  setTimeout(tick, 1500);
})();
