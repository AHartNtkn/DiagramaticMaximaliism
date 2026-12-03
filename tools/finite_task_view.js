(() => {
  const byId = id => document.getElementById(id);
  const {states, certificate, edits, readings} = JSON.parse(byId("pair-data").textContent);
  const commands = new Map(edits);
  const observations = new Map(readings);
  const steps = new Map(certificate.distinctions.map(step => [step.pair.join(","), step]));
  const classes = new Map(certificate.classes.flatMap(group => group.members.map(state => [state, group.name])));
  const first = byId("pair-left"), second = byId("pair-right");
  const key = (a, b) => a < b ? a + "," + b : b + "," + a;
  const scene = quotientScene(states, certificate.classes, commands, observations);
  let left, right;

  function addLine(message) {
    const line = document.createElement("li");
    line.textContent = message;
    byId("pair-log").appendChild(line);
  }

  function chain(a, b) {
    const result = [];
    let step = steps.get(key(a, b));
    while (step && step.kind !== "reading") {
      result.push(step.edit);
      if (step.kind === "enabledness") break;
      const transition = commands.get(step.edit);
      a = transition[a];
      b = transition[b];
      step = steps.get(key(a, b));
    }
    return result;
  }

  function showReading(step) {
    const values = observations.get(step.reading);
    addLine("Reading " + step.reading + " distinguishes " + states[left] + " (" + values[left] + ") and " +
            states[right] + " (" + values[right] + ").");
    byId("pair-next").disabled = true;
  }

  function restart() {
    left = Number(first.value);
    right = Number(second.value);
    byId("pair-log").replaceChildren();
    const step = steps.get(key(left, right));
    const leftClass = classes.get(states[left]), rightClass = classes.get(states[right]);
    byId("pair-answer").textContent = step ? states[left] + " belongs to " + leftClass + " and " +
      states[right] + " belongs to " + rightClass + "." :
      "Both belong to " + leftClass + ". Every command sequence agrees on enabledness and all selected readings.";
    const script = chain(left, right);
    byId("pair-sequence").textContent = script.length ? "Distinguishing sequence: " + script.join(" → ") : "";
    byId("pair-next").disabled = !step || step.kind === "reading";
    if (step?.kind === "reading") showReading(step);
    scene.show(left, right, step);
  }

  function advance() {
    const step = steps.get(key(left, right));
    const transition = commands.get(step.edit);
    const atLeft = transition[left], atRight = transition[right];
    if (step.kind === "enabledness") {
      const describe = (from, to) => states[from] + (to === null ? " has the edit disabled" : " can reach " + states[to]);
      addLine(step.edit + ": " + describe(left, atLeft) + "; " + describe(right, atRight) + ".");
      byId("pair-next").disabled = true;
      scene.show(left, right, null);
      return;
    }
    addLine(step.edit + ": " + states[left] + " → " + states[atLeft] + " and " + states[right] + " → " + states[atRight] + ".");
    left = atLeft;
    right = atRight;
    const next = steps.get(key(left, right));
    if (next.kind === "reading") showReading(next);
    scene.show(left, right, next);
  }

  function inspect(index) {
    document.querySelector('[data-select-source="' + index + '"]').click();
    byId("selected-pane").scrollIntoView({block: "center"});
  }

  states.forEach((state, index) => {
    for (const selector of [first, second]) selector.add(new Option(state, index));
  });
  // Begin with a pair whose future exposes a distinction when one exists.
  const example = certificate.distinctions.find(step => step.kind === "advance") ?? certificate.distinctions[0];
  first.value = String(example?.pair[0] ?? 0);
  second.value = String(example?.pair[1] ?? Math.min(1, states.length - 1));
  first.addEventListener("change", restart);
  second.addEventListener("change", restart);
  byId("pair-next").addEventListener("click", advance);
  byId("pair-restart").addEventListener("click", restart);
  byId("pair-inspect-left").addEventListener("click", () => inspect(left));
  byId("pair-inspect-right").addEventListener("click", () => inspect(right));
  restart();
})();
