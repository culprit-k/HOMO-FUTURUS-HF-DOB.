const $ = id => document.getElementById(id);

const sliders = [
  ["population", "popOut", v => Number(v).toLocaleString()],
  ["generations", "genOut", v => v],
  ["frequency", "freqOut", v => (Number(v) / 100).toFixed(2)],
  ["selection", "selOut", v => (Number(v) / 1000).toFixed(3)],
];

sliders.forEach(([id, output, format]) => {
  $(id).addEventListener("input", () => {
    $(output).textContent = format($(id).value);
  });
});

function chart(values) {
  const canvas = $("chart");
  const context = canvas.getContext("2d");
  const width = canvas.width;
  const height = canvas.height;

  context.clearRect(0, 0, width, height);
  context.strokeStyle = "#20384d";
  context.fillStyle = "#7892a6";
  context.font = "20px monospace";

  for (let i = 0; i <= 4; i++) {
    const y = 15 + (height - 45) * i / 4;
    context.beginPath();
    context.moveTo(45, y);
    context.lineTo(width - 12, y);
    context.stroke();
    context.fillText((1 - i / 4).toFixed(2), 3, y + 6);
  }

  context.strokeStyle = "#67e8f9";
  context.lineWidth = 4;
  context.beginPath();
  values.forEach((value, index) => {
    const x = 45 + (width - 60) * index / (values.length - 1 || 1);
    const y = 15 + (height - 45) * (1 - value);
    index ? context.lineTo(x, y) : context.moveTo(x, y);
  });
  context.stroke();

  const finalValue = values.at(-1);
  context.fillStyle = "#a78bfa";
  context.beginPath();
  context.arc(
    width - 15,
    15 + (height - 45) * (1 - finalValue),
    6,
    0,
    7
  );
  context.fill();
}

$("run").onclick = async () => {
  const button = $("run");
  const status = $("status");
  button.disabled = true;
  status.textContent = "Running…";

  try {
    const body = {
      population_size: +$("population").value,
      generations: +$("generations").value,
      initial_frequency: +$("frequency").value / 100,
      selection_coefficient: +$("selection").value / 1000,
      seed: +$("seed").value,
      scenario_name: $("scenario").value || "Unnamed scenario",
    };

    const response = await fetch("/api/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!response.ok) throw new Error("API error " + response.status);

    const data = await response.json();
    $("results").hidden = false;
    $("final").textContent = data.final_frequency.toFixed(3);
    $("start").textContent = data.initial_frequency.toFixed(3);
    $("total").textContent = data.generations;
    $("seedResult").textContent = data.seed;
    chart(data.trajectory);

    $("notice").textContent =
      "Scenario: " + data.scenario_name +
      ". Synthetic trait index is display-only and has no biological units.";

    $("limits").replaceChildren(
      ...data.limitations.map(item => {
        const listItem = document.createElement("li");
        listItem.textContent = item;
        return listItem;
      })
    );
    status.textContent =
      "Completed · " + data.model_version + " · " + data.scientific_status;
  } catch (error) {
    status.textContent = "Failed: " + error.message;
  } finally {
    button.disabled = false;
  }
};

fetch("/api/health")
  .then(response => response.json())
  .then(data => {
    $("status").textContent = "Engine online · " + data.version;
  })
  .catch(() => {
    $("status").textContent = "Engine status unavailable";
  });
