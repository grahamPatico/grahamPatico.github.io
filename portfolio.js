const fieldPhoto = document.querySelector("#field-photo");
if (fieldPhoto) {
  const frames = [
    { title: "OcuTrap R1", file: "r1-open", widths: [480, 800, 1200], alt: fieldPhoto.alt },
    {
      title: "Quadcopter flight test",
      file: "quad-flight",
      widths: [480, 800, 1222],
      alt: "Research quadcopter hovering against a blue sky",
    },
    {
      title: "Golf course aerial survey",
      file: "golf-ortho",
      widths: [480, 800, 1280],
      alt: "Stitched aerial photograph of a golf course fairway and surrounding trees",
    },
  ];
  let active = 0;
  function showFrame(offset) {
    active = (active + offset + frames.length) % frames.length;
    const item = frames[active];
    fieldPhoto.srcset = item.widths.map((width) => `img/${item.file}-${width}.webp ${width}w`).join(", ");
    fieldPhoto.src = `img/${item.file}-${item.widths.at(-1)}.webp`;
    fieldPhoto.alt = item.alt;
    document.querySelector("#photo-index").textContent = `0${active + 1} / 03`;
    document.querySelector("#photo-name").textContent = item.title;
  }
  document.querySelector("#previous").addEventListener("click", () => showFrame(-1));
  document.querySelector("#next").addEventListener("click", () => showFrame(1));
}

for (const group of document.querySelectorAll(".views")) {
  const image = group.closest(".case").querySelector(".shot img");
  const buttons = group.querySelectorAll("[data-shot]");
  for (const button of buttons) {
    button.addEventListener("click", () => {
      image.srcset = button.dataset.srcset;
      image.src = button.dataset.shot;
      image.alt = button.dataset.alt;
      image.width = Number(button.dataset.width);
      image.height = Number(button.dataset.height);
      for (const option of buttons) option.setAttribute("aria-pressed", String(option === button));
    });
  }
}

const historyPanel = document.querySelector(".history");
if (historyPanel) {
  const rows = [...historyPanel.querySelectorAll("#log-list > li")];
  const groups = ["kind", "layer"];
  const filters = { kind: "all", layer: "any" };
  function filterRows() {
    let visible = 0;
    for (const row of rows) {
      const kindMatches = filters.kind === "all" || filters.kind === row.dataset.kind;
      const layerMatches = filters.layer === "any" || row.dataset.layers.split(" ").includes(filters.layer);
      row.hidden = !(kindMatches && layerMatches);
      if (!row.hidden) visible++;
    }
    document.querySelector("#log-count").textContent =
      visible === rows.length ? `${visible} entries, 2016 to now` : `${visible} of ${rows.length} entries`;
    document.querySelector("#log-empty").hidden = visible > 0;
    for (const group of groups) {
      const attribute = "data-set-" + group;
      for (const button of historyPanel.querySelectorAll("[" + attribute + "]")) {
        button.setAttribute("aria-pressed", String(button.getAttribute(attribute) === filters[group]));
      }
    }
  }
  for (const group of groups) {
    const attribute = "data-set-" + group;
    for (const button of historyPanel.querySelectorAll("[" + attribute + "]")) {
      button.addEventListener("click", () => {
        const next = button.getAttribute(attribute);
        filters[group] = group === "layer" && next === filters.layer ? "any" : next;
        filterRows();
      });
    }
  }
  document.querySelector("#log-clear").addEventListener("click", () => {
    filters.kind = "all";
    filters.layer = "any";
    filterRows();
    historyPanel.querySelector('[data-set-kind="all"]').focus();
  });
  for (const link of document.querySelectorAll('a[href="#log"]')) {
    link.addEventListener("click", () => {
      historyPanel.open = true;
    });
  }
  function openLogFromHash() {
    if (location.hash === "#log") historyPanel.open = true;
  }
  window.addEventListener("hashchange", openLogFromHash);
  openLogFromHash();
  filterRows();
}

const closeTask = document.querySelector("#close-task");
if (closeTask) {
  const evidence = document.querySelector("#evidence");
  const status = document.querySelector("#review-status");
  const receipt = document.querySelector("#receipt");
  const actions = document.querySelector(".demo-action");
  let closed = false;
  evidence.addEventListener("toggle", () => {
    if (evidence.open) actions.hidden = false;
  });
  closeTask.addEventListener("click", () => {
    closed = !closed;
    status.textContent = closed ? "Closed by reviewer" : "Ready for review";
    receipt.textContent = closed
      ? "Review recorded. You confirmed the updated guide and closed the sample task."
      : "Sample task reopened.";
    closeTask.textContent = closed ? "Reopen example ↺" : "Confirm and close ✓";
  });
}
