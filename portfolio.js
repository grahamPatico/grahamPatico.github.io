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

// The review is a local example. Each action keeps focus on the same button.
const demo = document.querySelector(".demo");
if (demo) {
  const primary = demo.querySelector("#close-task");
  const secondary = demo.querySelector("#send-back");
  const revision = demo.querySelector("#revision");
  const receipt = demo.querySelector("#receipt");
  const prompt = receipt.textContent.trim();
  const states = {
    ready: {
      status: "Ready for review",
      message: prompt,
      primary: "Confirm and close",
      secondary: "Send back",
    },
    returned: {
      status: "Changes requested",
      message: "You asked, “How will I know the sensor is connected?”",
      primary: "See revision",
      secondary: "Undo",
    },
    revised: {
      status: "Revised for review",
      message: "The agent added a way to confirm the connection. Is the guide ready now?",
      primary: "Confirm and close",
      secondary: "Start over",
    },
    closed: {
      status: "Closed by reviewer",
      message: "You approved this version and closed the sample task.",
      primary: "Reopen task",
      secondary: "Start over",
    },
  };
  function showReview(next) {
    // Closing keeps the version the reviewer saw, so reopening restores the same draft.
    if (next !== "closed") revision.hidden = next !== "revised";
    const state = states[next];
    demo.dataset.state = next;
    demo.querySelector("#review-status").textContent = state.status;
    demo.querySelector("#version").textContent = revision.hidden ? "Agent’s edit" : "Agent’s revision";
    primary.textContent = state.primary;
    secondary.textContent = state.secondary;
    receipt.textContent = state.message;
  }
  primary.addEventListener("click", () => {
    const state = demo.dataset.state;
    if (state === "closed") showReview(revision.hidden ? "ready" : "revised");
    else showReview(state === "returned" ? "revised" : "closed");
  });
  secondary.addEventListener("click", () => {
    showReview(demo.dataset.state === "ready" ? "returned" : "ready");
  });
  demo.querySelector(".demo-action").hidden = false;
}
