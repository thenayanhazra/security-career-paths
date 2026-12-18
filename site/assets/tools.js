/* Security Career Paths — Interactive Tools: Path Finder, Certs Explorer, Transition Map */
(function () {
  "use strict";

  const rootMeta = document.querySelector('meta[name="site-root"]');
  const SITE_ROOT = rootMeta ? rootMeta.getAttribute("content") : "./";

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function familyClass(family) {
    const f = (family || "").toLowerCase();
    if (f.includes("defend")) return "fam-defend";
    if (f.includes("attack")) return "fam-attack";
    if (f.includes("build")) return "fam-build";
    if (f.includes("govern")) return "fam-govern";
    if (f.includes("ai")) return "fam-ai";
    return "fam-leadership";
  }

  function updateQueryParams(paramsObj) {
    if (!window.history || !window.history.replaceState) return;
    const params = new URLSearchParams();
    Object.keys(paramsObj).forEach(function (k) {
      const v = paramsObj[k];
      if (v && v !== "all") params.set(k, v);
    });
    const qs = params.toString();
    const nextUrl = window.location.pathname + (qs ? "?" + qs : "") + window.location.hash;
    window.history.replaceState(null, "", nextUrl);
  }

  /* =========================================================================
     1. INTERACTIVE PATH FINDER (finder.html)
     ========================================================================= */
  const finderRoot = document.getElementById("path-finder-app");
  if (finderRoot) {
    const state = {
      workStyle: null,
      coding: null,
      onCall: null,
      background: null,
      entryPref: null,
    };

    const BACKGROUND_MAP = {
      "new-to-tech": {
        label: "New to tech / career changer",
        paths: [
          "security-operations",
          "governance-risk-compliance",
          "security-awareness-culture",
          "identity-access-management",
          "vulnerability-management",
        ],
        note: "Accessible entry point without prior engineering years",
      },
      "it-ops": {
        label: "IT support, sysadmin or networking",
        paths: [
          "security-operations",
          "vulnerability-management",
          "identity-access-management",
          "security-engineering-architecture",
          "ot-industrial-security",
        ],
        note: "Builds directly on your systems, directory or networking background",
      },
      "dev-data": {
        label: "Software or data engineering",
        paths: [
          "application-security",
          "detection-engineering",
          "ai-security-engineering",
          "vulnerability-research",
          "hardware-iot-security",
        ],
        note: "Leverages your coding and engineering habits directly",
      },
      "cloud-devops": {
        label: "Cloud, DevOps or platform engineering",
        paths: [
          "cloud-security",
          "security-engineering-architecture",
          "detection-engineering",
          "ai-security-engineering",
        ],
        note: "Carries over your IaC, cloud and automation skills",
      },
      "audit-legal": {
        label: "Audit, compliance, risk or legal",
        paths: ["governance-risk-compliance", "privacy", "ai-governance-assurance"],
        note: "Direct fit for regulatory, risk and assurance backgrounds",
      },
      "education-comms": {
        label: "Education, learning design or communications",
        paths: ["security-awareness-culture", "governance-risk-compliance", "privacy"],
        note: "Carries over your teaching, facilitation and plain-language writing skills",
      },
      "ml-ai": {
        label: "Data science or ML engineering",
        paths: ["ai-security-engineering", "ai-red-teaming", "ai-governance-assurance"],
        note: "Uses your knowledge of how models, data pipelines and agents work",
      },
      "industrial": {
        label: "Control, electrical or embedded engineering",
        paths: ["ot-industrial-security", "hardware-iot-security", "security-engineering-architecture"],
        note: "Pairs your industrial, electrical or embedded engineering knowledge with security",
      },
      "in-security": {
        label: "Already working in security",
        paths: [
          "detection-engineering",
          "incident-response-forensics",
          "cloud-security",
          "security-engineering-architecture",
          "ai-security-engineering",
          "ai-red-teaming",
          "security-leadership",
        ],
        note: "Strong next step for practitioners moving sideways or up",
      },
    };

    const ON_CALL_HEAVY = new Set(["security-operations", "incident-response-forensics"]);

    fetch(SITE_ROOT + "data/paths.json")
      .then((r) => r.json())
      .then(function (paths) {
        const resultsEl = document.getElementById("finder-results");
        const choiceButtons = finderRoot.querySelectorAll(".choice-btn[data-q]");
        const resetBtn = document.getElementById("finder-reset");

        // Hydrate initial answers from URL query parameters if present
        const urlParams = new URLSearchParams(window.location.search);
        const choiceButtonsArr = Array.from(choiceButtons);
        Object.keys(state).forEach(function (q) {
          const val = urlParams.get(q);
          if (!val) return;
          const matchBtn = choiceButtonsArr.find(
            (b) => b.getAttribute("data-q") === q && b.getAttribute("data-val") === val
          );
          if (matchBtn) {
            state[q] = val;
            matchBtn.setAttribute("aria-pressed", "true");
          }
        });

        function renderResults() {
          const answered = Object.values(state).filter(Boolean).length;
          const scored = paths.map(function (p) {
            let score = 0;
            const reasons = [];

            if (state.workStyle && (p.work_styles || []).includes(state.workStyle)) {
              score += 35;
              reasons.push("Matches how you like to work");
            }
            if (state.coding) {
              if (p.coding_level === state.coding) {
                score += 26;
                reasons.push("Matches your coding preference");
              } else {
                const order = ["daily", "regularly", "occasionally", "rarely"];
                const diff = Math.abs(order.indexOf(p.coding_level) - order.indexOf(state.coding));
                if (diff === 1) score += 10;
              }
            }
            if (state.onCall === "office-hours") {
              if (!ON_CALL_HEAVY.has(p.slug)) {
                score += 14;
                reasons.push("Mostly predictable hours");
              } else {
                score -= 12;
              }
            } else if (state.onCall === "shifts-ok" && ON_CALL_HEAVY.has(p.slug)) {
              score += 14;
              reasons.push("Fits live operations and response");
            }
            if (state.background && BACKGROUND_MAP[state.background]) {
              const bg = BACKGROUND_MAP[state.background];
              if (bg.paths.includes(p.slug)) {
                score += 28;
                reasons.push(bg.note);
              }
            }
            if (state.entryPref === "beginner") {
              if (p.entry_accessible) {
                score += 22;
                reasons.push("Accessible entry point");
              } else {
                score -= 8;
              }
            } else if (state.entryPref === "specialist" && !p.entry_accessible) {
              score += 10;
            }

            return { path: p, score: score, reasons: reasons };
          });

          scored.sort((a, b) => b.score - a.score || a.path.title.localeCompare(b.path.title));

          if (answered === 0) {
            resultsEl.innerHTML =
              '<h2 style="font-family:var(--font-serif);margin:0 0 8px;">Your top matches</h2>' +
              '<p style="color:var(--ink-muted);margin:0 0 14px;font-size:0.93rem;">Select any answers on the left to rank all ' +
              paths.length +
              ' paths. You can answer one question or all five.</p>' +
              '<div class="match-card"><p style="margin:0;color:var(--ink-secondary);font-size:0.9rem;">Not sure where to start? Try picking <strong>what kind of work draws you in</strong> and <strong>what you already know</strong>—those two questions narrow the field fastest.</p></div>';
            return;
          }

          const top = scored.slice(0, 3);
          const runners = scored.slice(3, 6);

          let html =
            '<h2 style="font-family:var(--font-serif);margin:0 0 6px;">Top matches for you</h2>' +
            '<p style="color:var(--ink-muted);margin:0 0 16px;font-size:0.88rem;">Based on ' +
            answered +
            " of 5 answers. Spend a weekend trying the free labs on two of these before committing.</p>";

          top.forEach(function (entry, idx) {
            const p = entry.path;
            html +=
              '<div class="match-card">' +
              '<div class="match-top">' +
              '<div><a class="match-title" href="' +
              esc(SITE_ROOT + p.url) +
              '">' +
              (idx + 1) +
              ". " +
              esc(p.title) +
              "</a></div>" +
              '<span class="badge ' +
              familyClass(p.family) +
              '">' +
              esc(p.family) +
              "</span>" +
              "</div>" +
              '<p style="margin:6px 0 8px;font-size:0.9rem;color:var(--ink-secondary);">' +
              esc(p.one_line) +
              "</p>" +
              '<div style="font-size:0.8rem;color:var(--ink-muted);">Typical entry: ' +
              esc(p.typical_entry) +
              "</div>";
            if (entry.reasons.length) {
              html +=
                '<div class="match-reasons">' +
                entry.reasons.map((r) => '<span class="reason-tag">' + esc(r) + "</span>").join("") +
                "</div>";
            }
            html += "</div>";
          });

          html +=
            '<div style="margin-top:16px;padding-top:14px;border-top:1px solid var(--border);">' +
            '<div style="font-size:0.78rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:var(--ink-muted);margin-bottom:8px;">Also worth a look</div>' +
            '<div class="neighbour-chips">' +
            runners
              .map(
                (r) =>
                  '<a class="chip-link" href="' +
                  esc(SITE_ROOT + r.path.url) +
                  '">' +
                  esc(r.path.title) +
                  "</a>"
              )
              .join("") +
            "</div></div>";

          resultsEl.innerHTML = html;
        }

        choiceButtons.forEach(function (btn) {
          btn.addEventListener("click", function () {
            const q = btn.getAttribute("data-q");
            const val = btn.getAttribute("data-val");
            if (state[q] === val) {
              state[q] = null;
              btn.setAttribute("aria-pressed", "false");
            } else {
              state[q] = val;
              finderRoot
                .querySelectorAll('.choice-btn[data-q="' + q + '"]')
                .forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
            }
            updateQueryParams(state);
            renderResults();
          });
        });

        if (resetBtn) {
          resetBtn.addEventListener("click", function () {
            Object.keys(state).forEach((k) => (state[k] = null));
            choiceButtons.forEach((b) => b.setAttribute("aria-pressed", "false"));
            updateQueryParams(state);
            renderResults();
          });
        }

        renderResults();
      });
  }

  /* =========================================================================
     2. FILTERABLE CERTIFICATIONS EXPLORER (certifications.html)
     ========================================================================= */
  const certsRoot = document.getElementById("certs-explorer-app");
  if (certsRoot) {
    fetch(SITE_ROOT + "data/certifications.json")
      .then((r) => r.json())
      .then(function (data) {
        const rows = data.entries || [];
        const searchEl = document.getElementById("cert-search");
        const familyEl = document.getElementById("cert-family");
        const levelBtns = certsRoot.querySelectorAll(".choice-btn[data-level]");
        const countEl = document.getElementById("cert-count");
        const tbody = document.getElementById("cert-tbody");
        let activeLevel = "all";

        // Hydrate initial filters from URL query parameters
        const urlParams = new URLSearchParams(window.location.search);
        if (urlParams.get("q")) searchEl.value = urlParams.get("q");
        if (urlParams.get("family")) {
          const optExists = Array.from(familyEl.options).some(
            (o) => o.value === urlParams.get("family")
          );
          if (optExists) familyEl.value = urlParams.get("family");
        }
        if (urlParams.get("level")) {
          const lvl = urlParams.get("level").toLowerCase();
          const matchBtn = Array.from(levelBtns).find(
            (b) => b.getAttribute("data-level") === lvl
          );
          if (matchBtn) {
            activeLevel = lvl;
            levelBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === matchBtn)));
          }
        }

        function syncAndRender() {
          updateQueryParams({
            q: searchEl.value.trim(),
            family: familyEl.value,
            level: activeLevel,
          });
          render();
        }

        function render() {
          const q = (searchEl.value || "").trim().toLowerCase();
          const fam = familyEl.value;
          const filtered = rows.filter(function (row) {
            if (fam !== "all" && row.family !== fam) return false;
            if (activeLevel !== "all" && row.level.toLowerCase() !== activeLevel) return false;
            if (q) {
              const hay = (
                row.name +
                " " +
                (row.note || "") +
                " " +
                row.path_title +
                " " +
                row.family +
                " " +
                row.level
              ).toLowerCase();
              if (!hay.includes(q)) return false;
            }
            return true;
          });

          countEl.textContent =
            "Showing " + filtered.length + " of " + rows.length + " path certification entries";

          if (!filtered.length) {
            tbody.innerHTML =
              '<tr><td colspan="4" style="text-align:center;padding:24px;color:var(--ink-muted);">No matching certifications. Try clearing a filter or searching another term.</td></tr>';
            return;
          }

          tbody.innerHTML = filtered
            .map(function (r) {
              const lvlCls = "level-" + r.level.toLowerCase();
              const noteHtml = r.note ? '<span class="cert-note">' + esc(r.note) + "</span>" : "";
              return (
                "<tr>" +
                "<td><strong>" +
                esc(r.name) +
                "</strong>" +
                noteHtml +
                "</td>" +
                '<td><span class="level-badge ' +
                lvlCls +
                '">' +
                esc(r.level) +
                "</span></td>" +
                '<td><a href="' +
                esc(SITE_ROOT + r.path_url) +
                '">' +
                esc(r.path_title) +
                "</a></td>" +
                '<td><span class="badge ' +
                familyClass(r.family) +
                '">' +
                esc(r.family) +
                "</span></td>" +
                "</tr>"
              );
            })
            .join("");
        }

        searchEl.addEventListener("input", syncAndRender);
        familyEl.addEventListener("change", syncAndRender);
        levelBtns.forEach(function (btn) {
          btn.addEventListener("click", function () {
            activeLevel = btn.getAttribute("data-level");
            levelBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
            syncAndRender();
          });
        });

        render();
      });
  }

  /* =========================================================================
     3. INTERACTIVE CAREER TRANSITION MAP (map.html)
     ========================================================================= */
  const mapRoot = document.getElementById("transition-map-app");
  if (mapRoot) {
    Promise.all([
      fetch(SITE_ROOT + "data/paths.json").then((r) => r.json()),
      fetch(SITE_ROOT + "data/transitions.json").then((r) => r.json()),
    ]).then(function ([paths, transitionsData]) {
      const bySlug = {};
      paths.forEach((p) => (bySlug[p.slug] = p));
      const moves = transitionsData.moves || [];

      const boardEl = document.getElementById("map-board");
      const inspectorEl = document.getElementById("map-inspector");
      const FAMILY_ORDER = [
        "Defend",
        "Attack and assess",
        "Build",
        "Govern",
        "AI security",
        "Leadership",
      ];

      boardEl.innerHTML = FAMILY_ORDER.map(function (fam) {
        const items = paths.filter((p) => p.family === fam);
        return (
          '<div class="map-family-row">' +
          '<h3 class="map-family-title">' +
          esc(fam) +
          "</h3>" +
          '<div class="map-nodes">' +
          items
            .map(
              (p) =>
                '<button type="button" class="map-node" data-slug="' +
                esc(p.slug) +
                '">' +
                esc(p.title) +
                "</button>"
            )
            .join("") +
          "</div></div>"
        );
      }).join("");

      const nodeButtons = Array.from(boardEl.querySelectorAll(".map-node"));

      function selectPath(slug, updateHash) {
        const p = bySlug[slug];
        if (!p) return;
        const neighSet = new Set(p.neighbours || []);

        if (updateHash && window.history && window.history.replaceState) {
          window.history.replaceState(null, "", "#" + slug);
        }

        nodeButtons.forEach(function (btn) {
          const s = btn.getAttribute("data-slug");
          btn.classList.toggle("is-selected", s === slug);
          btn.classList.toggle("is-neighbour", neighSet.has(s));
          btn.classList.toggle("is-dimmed", s !== slug && !neighSet.has(s));
        });

        const relatedMoves = moves.filter(
          (m) =>
            (m.from_slugs || []).includes(slug) || (m.to_slugs || []).includes(slug)
        );

        let html =
          '<span class="badge ' +
          familyClass(p.family) +
          '">' +
          esc(p.family) +
          "</span>" +
          "<h2>" +
          esc(p.title) +
          "</h2>" +
          '<p style="color:var(--ink-secondary);margin:0 0 14px;font-size:0.93rem;">' +
          esc(p.one_line) +
          "</p>" +
          '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:16px;">' +
          '<span class="meta-pill">Entry: ' +
          esc(p.typical_entry) +
          "</span>" +
          '<span class="meta-pill">Coding: ' +
          esc(p.coding_label) +
          "</span>" +
          "</div>" +
          '<a class="btn btn-primary" style="width:100%;margin-bottom:18px;" href="' +
          esc(SITE_ROOT + p.url) +
          '">Read full path guide →</a>' +
          '<div style="font-size:0.76rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:var(--ink-muted);margin-bottom:8px;">Direct neighbouring paths (' +
          (p.neighbours || []).length +
          ")</div>" +
          '<div class="neighbour-chips" style="margin-bottom:18px;">' +
          (p.neighbours || [])
            .map(function (ns) {
              const np = bySlug[ns];
              if (!np) return "";
              return (
                '<button type="button" class="chip-link" data-jump="' +
                esc(ns) +
                '" style="cursor:pointer;font-family:var(--font-sans);">' +
                esc(np.title) +
                "</button>"
              );
            })
            .join("") +
          "</div>";

        if (relatedMoves.length) {
          html +=
            '<div style="font-size:0.76rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:var(--ink-muted);margin-bottom:8px;">Documented career transitions</div>';
          relatedMoves.forEach(function (m) {
            html +=
              '<div class="transition-item">' +
              '<div style="margin-bottom:4px;"><strong>' +
              esc(m.from_label) +
              " → " +
              esc(m.to_label) +
              "</strong></div>" +
              '<div style="color:var(--ink-secondary);margin-bottom:3px;"><strong>Carries over:</strong> ' +
              esc(m.carries_over) +
              "</div>" +
              '<div style="color:var(--ink-muted);"><strong>What to add:</strong> ' +
              esc(m.to_add) +
              "</div></div>";
          });
        }

        inspectorEl.innerHTML = html;
        inspectorEl.querySelectorAll("[data-jump]").forEach(function (b) {
          b.addEventListener("click", function () {
            selectPath(b.getAttribute("data-jump"), true);
          });
        });
      }

      nodeButtons.forEach(function (btn) {
        btn.addEventListener("click", function () {
          selectPath(btn.getAttribute("data-slug"), true);
        });
      });

      const hasValidHash = window.location.hash && bySlug[window.location.hash.slice(1)];
      const initialSlug = hasValidHash ? window.location.hash.slice(1) : "security-operations";
      selectPath(initialSlug, false);
    });
  }

  /* =========================================================================
     4. INTERACTIVE INTERVIEW PREP (interviews.html)
     ========================================================================= */
  const qaRoot = document.getElementById("interview-prep-app");
  if (qaRoot) {
    const STORAGE_KEY = "scp-practised-qa";
    const searchEl = document.getElementById("qa-search");
    const catSelectEl = document.getElementById("qa-category");
    const levelSelectEl = document.getElementById("qa-level");
    const mockBtn = document.getElementById("qa-mock-btn");
    const pillsEl = document.getElementById("qa-pills");
    const countEl = document.getElementById("qa-count");
    const listEl = document.getElementById("qa-list");
    const toggleAllBtn = document.getElementById("qa-toggle-all");
    const failuresGridEl = document.getElementById("qa-failures-grid");
    const progressTextEl = document.getElementById("qa-progress-text");
    const progressFillEl = document.getElementById("qa-progress-fill");
    const progressTrackEl = qaRoot.querySelector(".qa-progress-track");
    const hidePractisedEl = document.getElementById("qa-hide-practised");
    const resetProgressBtn = document.getElementById("qa-reset-progress");

    const stagesPanel = document.querySelector(".stages-panel");
    if (stagesPanel) {
      stagesPanel.addEventListener("toggle", function () {
        const chev = stagesPanel.querySelector(".qa-chevron");
        if (chev) chev.textContent = stagesPanel.open ? "Hide stages ▴" : "Show stages ▾";
      });
    }

    let allExpanded = false;
    let lastMockId = null;

    function loadPractised() {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        const arr = raw ? JSON.parse(raw) : [];
        return new Set(Array.isArray(arr) ? arr : []);
      } catch (e) {
        return new Set();
      }
    }

    function savePractised(setObj) {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(Array.from(setObj)));
      } catch (e) {}
    }

    const practisedSet = loadPractised();

    function catBadgeClass(cat) {
      const c = (cat || "").toLowerCase();
      if (c.includes("defend")) return "fam-defend";
      if (c.includes("attack")) return "fam-attack";
      if (c.includes("build")) return "fam-build";
      if (c.includes("govern")) return "fam-govern";
      if (c.includes("ai")) return "fam-ai";
      if (c.includes("leadership")) return "fam-leadership";
      return "fam-neutral";
    }

    function levelBadgeClass(level) {
      const l = (level || "").toLowerCase();
      if (l === "entry") return "level-entry";
      if (l === "senior") return "level-senior";
      return "level-mid";
    }

    fetch(SITE_ROOT + "data/interviews.json")
      .then((r) => r.json())
      .then((data) => {
        const questions = data.questions || [];
        const categories = data.categories || [];
        const failureGroups = data.failure_groups || [];
        const validIds = new Set(questions.map((q) => q.id));

        // Prune any stale IDs from localStorage
        Array.from(practisedSet).forEach(function (id) {
          if (!validIds.has(id)) practisedSet.delete(id);
        });

        categories.forEach(function (c) {
          const opt = document.createElement("option");
          opt.value = c.slug;
          opt.textContent = c.name + " (" + c.count + ")";
          catSelectEl.appendChild(opt);
        });

        function updateProgressUI() {
          const total = questions.length;
          const done = practisedSet.size;
          const pct = total ? Math.round((done / total) * 100) : 0;
          if (progressTextEl) {
            progressTextEl.textContent = done + " / " + total + " practised (" + pct + "%)";
          }
          if (progressFillEl) progressFillEl.style.width = pct + "%";
          if (progressTrackEl) progressTrackEl.setAttribute("aria-valuenow", String(done));
        }

        function renderPills(activeSlug) {
          const items = [{ slug: "all", name: "All", count: questions.length }].concat(categories);
          pillsEl.innerHTML = items
            .map(function (c) {
              const active = c.slug === activeSlug;
              return (
                '<button type="button" class="qa-pill' +
                (active ? " is-active" : "") +
                '" data-cat="' +
                esc(c.slug) +
                '" aria-pressed="' +
                (active ? "true" : "false") +
                '">' +
                esc(c.name) +
                ' <span class="qa-pill-count">' +
                c.count +
                "</span></button>"
              );
            })
            .join("");
          pillsEl.querySelectorAll(".qa-pill").forEach(function (btn) {
            btn.addEventListener("click", function () {
              catSelectEl.value = btn.getAttribute("data-cat");
              render(true);
            });
          });
        }

        if (failuresGridEl) {
          failuresGridEl.innerHTML = failureGroups
            .map(function (fg) {
              return (
                '<div class="qa-failure-group">' +
                "<h3>" +
                esc(fg.title) +
                "</h3><ul>" +
                (fg.items || [])
                  .map(function (item) {
                    const sep = item.indexOf(":");
                    if (sep > 0 && sep < 60) {
                      return (
                        "<li><strong>" +
                        esc(item.slice(0, sep + 1)) +
                        "</strong>" +
                        esc(item.slice(sep + 1)) +
                        "</li>"
                      );
                    }
                    return "<li>" + esc(item) + "</li>";
                  })
                  .join("") +
                "</ul></div>"
              );
            })
            .join("");
        }

        // Restore URL query params
        const initParams = new URLSearchParams(window.location.search);
        if (initParams.get("q")) searchEl.value = initParams.get("q");
        if (initParams.get("category")) {
          const wanted = initParams.get("category");
          if (Array.from(catSelectEl.options).some((o) => o.value === wanted)) {
            catSelectEl.value = wanted;
          }
        }
        if (initParams.get("level") && levelSelectEl) {
          const wantedLvl = initParams.get("level");
          if (Array.from(levelSelectEl.options).some((o) => o.value === wantedLvl)) {
            levelSelectEl.value = wantedLvl;
          }
        }

        function syncToggleLabel() {
          const cards = Array.from(listEl.querySelectorAll("details.qa-card"));
          cards.forEach(function (d) {
            const chev = d.querySelector(".qa-chevron");
            if (chev) chev.textContent = d.open ? "Hide answer ▴" : "Reveal answer ▾";
          });
          const openCount = cards.filter((d) => d.open).length;
          allExpanded = cards.length > 0 && openCount === cards.length;
          toggleAllBtn.textContent = allExpanded ? "Collapse all answers" : "Reveal all answers";
        }

        function render(syncUrl) {
          const qText = (searchEl.value || "").trim().toLowerCase();
          const catSlug = catSelectEl.value || "all";
          const levelVal = levelSelectEl ? levelSelectEl.value || "all" : "all";
          const hidePractised = !!(hidePractisedEl && hidePractisedEl.checked);

          if (syncUrl) {
            updateQueryParams({ q: qText, category: catSlug, level: levelVal });
          }

          renderPills(catSlug);
          updateProgressUI();

          const filtered = questions.filter(function (item) {
            if (catSlug !== "all" && item.category_slug !== catSlug) return false;
            if (levelVal !== "all" && item.level !== levelVal) return false;
            if (hidePractised && practisedSet.has(item.id)) return false;
            if (!qText) return true;
            const hay = (
              item.question +
              " " +
              item.category +
              " " +
              item.level +
              " " +
              item.testing +
              " " +
              item.answer +
              " " +
              item.failures
            ).toLowerCase();
            return hay.includes(qText);
          });

          countEl.textContent =
            "Showing " + filtered.length + " of " + questions.length + " interview questions";

          if (!filtered.length) {
            listEl.innerHTML =
              '<div class="qa-empty"><p>No interview questions match those filters. Try clearing your search, switching level/category, or unticking "Hide practised".</p></div>';
            syncToggleLabel();
            return;
          }

          listEl.innerHTML = filtered
            .map(function (item) {
              const isDone = practisedSet.has(item.id);
              return (
                '<details class="qa-card' +
                (isDone ? " is-practised" : "") +
                '" data-qid="' +
                esc(item.id) +
                '"' +
                (allExpanded ? " open" : "") +
                ">" +
                '<summary class="qa-summary">' +
                '<div class="qa-summary-top">' +
                '<div class="qa-badges">' +
                '<span class="badge ' +
                catBadgeClass(item.category) +
                '">' +
                esc(item.category) +
                "</span>" +
                '<span class="qa-level-pill ' +
                levelBadgeClass(item.level) +
                '">' +
                esc(item.level) +
                "</span>" +
                (isDone ? '<span class="qa-done-tag">Practised ✓</span>' : "") +
                "</div>" +
                '<span class="qa-chevron" aria-hidden="true">Reveal answer ▾</span>' +
                "</div>" +
                '<h3 class="qa-question">' +
                esc(item.question) +
                "</h3>" +
                '<p class="qa-testing"><strong>What they are testing:</strong> ' +
                esc(item.testing) +
                "</p>" +
                "</summary>" +
                '<div class="qa-body">' +
                '<div class="qa-answer">' +
                '<div class="qa-block-label">Strong answer</div>' +
                item.answer_html +
                "</div>" +
                '<div class="qa-failures">' +
                '<div class="qa-block-label">Common failure points</div>' +
                "<p>" +
                item.failures_html +
                "</p>" +
                "</div>" +
                '<div class="qa-card-foot">' +
                '<button type="button" class="qa-practice-btn' +
                (isDone ? " is-done" : "") +
                '" data-practice="' +
                esc(item.id) +
                '" aria-pressed="' +
                (isDone ? "true" : "false") +
                '">' +
                (isDone ? "Practised ✓" : "Mark as practised") +
                "</button>" +
                '<a href="' +
                esc(SITE_ROOT + item.guide_url) +
                '">Open in full guide →</a>' +
                "</div>" +
                "</div>" +
                "</details>"
              );
            })
            .join("");

          listEl.querySelectorAll("details.qa-card").forEach(function (d) {
            d.addEventListener("toggle", syncToggleLabel);
          });

          listEl.querySelectorAll(".qa-practice-btn").forEach(function (btn) {
            btn.addEventListener("click", function () {
              const id = btn.getAttribute("data-practice");
              if (practisedSet.has(id)) {
                practisedSet.delete(id);
              } else {
                practisedSet.add(id);
              }
              savePractised(practisedSet);
              updateProgressUI();

              if (hidePractisedEl && hidePractisedEl.checked) {
                render(false);
                return;
              }
              const done = practisedSet.has(id);
              const card = btn.closest("details.qa-card");
              btn.classList.toggle("is-done", done);
              btn.setAttribute("aria-pressed", done ? "true" : "false");
              btn.textContent = done ? "Practised ✓" : "Mark as practised";
              if (card) {
                card.classList.toggle("is-practised", done);
                const badges = card.querySelector(".qa-badges");
                const existing = badges ? badges.querySelector(".qa-done-tag") : null;
                if (done && badges && !existing) {
                  const tag = document.createElement("span");
                  tag.className = "qa-done-tag";
                  tag.textContent = "Practised ✓";
                  badges.appendChild(tag);
                } else if (!done && existing) {
                  existing.remove();
                }
              }
            });
          });

          syncToggleLabel();
        }

        searchEl.addEventListener("input", function () {
          render(true);
        });
        catSelectEl.addEventListener("change", function () {
          render(true);
        });
        if (levelSelectEl) {
          levelSelectEl.addEventListener("change", function () {
            render(true);
          });
        }
        if (hidePractisedEl) {
          hidePractisedEl.addEventListener("change", function () {
            render(false);
          });
        }
        if (resetProgressBtn) {
          resetProgressBtn.addEventListener("click", function () {
            practisedSet.clear();
            savePractised(practisedSet);
            if (hidePractisedEl) hidePractisedEl.checked = false;
            render(false);
          });
        }
        if (mockBtn) {
          mockBtn.addEventListener("click", function () {
            const cards = Array.from(listEl.querySelectorAll("details.qa-card"));
            if (!cards.length) return;
            let pool = cards.filter((c) => !c.classList.contains("is-practised"));
            if (!pool.length) pool = cards;
            if (pool.length > 1 && lastMockId) {
              pool = pool.filter((c) => c.getAttribute("data-qid") !== lastMockId);
            }
            const pick = pool[Math.floor(Math.random() * pool.length)];
            lastMockId = pick.getAttribute("data-qid");
            cards.forEach((c) => c.classList.remove("is-mock-pick"));
            pick.open = false;
            syncToggleLabel();
            pick.classList.add("is-mock-pick");
            pick.scrollIntoView({ behavior: "smooth", block: "center" });
            const summary = pick.querySelector("summary");
            if (summary) summary.focus({ preventScroll: true });
          });
        }
        toggleAllBtn.addEventListener("click", function () {
          const next = !allExpanded;
          listEl.querySelectorAll("details.qa-card").forEach(function (d) {
            d.open = next;
          });
          syncToggleLabel();
        });

        render(false);
      });
  }

  /* =========================================================================
     5. INTERACTIVE 90-DAY STUDY PLAN GENERATOR (study-plan.html)
     ========================================================================= */
  const spRoot = document.getElementById("study-plan-app");
  if (spRoot) {
    const STORAGE_KEY = "scp-study-plan-progress-v1";
    const pathSelectEl = document.getElementById("sp-path");
    const levelBtns = Array.from(spRoot.querySelectorAll("[data-sp-level]"));
    const hourBtns = Array.from(spRoot.querySelectorAll("[data-sp-hours]"));
    const progressTextEl = document.getElementById("sp-progress-text");
    const progressFillEl = document.getElementById("sp-progress-fill");
    const progressTrackEl = document.getElementById("sp-progress-track");
    const summaryEl = document.getElementById("sp-summary");
    const phasesEl = document.getElementById("sp-phases");
    const copyMdBtn = document.getElementById("sp-copy-md");
    const printBtn = document.getElementById("sp-print");
    const resetBtn = document.getElementById("sp-reset");

    const HOURS_META = {
      "5": { label: "5 hrs/week", totalHours: "60 hours over 12 weeks", cadence: "Focused pace — 1 core topic or lab milestone per week." },
      "10": { label: "10 hrs/week", totalHours: "120 hours over 12 weeks", cadence: "Balanced pace — 2–3 study sessions plus a weekly hands-on lab." },
      "15": { label: "15+ hrs/week", totalHours: "180+ hours over 12 weeks", cadence: "Accelerated pace — full lab coverage plus documented portfolio write-ups." },
    };

    const spState = {
      path: pathSelectEl ? pathSelectEl.value : "application-security",
      level: "beginner",
      hours: "10",
    };

    function loadCompletedMap() {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        const parsed = raw ? JSON.parse(raw) : {};
        return parsed && typeof parsed === "object" ? parsed : {};
      } catch (e) {
        return {};
      }
    }

    function saveCompletedMap(mapObj) {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(mapObj));
      } catch (e) {}
    }

    const completedMap = loadCompletedMap();

    function copyText(text) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text).then(
          function () { return true; },
          function () { return false; }
        );
      }
      try {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        const ok = document.execCommand("copy");
        ta.remove();
        return Promise.resolve(Boolean(ok));
      } catch (e) {
        return Promise.resolve(false);
      }
    }

    function formatMdLinks(item) {
      if (!item || !item.links || !item.links.length) return item ? item.text : "";
      const linkStr = item.links
        .map(function (l) {
          return "[" + l.label + "](" + l.url + ")";
        })
        .join(", ");
      return item.text + " — Links: " + linkStr;
    }

    function buildPhases(plan, level, hours) {
      const learn = plan.learn_resources || [];
      const practise = plan.practice_tasks || [];
      const skills = plan.skills || [];
      const ready = plan.ready_milestones || [];
      const certs = plan.certifications || { starting: [], building: [], advanced: [] };

      const splitIdx = Math.max(2, Math.ceil(learn.length / 2));
      const p1Learn = learn.slice(0, hours === "5" ? Math.min(2, splitIdx) : splitIdx);
      const p2Learn = learn.slice(splitIdx, hours === "5" ? splitIdx + 2 : learn.length);
      const p2Prac = hours === "5" ? practise.slice(0, 3) : practise;

      const phase1Tasks = [];
      if (level === "beginner") {
        phase1Tasks.push({
          id: "p1-foundations",
          text: "Review networking, OS, scripting and cloud prerequisites in the Foundations guide.",
          html:
            'Review core IT and security prerequisites in the <a href="' +
            esc(SITE_ROOT + "guides/foundations.html") +
            '">Foundations guide</a> (networking, Linux/Windows, scripting and cloud basics).',
          md: "Review core IT and security prerequisites in the Foundations guide (guides/foundations.html).",
        });
        const skillSlice = skills.slice(0, hours === "5" ? 2 : 3);
        skillSlice.forEach(function (sk, idx) {
          phase1Tasks.push({
            id: "p1-skill-" + idx,
            text: "Build core skill: " + sk.text,
            html: "<strong>Core skill:</strong> " + sk.html,
            md: "Core skill: " + formatMdLinks(sk),
          });
        });
      } else {
        phase1Tasks.push({
          id: "p1-gap-audit",
          text: "Audit your current experience against the " + plan.title + " guide and pick 3 priority skill gaps.",
          html:
            'Audit your current experience against the <a href="' +
            esc(SITE_ROOT + plan.url) +
            '">' +
            esc(plan.title) +
            " path guide</a> and write down your top 3 skill gaps.",
          md: "Audit your current experience against the " + plan.title + " path guide and list your top 3 skill gaps.",
        });
        if (hours === "15" && skills.length) {
          skills.slice(0, 2).forEach(function (sk, idx) {
            phase1Tasks.push({
              id: "p1-int-skill-" + idx,
              text: "Deepen capability: " + sk.text,
              html: "<strong>Deepen capability:</strong> " + sk.html,
              md: "Deepen capability: " + formatMdLinks(sk),
            });
          });
        }
      }

      p1Learn.forEach(function (item, idx) {
        phase1Tasks.push({
          id: "p1-learn-" + idx,
          text: item.text,
          html: "<strong>Study:</strong> " + item.html,
          md: "Study: " + formatMdLinks(item),
        });
      });

      const phase2Tasks = [];
      p2Learn.forEach(function (item, idx) {
        phase2Tasks.push({
          id: "p2-learn-" + idx,
          text: item.text,
          html: "<strong>Deep-dive resource:</strong> " + item.html,
          md: "Deep-dive resource: " + formatMdLinks(item),
        });
      });
      p2Prac.forEach(function (item, idx) {
        phase2Tasks.push({
          id: "p2-prac-" + idx,
          text: item.text,
          html: "<strong>Hands-on lab:</strong> " + item.html,
          md: "Hands-on lab: " + formatMdLinks(item),
        });
      });
      if (hours === "15") {
        phase2Tasks.push({
          id: "p2-portfolio-doc",
          text: "Publish 1–2 lab write-ups or repositories following the Portfolios & Take-Homes rubric.",
          html:
            'Publish 1–2 structured lab write-ups or code repositories following the <a href="' +
            esc(SITE_ROOT + "guides/interviews-and-portfolios.html") +
            '">Portfolios &amp; take-homes rubric</a>.',
          md: "Publish 1-2 structured lab write-ups or repositories following guides/interviews-and-portfolios.html.",
        });
      }

      const phase3Tasks = [];
      ready.forEach(function (milestone, idx) {
        phase3Tasks.push({
          id: "p3-ready-" + idx,
          text: milestone,
          html: "<strong>Readiness check:</strong> " + esc(milestone),
          md: "Readiness check: " + milestone,
        });
      });

      const targetCerts =
        level === "beginner"
          ? (certs.starting || []).length
            ? { label: "Starting", list: certs.starting }
            : { label: "Building", list: certs.building || [] }
          : (certs.building || []).length
            ? { label: "Building", list: certs.building }
            : { label: "Advanced", list: certs.advanced || [] };

      if (targetCerts.list && targetCerts.list.length) {
        const certNames = targetCerts.list.join("; ");
        phase3Tasks.push({
          id: "p3-cert",
          text: "Evaluate " + targetCerts.label.toLowerCase() + " certification target: " + certNames,
          html:
            "<strong>Certification benchmark (" +
            esc(targetCerts.label) +
            "):</strong> Evaluate " +
            esc(certNames) +
            ' in the <a href="' +
            esc(SITE_ROOT + "certifications.html?family=" + encodeURIComponent(plan.family)) +
            '">Certifications Explorer</a>.',
          md: "Certification benchmark (" + targetCerts.label + "): " + certNames,
        });
      } else {
        phase3Tasks.push({
          id: "p3-cert",
          text: "Prioritise verifiable portfolio artefacts over certifications for this path.",
          html:
            '<strong>Signal over badges:</strong> Prioritise verifiable portfolio artefacts using <a href="' +
            esc(SITE_ROOT + "guides/interviews-and-portfolios.html") +
            '">Interviews and portfolios</a>.',
          md: "Signal over badges: prioritise verifiable portfolio artefacts (guides/interviews-and-portfolios.html).",
        });
      }

      phase3Tasks.push({
        id: "p3-interview",
        text: "Drill " + plan.family + " interview Q&As aloud and review common rejection points.",
        html:
          '<strong>Interview drills:</strong> Practise <a href="' +
          esc(SITE_ROOT + plan.interview_url) +
          '">' +
          esc(plan.family) +
          ' interview Q&amp;As</a> aloud and review <a href="' +
          esc(SITE_ROOT + "guides/interview-preparation.html#points-of-failure-why-strong-candidates-get-rejected") +
          '">common failure points</a>.',
        md: "Interview drills: practise " + plan.family + " Q&As (" + plan.interview_url + ") and review common failure points.",
      });

      phase3Tasks.push({
        id: "p3-live-roles",
        text: "Benchmark your CV against live open roles matching " + plan.title + ".",
        html:
          '<strong>Market calibration:</strong> Compare your CV and portfolio against <a href="' +
          esc(plan.job_search_url) +
          '" target="_blank" rel="noopener noreferrer">live open ' +
          esc(plan.title) +
          " roles ↗</a> in AI Job Crawler.",
        md: "Market calibration: review live open roles at " + plan.job_search_url,
      });

      return [
        {
          id: "phase-1",
          weeks: "Weeks 1–4",
          title: "Foundations & Core Mental Models",
          desc:
            level === "beginner"
              ? "Build baseline concepts, vocabulary and mental models before touching complex tooling."
              : "Close targeted knowledge gaps quickly and map your prior experience to this path.",
          tasks: phase1Tasks,
        },
        {
          id: "phase-2",
          weeks: "Weeks 5–8",
          title: "Core Skills & Hands-on Labs",
          desc: "Move from reading to doing: complete practical labs, reproduce real scenarios and document what you build.",
          tasks: phase2Tasks,
        },
        {
          id: "phase-3",
          weeks: "Weeks 9–12",
          title: "Portfolio, Certifications & Interview Readiness",
          desc: "Validate every readiness milestone, drill realistic interview questions and calibrate against live job postings.",
          tasks: phase3Tasks,
        },
      ];
    }

    fetch(SITE_ROOT + "data/study-plans.json")
      .then((r) => r.json())
      .then(function (data) {
        const plans = data.plans || [];
        const bySlug = {};
        plans.forEach(function (p) {
          bySlug[p.slug] = p;
        });

        // Hydrate from URL params (?path=...&level=...&hours=...)
        const urlParams = new URLSearchParams(window.location.search);
        const qPath = urlParams.get("path");
        if (qPath && bySlug[qPath]) {
          spState.path = qPath;
        } else if (plans.length && !bySlug[spState.path]) {
          spState.path = plans[0].slug;
        }
        const qLevel = (urlParams.get("level") || "").toLowerCase();
        if (qLevel === "beginner" || qLevel === "intermediate") {
          spState.level = qLevel;
        }
        const qHours = urlParams.get("hours");
        if (qHours === "5" || qHours === "10" || qHours === "15") {
          spState.hours = qHours;
        }

        function syncControlUI() {
          if (pathSelectEl) pathSelectEl.value = spState.path;
          levelBtns.forEach(function (b) {
            b.setAttribute("aria-pressed", String(b.getAttribute("data-sp-level") === spState.level));
          });
          hourBtns.forEach(function (b) {
            b.setAttribute("aria-pressed", String(b.getAttribute("data-sp-hours") === spState.hours));
          });
        }

        let currentPhases = [];
        let currentPlan = null;

        function taskStorageKey(slug, taskId) {
          return slug + "::" + taskId;
        }

        function updateProgressBar() {
          if (!currentPlan) return;
          let total = 0;
          let done = 0;
          currentPhases.forEach(function (ph) {
            ph.tasks.forEach(function (t) {
              total += 1;
              if (completedMap[taskStorageKey(currentPlan.slug, t.id)]) done += 1;
            });
          });
          const pct = total ? Math.round((done / total) * 100) : 0;
          if (progressTextEl) {
            progressTextEl.textContent = done + " / " + total + " tasks completed (" + pct + "%)";
          }
          if (progressFillEl) progressFillEl.style.width = pct + "%";
          if (progressTrackEl) progressTrackEl.setAttribute("aria-valuenow", String(pct));
        }

        function buildMarkdownExport() {
          if (!currentPlan) return "";
          const hMeta = HOURS_META[spState.hours] || HOURS_META["10"];
          const lvlLabel = spState.level === "intermediate" ? "Intermediate" : "Beginner";
          const lines = [
            "# 90-Day Study Plan: " + currentPlan.title,
            "",
            "- **Family:** " + currentPlan.family,
            "- **Starting level:** " + lvlLabel,
            "- **Weekly commitment:** " + hMeta.label + " (" + hMeta.totalHours + ")",
            "- **Path guide:** https://thenayanhazra.github.io/security-career-paths/" + currentPlan.url,
            "- **Live open roles:** " + currentPlan.job_search_url,
            "",
          ];
          currentPhases.forEach(function (ph) {
            lines.push("## " + ph.weeks + " — " + ph.title);
            lines.push("_" + ph.desc + "_");
            lines.push("");
            ph.tasks.forEach(function (t) {
              const checked = completedMap[taskStorageKey(currentPlan.slug, t.id)] ? "x" : " ";
              lines.push("- [" + checked + "] " + t.md);
            });
            lines.push("");
          });
          return lines.join("\n");
        }

        function render(syncUrl) {
          currentPlan = bySlug[spState.path] || plans[0];
          if (!currentPlan) return;

          if (syncUrl) {
            updateQueryParams({
              path: spState.path,
              level: spState.level,
              hours: spState.hours,
            });
          }
          syncControlUI();

          const hMeta = HOURS_META[spState.hours] || HOURS_META["10"];
          const lvlLabel = spState.level === "intermediate" ? "Intermediate" : "Beginner";
          currentPhases = buildPhases(currentPlan, spState.level, spState.hours);

          if (summaryEl) {
            summaryEl.innerHTML =
              '<div class="sp-summary-top">' +
              "<div>" +
              '<div class="sp-summary-badges">' +
              '<span class="badge ' + familyClass(currentPlan.family) + '">' + esc(currentPlan.family) + "</span>" +
              '<span class="meta-pill">' + esc(lvlLabel) + "</span>" +
              '<span class="meta-pill">' + esc(hMeta.label) + " · " + esc(hMeta.totalHours) + "</span>" +
              "</div>" +
              "<h2>" + esc(currentPlan.title) + "</h2>" +
              '<p class="sp-summary-desc">' + esc(currentPlan.one_line) + " " + esc(hMeta.cadence) + "</p>" +
              "</div>" +
              '<div class="sp-summary-links">' +
              '<a class="btn btn-secondary" href="' + esc(SITE_ROOT + currentPlan.url) + '">Full path guide</a>' +
              '<a class="btn btn-secondary" href="' + esc(SITE_ROOT + currentPlan.interview_url) + '">Interview Q&amp;As</a>' +
              '<a class="btn btn-primary" href="' + esc(currentPlan.job_search_url) + '" target="_blank" rel="noopener noreferrer">See live open roles →</a>' +
              "</div>" +
              "</div>";
          }

          if (phasesEl) {
            phasesEl.innerHTML = currentPhases
              .map(function (ph) {
                const itemsHtml = ph.tasks
                  .map(function (t) {
                    const key = taskStorageKey(currentPlan.slug, t.id);
                    const isChecked = Boolean(completedMap[key]);
                    const inputId = "sp-chk-" + esc(t.id);
                    return (
                      '<li class="sp-task' + (isChecked ? " is-done" : "") + '">' +
                      '<label class="sp-task-label" for="' + inputId + '">' +
                      '<input id="' + inputId + '" type="checkbox" class="sp-task-checkbox" data-task-id="' + esc(t.id) + '"' +
                      (isChecked ? " checked" : "") +
                      ">" +
                      '<span class="sp-task-text">' + t.html + "</span>" +
                      "</label>" +
                      "</li>"
                    );
                  })
                  .join("");

                return (
                  '<section class="sp-phase-card" aria-label="' + esc(ph.weeks + " " + ph.title) + '">' +
                  '<div class="sp-phase-head">' +
                  '<span class="sp-week-pill">' + esc(ph.weeks) + "</span>" +
                  "<h3>" + esc(ph.title) + "</h3>" +
                  "<p>" + esc(ph.desc) + "</p>" +
                  "</div>" +
                  '<ul class="sp-task-list">' + itemsHtml + "</ul>" +
                  "</section>"
                );
              })
              .join("");

            phasesEl.querySelectorAll(".sp-task-checkbox").forEach(function (chk) {
              chk.addEventListener("change", function () {
                const tid = chk.getAttribute("data-task-id");
                const key = taskStorageKey(currentPlan.slug, tid);
                if (chk.checked) {
                  completedMap[key] = true;
                } else {
                  delete completedMap[key];
                }
                saveCompletedMap(completedMap);
                const li = chk.closest(".sp-task");
                if (li) li.classList.toggle("is-done", chk.checked);
                updateProgressBar();
              });
            });
          }

          updateProgressBar();
        }

        if (pathSelectEl) {
          pathSelectEl.addEventListener("change", function () {
            spState.path = pathSelectEl.value;
            render(true);
          });
        }
        levelBtns.forEach(function (btn) {
          btn.addEventListener("click", function () {
            spState.level = btn.getAttribute("data-sp-level");
            render(true);
          });
        });
        hourBtns.forEach(function (btn) {
          btn.addEventListener("click", function () {
            spState.hours = btn.getAttribute("data-sp-hours");
            render(true);
          });
        });
        if (copyMdBtn) {
          copyMdBtn.addEventListener("click", function () {
            copyText(buildMarkdownExport()).then(function (ok) {
              copyMdBtn.textContent = ok ? "Copied ✓" : "Copy failed";
              setTimeout(function () {
                copyMdBtn.textContent = "Copy as Markdown";
              }, 1800);
            });
          });
        }
        if (printBtn) {
          printBtn.addEventListener("click", function () {
            window.print();
          });
        }
        if (resetBtn) {
          resetBtn.addEventListener("click", function () {
            if (!currentPlan) return;
            const prefix = currentPlan.slug + "::";
            Object.keys(completedMap).forEach(function (k) {
              if (k.startsWith(prefix)) delete completedMap[k];
            });
            saveCompletedMap(completedMap);
            render(false);
          });
        }

        render(false);
      });
  }
})();
