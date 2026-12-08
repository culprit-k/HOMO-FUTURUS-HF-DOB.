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


// HF-DOB 0.2 cardiovascular controls and API interaction.
const cardioSliders = [
  ["hr", "hrOut", v => Number(v).toFixed(0)],
  ["sv", "svOut", v => Number(v).toFixed(0)],
  ["svr", "svrOut", v => Number(v).toFixed(1)],
  ["cvp", "cvpOut", v => Number(v).toFixed(1)],
  ["compliance", "compOut", v => Number(v).toFixed(1)],
];
cardioSliders.forEach(([id, output, format]) => {
  const control = $(id);
  control.addEventListener("input", () => {
    $(output).textContent = format(control.value);
  });
});

$("runCardio").onclick = async () => {
  const button = $("runCardio");
  const status = $("cardioStatus");
  button.disabled = true;
  status.textContent = "Calculating…";
  try {
    const payload = {
      heart_rate_bpm: +$("hr").value,
      stroke_volume_ml: +$("sv").value,
      systemic_vascular_resistance: +$("svr").value,
      central_venous_pressure_mmhg: +$("cvp").value,
      arterial_compliance_ml_per_mmhg: +$("compliance").value,
    };
    const response = await fetch("/api/cardiovascular", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(payload),
    });
    if (!response.ok) throw new Error("API error " + response.status);
    const data = await response.json();
    const out = data.outputs;
    $("cardioResults").hidden = false;
    $("coValue").textContent = out.cardiac_output_l_min.toFixed(2) + " L/min";
    $("mapValue").textContent = out.mean_arterial_pressure_mmhg.toFixed(1) + " mmHg";
    $("ppValue").textContent = out.pulse_pressure_mmhg.toFixed(1) + " mmHg";
    $("bpValue").textContent =
      out.estimated_systolic_pressure_mmhg.toFixed(0) + " / " +
      out.estimated_diastolic_pressure_mmhg.toFixed(0) + " mmHg";
    const warnings = data.warnings.length
      ? "Model warnings: " + data.warnings.join(" ")
      : "No range warning generated by the prototype. This is not a clinical safety assessment.";
    $("cardioNotice").textContent =
      warnings + " Status: " + data.scientific_status + ".";
    status.textContent = "Calculated · model " + data.model_version;
  } catch (error) {
    status.textContent = "Failed: " + error.message;
  } finally {
    button.disabled = false;
  }
};
