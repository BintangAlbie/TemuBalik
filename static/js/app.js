(() => {
  const state = {
    folder: document.getElementById("folderInput").value,
    folders: [],
    files: [],
    activeDoc: null,
    activePrep: null,
    lastVsmResult: null,
    showAllRankings: false,
  };

  const MAX_TOKEN_CHIPS = 200;
  const MAX_TABLE_ROWS = 150;
  const DEFAULT_RANKINGS_LIMIT = 20;

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function showStatus(msg, type = "ok") {
    const el = document.getElementById("statusBanner");
    el.textContent = msg;
    el.className = "status-banner " + (type === "error" ? "is-error" : "is-ok");
    clearTimeout(showStatus._timer);
    showStatus._timer = setTimeout(() => el.classList.add("hidden"), 5000);
  }

  // --- Theme Toggle ---
  const themeBtn = document.getElementById("btnThemeToggle");
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    const isDark = theme === "dark";
    themeBtn.setAttribute("aria-pressed", String(isDark));
    themeBtn.textContent = isDark ? "Tema: Gelap" : "Tema: Terang";
    try {
      localStorage.setItem("ir_workbench_theme", theme);
    } catch (_) {}
  }

  try {
    const savedTheme = localStorage.getItem("ir_workbench_theme");
    if (savedTheme === "dark" || savedTheme === "light") {
      applyTheme(savedTheme);
    }
  } catch (_) {}

  themeBtn.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme");
    applyTheme(current === "dark" ? "light" : "dark");
  });

  // --- Accessible Tabs ---
  const tabTriggers = Array.from(document.querySelectorAll(".tab-trigger"));
  const tabPanels = Array.from(document.querySelectorAll(".tab-panel"));

  function switchTab(tabId, moveFocus = false) {
    tabTriggers.forEach((btn) => {
      const isSelected = btn.dataset.tab === tabId;
      btn.classList.toggle("active", isSelected);
      btn.setAttribute("aria-selected", String(isSelected));
      btn.tabIndex = isSelected ? 0 : -1;
      if (isSelected && moveFocus) btn.focus();
    });

    tabPanels.forEach((panel) => {
      const isActive = panel.id === tabId;
      panel.classList.toggle("active", isActive);
      panel.hidden = !isActive;
    });
  }

  tabTriggers.forEach((btn, idx) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    btn.addEventListener("keydown", (e) => {
      let nextIdx = null;
      if (e.key === "ArrowRight") nextIdx = (idx + 1) % tabTriggers.length;
      else if (e.key === "ArrowLeft") nextIdx = (idx - 1 + tabTriggers.length) % tabTriggers.length;
      else if (e.key === "Home") nextIdx = 0;
      else if (e.key === "End") nextIdx = tabTriggers.length - 1;

      if (nextIdx !== null) {
        e.preventDefault();
        switchTab(tabTriggers[nextIdx].dataset.tab, true);
      }
    });
  });

  // --- Subfolder Switcher (Folder 1 .. Folder 5) ---
  async function loadFolders() {
    try {
      const res = await fetch("/api/folders");
      const data = await res.json();
      if (!data.ok) return;
      state.folders = data.folders || [];
      renderFolderSwitcher();
    } catch (_) {}
  }

  function renderFolderSwitcher() {
    const container = document.getElementById("folderSwitcher");
    if (!state.folders.length) {
      container.innerHTML = `<span class="meta-count">Tidak ada subfolder uji di documents/</span>`;
      return;
    }

    const activeLower = state.folder.toLowerCase();
    container.innerHTML = state.folders
      .map((f) => {
        const isActive = f.path.toLowerCase() === activeLower;
        const idxInfo = f.index_status && f.index_status.ready ? " · siap" : "";
        return `
          <button
            type="button"
            class="folder-btn ${isActive ? "is-active" : ""}"
            data-path="${escapeHtml(f.path)}"
            aria-pressed="${isActive}"
          >
            <span>${escapeHtml(f.name)}</span>
            <span class="folder-meta">(${f.file_count} file${idxInfo})</span>
          </button>
        `;
      })
      .join("");

    container.querySelectorAll(".folder-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.getElementById("folderInput").value = btn.dataset.path;
        loadFolder();
      });
    });
  }

  // --- Directory Listing (Fast Metadata Load) ---
  async function loadFolder() {
    const folderVal = document.getElementById("folderInput").value.trim();
    const tbody = document.getElementById("fileListBody");
    tbody.innerHTML = `<tr><td colspan="6" class="state-cell">Memuat daftar file dari direktori...</td></tr>`;

    // Reset VSM & All Roots view when switching folder
    document.getElementById("vsmResultsContainer").classList.add("hidden");
    document.getElementById("vsmEmptyState").classList.remove("hidden");
    document.getElementById("vsmErrorState").classList.add("hidden");
    document.getElementById("allRootsSection").classList.add("hidden");
    document.getElementById("btnShowAllRoots").setAttribute("aria-expanded", "false");
    state.lastVsmResult = null;
    state.showAllRankings = false;

    try {
      const res = await fetch(`/api/files?folder=${encodeURIComponent(folderVal)}`);
      const data = await res.json();
      if (!data.ok) {
        tbody.innerHTML = `<tr><td colspan="6" class="state-cell">${escapeHtml(data.error)}. Periksa kembali path direktori lalu tekan Muat Direktori.</td></tr>`;
        showStatus(data.error, "error");
        return;
      }

      state.folder = data.folder;
      document.getElementById("folderInput").value = data.folder;
      state.files = data.files;

      document.getElementById("statTotalFiles").textContent = String(state.files.length);
      const st = data.index_status || { indexed: 0, total: state.files.length, ready: false };
      document.getElementById("statIndexStatus").textContent = st.ready
        ? `Siap (${st.indexed}/${st.total})`
        : `${st.indexed}/${st.total}`;
      document.getElementById("fileCountLabel").textContent = `${state.files.length} file`;

      renderFolderSwitcher();
      renderFileList();
      populateDocSelect();

      if (state.files.length > 0) {
        await loadSingleDocument(state.files[0].filename);
      } else {
        state.activeDoc = null;
        state.activePrep = null;
        document.getElementById("statActiveDoc").textContent = "Tidak ada file";
        document.getElementById("singleDocView").classList.add("hidden");
        document.getElementById("singleDocEmpty").classList.remove("hidden");
      }
    } catch (err) {
      tbody.innerHTML = `<tr><td colspan="6" class="state-cell">Gagal terhubung ke server lokal: ${escapeHtml(err.message)}. Pastikan python app.py sedang berjalan.</td></tr>`;
      showStatus("Gagal memuat direktori: " + err.message, "error");
    }
  }

  function renderFileList() {
    const tbody = document.getElementById("fileListBody");
    if (!state.files.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="state-cell">Folder ini belum memiliki file .pdf, .doc, .docx, atau .txt.</td></tr>`;
      return;
    }

    const q = document.getElementById("filterFileInput").value.trim().toLowerCase();
    const indexedRows = state.files.map((f, idx) => ({ ...f, docNum: idx + 1 }));
    const filtered = q
      ? indexedRows.filter((f) => f.filename.toLowerCase().includes(q) || `d${f.docNum}`.includes(q))
      : indexedRows;

    document.getElementById("fileCountLabel").textContent = q
      ? `${filtered.length} dari ${state.files.length} file`
      : `${state.files.length} file`;

    if (!filtered.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="state-cell">Tidak ada file yang cocok dengan "${escapeHtml(q)}".</td></tr>`;
      return;
    }

    tbody.innerHTML = filtered
      .map((f) => {
        const isSelected = state.activeDoc && state.activeDoc.filename === f.filename;
        const wordText = f.word_count !== null && f.word_count !== undefined
          ? f.word_count.toLocaleString("id-ID")
          : "-";
        return `
          <tr class="${isSelected ? "row-selected" : ""}">
            <td class="num"><strong>D${f.docNum}</strong></td>
            <td>${escapeHtml(f.filename)}</td>
            <td><span class="format-tag">${escapeHtml(f.extension)}</span></td>
            <td class="num">${escapeHtml(f.size_readable)}</td>
            <td class="num">${wordText}</td>
            <td>
              <button
                type="button"
                class="btn btn-secondary btn-sm btn-open-doc"
                data-filename="${escapeHtml(f.filename)}"
                aria-label="Baca dokumen ${escapeHtml(f.filename)}"
              >
                ${isSelected ? "Dibuka" : "Baca"}
              </button>
            </td>
          </tr>
        `;
      })
      .join("");

    tbody.querySelectorAll(".btn-open-doc").forEach((btn) => {
      btn.addEventListener("click", () => loadSingleDocument(btn.dataset.filename));
    });
  }

  function populateDocSelect() {
    const sel = document.getElementById("prepDocSelect");
    if (!state.files.length) {
      sel.innerHTML = `<option value="">Tidak ada dokumen tersedia</option>`;
      return;
    }
    sel.innerHTML = state.files
      .map((f, i) => `<option value="${escapeHtml(f.filename)}">D${i + 1}: ${escapeHtml(f.filename)}</option>`)
      .join("");
  }

  // --- Index Entire Active Folder ---
  async function indexActiveFolder() {
    const btn = document.getElementById("btnIndexFolder");
    btn.disabled = true;
    const origText = btn.textContent;
    btn.textContent = "Mengindeks...";
    showStatus(`Sedang mengindeks ${state.files.length} dokumen pada folder aktif. Mohon tunggu sebentar...`, "ok");

    try {
      const res = await fetch("/api/index-folder", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ folder: state.folder, force: false }),
      });
      const data = await res.json();
      if (!data.ok) {
        showStatus(data.error, "error");
        return;
      }

      const s = data.stats;
      showStatus(
        `Indeks selesai: ${s.total_files} dokumen (${s.newly_indexed} baru diindeks, ${s.from_cache} dari cache) dalam ${s.elapsed_seconds} detik.`,
        "ok"
      );
      await loadFolders();
      await loadFolder();
    } catch (err) {
      showStatus("Gagal mengindeks folder: " + err.message, "error");
    } finally {
      btn.disabled = false;
      btn.textContent = origText;
    }
  }

  // --- Read Single Document ---
  async function loadSingleDocument(filename) {
    const loadingEl = document.getElementById("singleDocLoading");
    const errEl = document.getElementById("singleDocError");
    const emptyEl = document.getElementById("singleDocEmpty");
    const viewEl = document.getElementById("singleDocView");

    emptyEl.classList.add("hidden");
    errEl.classList.add("hidden");
    viewEl.classList.add("hidden");
    loadingEl.classList.remove("hidden");

    try {
      const res = await fetch(
        `/api/document?folder=${encodeURIComponent(state.folder)}&filename=${encodeURIComponent(filename)}`
      );
      const data = await res.json();
      loadingEl.classList.add("hidden");

      if (!data.ok) {
        errEl.textContent = `Gagal membaca dokumen: ${data.error}`;
        errEl.classList.remove("hidden");
        showStatus(data.error, "error");
        return;
      }

      state.activeDoc = data.document;
      state.activePrep = data.preprocessing;

      document.getElementById("statActiveDoc").textContent = data.document.filename;
      document.getElementById("prepDocSelect").value = data.document.filename;

      viewEl.classList.remove("hidden");
      document.getElementById("viewerFilename").textContent = data.document.filename;
      document.getElementById("viewerPath").textContent = data.document.filepath;
      document.getElementById("viewerChars").textContent = data.document.char_count.toLocaleString("id-ID");
      document.getElementById("viewerWords").textContent = data.document.word_count.toLocaleString("id-ID");
      document.getElementById("viewerUniqueRoots").textContent = data.preprocessing.unique_root_count.toLocaleString("id-ID");
      document.getElementById("viewerContent").textContent = data.document.content;

      const fmtTag = document.getElementById("viewerFormatTag");
      fmtTag.textContent = data.document.extension;
      fmtTag.classList.remove("hidden");

      renderFileList();
      renderPreprocessing();
      renderStemmingTable();
    } catch (err) {
      loadingEl.classList.add("hidden");
      errEl.textContent = `Terjadi kesalahan jaringan saat membaca dokumen: ${err.message}`;
      errEl.classList.remove("hidden");
    }
  }

  function renderTokens(containerId, list, emptyMsg) {
    const el = document.getElementById(containerId);
    if (!list || !list.length) {
      el.innerHTML = `<span class="meta-count">${escapeHtml(emptyMsg)}</span>`;
      return;
    }
    const sliced = list.slice(0, MAX_TOKEN_CHIPS);
    const chipsHtml = sliced.map((t) => `<span class="token-item">${escapeHtml(t)}</span>`).join("");
    const extraNote = list.length > MAX_TOKEN_CHIPS
      ? `<span class="meta-count">... (+${(list.length - MAX_TOKEN_CHIPS).toLocaleString("id-ID")} token lainnya)</span>`
      : "";
    el.innerHTML = chipsHtml + extraNote;
  }

  function renderPreprocessing() {
    const p = state.activePrep;
    if (!p) return;

    document.getElementById("mTokens").textContent = p.token_count.toLocaleString("id-ID");
    document.getElementById("mStopwords").textContent = p.removed_stopword_count.toLocaleString("id-ID");
    document.getElementById("mFiltered").textContent = p.filtered_count.toLocaleString("id-ID");
    document.getElementById("mStemmed").textContent = p.stemmed_count.toLocaleString("id-ID");
    document.getElementById("mUniqueRoots").textContent = p.unique_root_count.toLocaleString("id-ID");

    const cfText = p.case_folded || "(teks kosong)";
    document.getElementById("outCaseFold").textContent =
      cfText.length > 4000 ? cfText.slice(0, 4000) + ` ... (+${(cfText.length - 4000).toLocaleString("id-ID")} karakter lainnya)` : cfText;

    renderTokens("outTokens", p.tokens, "Tidak ada token ditemukan.");
    renderTokens("outFiltered", p.filtered_tokens, "Semua token termasuk stopword.");
    renderTokens("outRemoved", p.removed_stopwords, "Tidak ada stopword yang dihapus.");
    renderTokens("outStemmed", p.stemmed_tokens, "Tidak ada kata dasar dihasilkan.");

    renderRootWordsTable();
  }

  function renderRootWordsTable() {
    const p = state.activePrep;
    const tbody = document.getElementById("rootWordsBody");
    if (!p || !p.root_word_counts.length) {
      tbody.innerHTML = `<tr><td colspan="4" class="state-cell">Belum ada kata dasar. Pilih dokumen terlebih dahulu.</td></tr>`;
      return;
    }

    const q = document.getElementById("filterRootInput").value.trim().toLowerCase();
    const matched = q
      ? p.root_word_counts.filter((r) => r.term.toLowerCase().includes(q))
      : p.root_word_counts;

    if (!matched.length) {
      tbody.innerHTML = `<tr><td colspan="4" class="state-cell">Tidak ada kata dasar yang cocok dengan "${escapeHtml(q)}".</td></tr>`;
      return;
    }

    const rows = q ? matched : matched.slice(0, MAX_TABLE_ROWS);
    const maxCount = Math.max(...p.root_word_counts.map((r) => r.count), 1);

    let html = rows
      .map((r, i) => {
        const pct = Math.round((r.count / maxCount) * 100);
        return `
          <tr>
            <td class="num">${i + 1}</td>
            <td><strong>${escapeHtml(r.term)}</strong></td>
            <td class="num">${r.count}</td>
            <td>
              <div class="bar-track" aria-hidden="true"><div class="bar-fill" style="width:${pct}%"></div></div>
            </td>
          </tr>
        `;
      })
      .join("");

    if (!q && matched.length > MAX_TABLE_ROWS) {
      html += `<tr><td colspan="4" class="state-cell">Menampilkan ${MAX_TABLE_ROWS} kata dasar teratas dari ${matched.length.toLocaleString("id-ID")} kata dasar unik. Gunakan kotak saring di atas untuk mencari kata tertentu.</td></tr>`;
    }
    tbody.innerHTML = html;
  }

  function renderStemmingTable() {
    const p = state.activePrep;
    const tbody = document.getElementById("stemTableBody");
    document.getElementById("stemDocTitle").textContent = state.activeDoc ? state.activeDoc.filename : "Belum dipilih";

    if (!p || !p.unique_stemming_map.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="state-cell">Pilih dokumen terlebih dahulu untuk menampilkan tabel stemming.</td></tr>`;
      return;
    }

    const onlyChanged = document.getElementById("chkOnlyChanged").checked;
    const q = document.getElementById("filterStemInput").value.trim().toLowerCase();

    let matched = p.unique_stemming_map;
    if (onlyChanged) matched = matched.filter((r) => r.changed);
    if (q) matched = matched.filter((r) => r.original.includes(q) || r.stemmed.includes(q));

    if (!matched.length) {
      tbody.innerHTML = `<tr><td colspan="6" class="state-cell">Tidak ada kata yang memenuhi kriteria filter saat ini.</td></tr>`;
      return;
    }

    const rows = q ? matched : matched.slice(0, MAX_TABLE_ROWS);
    let html = rows
      .map((r, i) => {
        const statusTag = r.changed
          ? `<span class="tag-accent">Terstem</span>`
          : `<span class="tag-neutral">Tetap</span>`;

        const stepsHtml = r.steps.length
          ? r.steps
              .map(
                (s) =>
                  `<div class="trace-line">${escapeHtml(s.before)} -> [${escapeHtml(s.rule)}] -> <strong>${escapeHtml(s.after)}</strong></div>`
              )
              .join("")
          : `<span class="meta-count">Tidak ada imbuhan dipotong</span>`;

        return `
          <tr>
            <td class="num">${i + 1}</td>
            <td><code>${escapeHtml(r.original)}</code></td>
            <td><strong>${escapeHtml(r.stemmed)}</strong></td>
            <td>${statusTag}</td>
            <td class="num">${r.count}</td>
            <td>${stepsHtml}</td>
          </tr>
        `;
      })
      .join("");

    if (!q && matched.length > MAX_TABLE_ROWS) {
      html += `<tr><td colspan="6" class="state-cell">Menampilkan ${MAX_TABLE_ROWS} baris teratas dari ${matched.length.toLocaleString("id-ID")} kata unik. Gunakan kotak pencarian di atas untuk memeriksa kata tertentu.</td></tr>`;
    }
    tbody.innerHTML = html;
  }

  // --- Interactive Stem Tester ---
  async function runStemTest(evt) {
    evt.preventDefault();
    const text = document.getElementById("stemTestInput").value.trim();
    if (!text) {
      showStatus("Masukkan minimal satu kata untuk diuji pada Nazief & Adriani Stemmer.", "error");
      document.getElementById("stemTestInput").focus();
      return;
    }

    const out = document.getElementById("stemTestOutput");
    out.classList.remove("hidden");
    out.innerHTML = `<div class="state-box">Menjalankan Algoritma Nazief &amp; Adriani Stemmer...</div>`;

    try {
      const res = await fetch("/api/stem-word", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      const data = await res.json();
      if (!data.ok) {
        out.innerHTML = `<div class="state-box state-error">${escapeHtml(data.error)}</div>`;
        return;
      }

      out.innerHTML = data.results
        .map((r) => {
          const steps = r.steps.length
            ? r.steps
                .map(
                  (s) =>
                    `<div class="trace-line">${escapeHtml(s.stage)}: <strong>${escapeHtml(s.rule)}</strong> (${escapeHtml(s.before)} -> ${escapeHtml(s.after)})</div>`
                )
                .join("")
            : `<div class="trace-line">Tidak ada aturan yang aktif (sudah kata dasar).</div>`;

          return `
            <div class="stem-trace-card">
              <div class="stem-trace-head">
                <span>${escapeHtml(r.original)}</span> -> <span class="stem-out">${escapeHtml(r.stemmed)}</span>
              </div>
              ${steps}
            </div>
          `;
        })
        .join("");
    } catch (err) {
      out.innerHTML = `<div class="state-box state-error">Gagal menguji stemming: ${escapeHtml(err.message)}</div>`;
    }
  }

  // --- All Documents Root Summary ---
  async function toggleAllRootsSummary() {
    const section = document.getElementById("allRootsSection");
    const btn = document.getElementById("btnShowAllRoots");
    const isHidden = section.classList.contains("hidden");

    if (!isHidden) {
      section.classList.add("hidden");
      btn.setAttribute("aria-expanded", "false");
      return;
    }

    const tbody = document.getElementById("allRootsBody");
    section.classList.remove("hidden");
    btn.setAttribute("aria-expanded", "true");
    tbody.innerHTML = `<tr><td colspan="7" class="state-cell">Menghitung ringkasan kata dasar untuk ${state.files.length} dokumen (jika belum di-cache, ekstraksi pertama kali membutuhkan beberapa detik)...</td></tr>`;

    try {
      const res = await fetch(`/api/all-roots?folder=${encodeURIComponent(state.folder)}`);
      const data = await res.json();
      if (!data.ok) {
        tbody.innerHTML = `<tr><td colspan="7" class="state-cell">${escapeHtml(data.error)}</td></tr>`;
        return;
      }

      tbody.innerHTML = data.documents
        .map((d) => {
          if (d.error) {
            return `<tr><td>${d.doc_id}</td><td>${escapeHtml(d.filename)}</td><td colspan="5" class="state-cell">${escapeHtml(d.error)}</td></tr>`;
          }
          const topList = d.top_roots
            .slice(0, 8)
            .map((t) => `<span class="token-item">${escapeHtml(t.term)} (${t.count})</span>`)
            .join(" ");
          return `
            <tr>
              <td class="num"><strong>${d.doc_id}</strong></td>
              <td>${escapeHtml(d.filename)}</td>
              <td class="num">${d.total_tokens.toLocaleString("id-ID")}</td>
              <td class="num">${d.filtered_tokens.toLocaleString("id-ID")}</td>
              <td class="num">${d.total_root_words.toLocaleString("id-ID")}</td>
              <td class="num"><strong>${d.unique_root_count.toLocaleString("id-ID")}</strong></td>
              <td><div class="rank-matches">${topList}</div></td>
            </tr>
          `;
        })
        .join("");

      await loadFolders();
    } catch (err) {
      tbody.innerHTML = `<tr><td colspan="7" class="state-cell">Gagal memuat ringkasan: ${escapeHtml(err.message)}</td></tr>`;
    }
  }

  // --- VSM Search ---
  async function runSearchVSM(evt) {
    if (evt) evt.preventDefault();
    const query = document.getElementById("queryInput").value.trim();
    const weighting = document.getElementById("weightingSelect").value;

    const loadingEl = document.getElementById("vsmLoadingState");
    const errEl = document.getElementById("vsmErrorState");
    const emptyEl = document.getElementById("vsmEmptyState");
    const resultsEl = document.getElementById("vsmResultsContainer");

    if (!query) {
      errEl.textContent = "Query pencarian wajib diisi sebelum menghitung kemiripan.";
      errEl.classList.remove("hidden");
      document.getElementById("queryInput").focus();
      return;
    }

    emptyEl.classList.add("hidden");
    errEl.classList.add("hidden");
    resultsEl.classList.add("hidden");
    loadingEl.textContent = `Menghitung vektor term dan Cosine Similarity terhadap ${state.files.length} dokumen pada folder aktif...`;
    loadingEl.classList.remove("hidden");
    state.showAllRankings = false;

    try {
      const res = await fetch("/api/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, weighting, folder: state.folder }),
      });
      const data = await res.json();
      loadingEl.classList.add("hidden");

      if (!data.ok) {
        errEl.textContent = data.error;
        errEl.classList.remove("hidden");
        return;
      }

      state.lastVsmResult = data.result;
      renderVSMResult(data.result);
      await loadFolders();
    } catch (err) {
      loadingEl.classList.add("hidden");
      errEl.textContent = `Gagal menjalankan perhitungan VSM: ${err.message}`;
      errEl.classList.remove("hidden");
    }
  }

  function renderVSMResult(res) {
    document.getElementById("vsmResultsContainer").classList.remove("hidden");

    const modeLabel = res.weighting === "tfidf" ? "Pembobotan TF-IDF" : "Pembobotan TF (VSM Standar)";
    const timeNote = res.index_stats ? `, waktu ${res.index_stats.elapsed_seconds} dtk` : "";
    document.getElementById("vsmSummaryBadge").textContent =
      `${res.document_count} dokumen (${res.relevant_count} relevan), ${res.vocabulary_size.toLocaleString("id-ID")} term unik, ${modeLabel}${timeNote}`;

    document.getElementById("qOrig").textContent = res.query;
    renderTokens("qFiltered", res.query_preprocessing.filtered_tokens, "Tidak ada token query lolos filter.");
    renderTokens("qStemmed", res.query_preprocessing.stemmed_tokens, "Tidak ada kata dasar query.");
    document.getElementById("qNorm").textContent = res.query_norm.toFixed(4);

    renderRankingList();
    renderCalcTable();
    renderTermMatrix();
  }

  function renderRankingList() {
    const res = state.lastVsmResult;
    if (!res) return;

    const total = res.rankings.length;
    const limit = state.showAllRankings ? total : Math.min(DEFAULT_RANKINGS_LIMIT, total);
    const visible = res.rankings.slice(0, limit);

    document.getElementById("rankingCountNote").textContent =
      `Menampilkan ${visible.length} dari ${total} dokumen`;

    const toggleBtn = document.getElementById("btnToggleAllRankings");
    if (total > DEFAULT_RANKINGS_LIMIT) {
      toggleBtn.classList.remove("hidden");
      toggleBtn.textContent = state.showAllRankings
        ? `Ringkas ke ${DEFAULT_RANKINGS_LIMIT} Teratas`
        : `Tampilkan Semua (${total} Dokumen)`;
    } else {
      toggleBtn.classList.add("hidden");
    }

    const listEl = document.getElementById("rankingList");
    listEl.innerHTML = visible
      .map((r) => {
        const isTop = r.rank === 1 && r.relevant;
        const matchesHtml = r.matched_terms.length
          ? r.matched_terms
              .map((m) => `<span class="token-item">${escapeHtml(m.term)} (d=${m.w_doc}, q=${m.w_query})</span>`)
              .join("")
          : `<span class="meta-count">Tidak ada term query yang cocok pada dokumen ini.</span>`;

        return `
          <li class="rank-row ${isTop ? "is-top" : ""}">
            <div class="rank-num">#${r.rank}</div>
            <div>
              <div class="rank-heading">
                <span>${r.doc_id}: ${escapeHtml(r.filename)}</span>
                <span class="format-tag">${escapeHtml(r.extension)}</span>
                ${r.relevant ? `<span class="tag-ok">Relevan</span>` : `<span class="tag-neutral">Tidak Relevan</span>`}
              </div>
              <p class="rank-snippet">${escapeHtml(r.content_preview)}</p>
              <div class="rank-matches">${matchesHtml}</div>
            </div>
            <div class="rank-score">
              <div class="rank-score-num">${r.similarity.toFixed(6)}</div>
              <div class="rank-score-pct">Kemiripan ${r.similarity_percent}%</div>
              <div class="bar-track" aria-hidden="true">
                <div class="bar-fill" style="width:${Math.min(r.similarity_percent, 100)}%"></div>
              </div>
            </div>
          </li>
        `;
      })
      .join("");
  }

  function renderCalcTable() {
    const res = state.lastVsmResult;
    if (!res) return;

    document.getElementById("calcTableNote").textContent =
      `Seluruh ${res.rankings.length} dokumen diurutkan berdasarkan nilai CosSim`;

    const calcBody = document.getElementById("vsmCalcBody");
    calcBody.innerHTML = res.rankings
      .map(
        (r) => `
          <tr>
            <td><strong>#${r.rank}</strong></td>
            <td class="num"><strong>${r.doc_id}</strong></td>
            <td>${escapeHtml(r.filename)}</td>
            <td class="num">${r.dot_product.toFixed(4)}</td>
            <td class="num">${r.doc_norm.toFixed(4)}</td>
            <td class="num">${r.query_norm.toFixed(4)}</td>
            <td class="num">${r.denominator.toFixed(4)}</td>
            <td class="num"><strong>${r.similarity.toFixed(6)}</strong></td>
            <td>${r.relevant ? `<span class="tag-ok">Relevan</span>` : `<span class="tag-neutral">0</span>`}</td>
          </tr>
        `
      )
      .join("");
  }

  function renderTermMatrix() {
    const res = state.lastVsmResult;
    if (!res) return;

    const onlyQuery = document.getElementById("chkOnlyQueryTerms").checked;
    const rows = onlyQuery ? res.term_matrix.filter((r) => r.in_query) : res.term_matrix;

    document.getElementById("matrixNote").textContent = res.matrix_truncated_docs
      ? `Menampilkan ${res.doc_headers.length} dokumen peringkat teratas dari ${res.document_count} dokumen`
      : `${res.doc_headers.length} dokumen`;

    const head = document.getElementById("matrixHead");
    const body = document.getElementById("matrixBody");

    head.innerHTML = `
      <tr>
        <th scope="col">Term (Kata Dasar)</th>
        <th scope="col" class="num">DF</th>
        ${res.weighting === "tfidf" ? `<th scope="col" class="num">IDF</th>` : ""}
        ${res.doc_headers.map((d) => `<th scope="col" class="num" title="${escapeHtml(d.filename)}">${d.doc_id}</th>`).join("")}
        <th scope="col" class="num">Query (Q)</th>
      </tr>
    `;

    if (!rows.length) {
      body.innerHTML = `<tr><td colspan="${res.doc_headers.length + 4}" class="state-cell">Tidak ada term query yang terbentuk. Hilangkan centang filter untuk melihat term koleksi.</td></tr>`;
      return;
    }

    body.innerHTML = rows
      .map((row) => {
        const docCells = res.doc_headers
          .map((d) => {
            const val = row.doc_weights[d.doc_id] || 0;
            return `<td class="num ${val > 0 ? "cell-nonzero" : ""}">${val}</td>`;
          })
          .join("");
        return `
          <tr class="${row.in_query ? "row-query-term" : ""}">
            <td>${escapeHtml(row.term)}</td>
            <td class="num">${row.df}</td>
            ${res.weighting === "tfidf" ? `<td class="num">${row.idf}</td>` : ""}
            ${docCells}
            <td class="num ${row.query_weight > 0 ? "cell-nonzero" : ""}">${row.query_weight}</td>
          </tr>
        `;
      })
      .join("");
  }

  // --- File Upload ---
  const uploadInput = document.getElementById("fileUploadInput");
  document.getElementById("btnUploadTrigger").addEventListener("click", () => uploadInput.click());

  uploadInput.addEventListener("change", async (evt) => {
    const files = evt.target.files;
    if (!files || !files.length) return;

    const formData = new FormData();
    formData.append("folder", state.folder);
    for (const f of files) {
      formData.append("file", f);
    }

    try {
      const res = await fetch("/api/upload", { method: "POST", body: formData });
      const data = await res.json();
      if (!data.ok) {
        showStatus(data.error, "error");
        return;
      }
      showStatus(`Berhasil mengunggah: ${data.saved.join(", ")}`, "ok");
      evt.target.value = "";
      await loadFolders();
      await loadFolder();
    } catch (err) {
      showStatus("Gagal mengunggah file: " + err.message, "error");
    }
  });

  // --- Wiring Controls ---
  document.getElementById("btnLoadFolder").addEventListener("click", loadFolder);
  document.getElementById("btnIndexFolder").addEventListener("click", indexActiveFolder);
  document.getElementById("filterFileInput").addEventListener("input", renderFileList);
  document.getElementById("btnGoPreprocess").addEventListener("click", () => switchTab("tab-preprocessing", true));
  document.getElementById("btnRunPrepDoc").addEventListener("click", () => {
    const fn = document.getElementById("prepDocSelect").value;
    if (fn) loadSingleDocument(fn);
  });
  document.getElementById("prepDocSelect").addEventListener("change", (e) => {
    if (e.target.value) loadSingleDocument(e.target.value);
  });
  document.getElementById("filterRootInput").addEventListener("input", renderRootWordsTable);
  document.getElementById("chkOnlyChanged").addEventListener("change", renderStemmingTable);
  document.getElementById("filterStemInput").addEventListener("input", renderStemmingTable);
  document.getElementById("stemTestForm").addEventListener("submit", runStemTest);
  document.getElementById("btnShowAllRoots").addEventListener("click", toggleAllRootsSummary);
  document.getElementById("btnCloseAllRoots").addEventListener("click", () => {
    document.getElementById("allRootsSection").classList.add("hidden");
    const btn = document.getElementById("btnShowAllRoots");
    btn.setAttribute("aria-expanded", "false");
    btn.focus();
  });
  document.getElementById("vsmSearchForm").addEventListener("submit", runSearchVSM);
  document.getElementById("weightingSelect").addEventListener("change", () => {
    if (document.getElementById("queryInput").value.trim()) runSearchVSM();
  });
  document.getElementById("chkOnlyQueryTerms").addEventListener("change", renderTermMatrix);
  document.getElementById("btnToggleAllRankings").addEventListener("click", () => {
    state.showAllRankings = !state.showAllRankings;
    renderRankingList();
  });

  document.querySelectorAll(".example-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("queryInput").value = btn.dataset.q;
      runSearchVSM();
    });
  });

  // Initial load
  loadFolders().then(() => loadFolder());
})();
