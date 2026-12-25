// Only the Home Screen build loads this script. The garage can open while files are still downloading.
addEventListener("load", async () => {
  let panel;                                          // a computer fetches its extra cars before the garage is on the page
  while (!(panel = document.querySelector(".stage .offline"))) await new Promise(done => setTimeout(done, 100));
  const status = panel.querySelector("span"), retry = panel.querySelector("button");
  panel.hidden = false;
  const sw = navigator.serviceWorker;
  if (!sw) {
    status.textContent = "Offline play unavailable";
    return;
  }

  function say(text, { ready = false, again = false } = {}) {
    status.textContent = text;
    panel.classList.toggle("ready", ready);
    retry.hidden = !again;
  }
  // Resolves once the worker is running, rejects if its download failed.
  const running = worker => new Promise((done, fail) => {
    const check = () => {
      if (worker.state === "activated") done();
      else if (worker.state === "redundant") fail(new Error("The download failed"));
    };
    worker.addEventListener("statechange", check);
    check();
  });
  // The worker checks that every file is really saved, and downloads any that are missing.
  const saved = worker => new Promise(done => {
    const { port1, port2 } = new MessageChannel();
    port1.onmessage = e => done(e.data);
    worker.postMessage("saved?", [port2]);
  });

  async function install() {
    say("Saving for offline play…");
    try {
      const { PC } = await import("./js/pc/detect.js");
      const registration = await sw.register(PC ? "sw.js?pc=1" : "sw.js").catch(async e => {
        const old = await sw.getRegistration();                          // no network, but saved on an earlier visit
        if (!old) throw e;
        return old;
      });
      const worker = registration.active || registration.waiting || registration.installing;
      await running(worker);
      if (!await saved(worker)) throw new Error("Files are missing");
      say("Ready offline", { ready: true });
    } catch (e) {
      console.warn("Offline copy not saved:", e);
      say("Offline copy not saved", { again: true });
    }
  }
  retry.addEventListener("click", install);
  install();
});
