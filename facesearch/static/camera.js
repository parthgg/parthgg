// Selfie capture: live camera (preferred) or file upload, posted to the search endpoint.
(function () {
  const video = document.getElementById("video");
  const msg = document.getElementById("msg");
  const snap = document.getElementById("snap");
  const err = document.getElementById("err");
  const upload = document.getElementById("upload");
  const form = document.getElementById("search-form");
  const preview = document.getElementById("preview");
  let stream = null;

  const showError = (t) => { err.textContent = t; err.hidden = !t; };

  async function start() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      msg.textContent = upload ? "Camera not available — upload a selfie instead." : "Camera not available on this browser.";
      return;
    }
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user", width: { ideal: 1280 }, height: { ideal: 1280 } }, audio: false,
      });
      video.srcObject = stream;
      await video.play();
      msg.textContent = "Look straight at the camera";
      snap.disabled = false;
    } catch (e) {
      msg.textContent = upload ? "Camera blocked — allow camera access or upload a selfie." : "Please allow camera access and reload the page.";
    }
  }

  async function send(blob, source) {
    showError("");
    snap.disabled = true;
    msg.textContent = "Finding your photos…";
    const fd = new FormData(form);
    fd.append("source", source);
    fd.append("selfie", blob, "selfie.jpg");
    try {
      const r = await fetch(form.dataset.action, { method: "POST", body: fd, credentials: "same-origin" });
      let data = {};
      try { data = await r.json(); } catch (e) { /* non-JSON error page */ }
      if (r.ok && data.redirect) {
        if (stream) stream.getTracks().forEach((t) => t.stop());
        location.href = data.redirect;
        return;
      }
      showError(data.error || "Something went wrong. Please try again.");
    } catch (e) {
      showError("Network problem. Check your connection and try again.");
    }
    preview.hidden = true; video.hidden = false;
    msg.textContent = "Look straight at the camera";
    snap.disabled = !stream;
  }

  snap.addEventListener("click", () => {
    const w = video.videoWidth, h = video.videoHeight;
    if (!w) return;
    preview.width = w; preview.height = h;
    preview.getContext("2d").drawImage(video, 0, 0, w, h);
    preview.hidden = false; video.hidden = true;
    preview.toBlob((b) => send(b, "camera"), "image/jpeg", 0.92);
  });

  if (upload) {
    upload.addEventListener("change", () => {
      const f = upload.files && upload.files[0];
      if (f) send(f, "upload");
      upload.value = "";
    });
  }
  start();
})();
