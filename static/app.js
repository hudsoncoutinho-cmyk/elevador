function callElevator(floor, direction) {
  fetch("/call", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({floor, direction})
  });
}

function selectDestination(floor) {
  fetch("/destination", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({floor})
  });
}

function update() {
  fetch("/state")
    .then(r => r.json())
    .then(data => {
      document.getElementById("display").innerText = data.display;

      const cabine = document.getElementById("cabine");
      cabine.style.transition = "bottom 2s linear";
      cabine.style.bottom = data.position + "%";

      const panel = document.getElementById("panelText");
      const buttons = document.getElementById("buttons");
      buttons.classList.add("hidden");

      if (data.state === "idle") {
        panel.innerText = "Aguardando chamada...";
      }

      if (data.state === "moving") {
        panel.innerText =
          (data.direction === "up" ? "⬆ Subindo" : "⬇ Descendo");
      }

      if (data.state === "loading") {
        panel.innerText = "Passageiro embarcando\nSelecione o destino";
        buttons.classList.remove("hidden");
      }

      if (data.state === "unloading") {
        panel.innerText = "🚶 Passageiro desembarcando...";
      }
    });
}

setInterval(update, 500);
