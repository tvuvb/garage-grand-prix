// Only the Home Screen build loads this script. The garage can open while files are still downloading.
addEventListener("load", () => {
  const panel = document.querySelector(".stage .offline");
  const status = panel.querySelector("span"), retry = panel.querySelector("button");
  panel.hidden = false;
  const sw = navigator.serviceWorker;
  if (!sw) {
    status.textContent = "Offline play unavailable";
    return;
  }

  const url = new URL("sw.js", document.baseURI).href;
  function ready() {
    // An unrelated worker on the same GitHub Pages origin cannot serve this game.
    if (sw.controller?.scriptURL !== url) return false;
    panel.classList.add("ready");
    status.textContent = "Ready offline";
    retry.hidden = true;
    return true;
  }
  function failed() {
    if (ready()) return;
    status.textContent = "Offline copy not saved";
    retry.hidden = false;
  }
  async function install() {
    retry.hidden = true;
    if (!ready()) status.textContent = "Saving for offline play…";
    try {
      const registration = await sw.register(url);
      if (ready()) return;
      const worker = registration.installing || registration.waiting || registration.active;
      if (!worker) return failed();
      const check = () => {
        if (worker.state === "redundant") failed();
        else ready();
      };
      worker.addEventListener("statechange", check);
      check();
    } catch {
      failed();
    }
  }
  sw.addEventListener("controllerchange", ready);
  retry.addEventListener("click", install);
  install();
});
