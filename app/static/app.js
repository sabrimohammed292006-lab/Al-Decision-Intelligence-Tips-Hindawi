const $ = (id) => document.getElementById(id);

const state = { currentId: null };


/* ==========================================
   GENERAL HELPERS
========================================== */

function toast(message) {
  const el = $("toast");
  if (!el) return;

  el.textContent = message;
  el.classList.add("show");

  setTimeout(() => el.classList.remove("show"), 3200);
}


async function api(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : JSON.stringify(data.detail || "حصل خطأ غير متوقع.")
    );
  }

  return data;
}


function escapeHtml(value) {
  if (value === null || value === undefined) return "";

  if (typeof value === "object") {
    value = JSON.stringify(value, null, 2);
  }

  return String(value).replace(/[&<>"']/g, c => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  }[c]));
}


// يحول أي قيمة إلى Array بأمان
function toArray(value) {
  if (Array.isArray(value)) return value;

  if (value === null || value === undefined || value === "") {
    return [];
  }

  if (typeof value === "string") {
    const text = value.trim();

    if (!text) return [];

    // محاولة قراءة JSON إذا كان النص JSON
    try {
      const parsed = JSON.parse(text);
      return Array.isArray(parsed) ? parsed : [parsed];
    } catch {
      return [text];
    }
  }

  return [value];
}


// استخراج نص من قيمة قد تكون String أو Object
function getText(value, fallback = "غير محدد") {
  if (value === null || value === undefined || value === "") {
    return fallback;
  }

  if (typeof value === "string" || typeof value === "number") {
    return String(value);
  }

  if (typeof value === "object") {
    return Object.entries(value)
      .map(([key, val]) => `${key}: ${getText(val, "")}`)
      .join(" | ");
  }

  return fallback;
}


// عرض القوائم بشكل آمن
function asList(value) {
  const items = toArray(value);

  if (!items.length) {
    return '<p class="muted">لم يذكر النموذج تفاصيل.</p>';
  }

  return `
    <ul>
      ${items.map(item => `
        <li>${escapeHtml(getText(item))}</li>
      `).join("")}
    </ul>
  `;
}


// عرض مقتطفات المعرفة
function renderEvidence(value) {
  const evidence = toArray(value);

  if (!evidence.length) {
    return '<p class="muted">لم يتم العثور على مقتطفات معرفة.</p>';
  }

  return evidence.map(item => `
    <div class="evidence">${escapeHtml(getText(item))}</div>
  `).join("<br>");
}


/* ==========================================
   NAVIGATION
========================================== */

function showView(view) {
  ["newView", "historyView", "resultView"].forEach(id => {
    const el = $(id);
    if (el) el.classList.toggle("hidden", id !== view);
  });

  if ($("newNav")) {
    $("newNav").classList.toggle("active", view === "newView");
  }

  if ($("historyNav")) {
    $("historyNav").classList.toggle("active", view === "historyView");
  }

  if (view === "newView") {
    $("pageTitle").textContent = "خلّي قرارك أوضح";
    $("pageSubtitle").textContent =
      "حلّل اختياراتك الأكاديمية والمهنية بطريقة منظمة.";
  }

  if (view === "historyView") {
    $("pageTitle").textContent = "سجل القرارات";
    $("pageSubtitle").textContent =
      "ارجع لتحليلاتك السابقة وقت ما تحتاج.";
    loadHistory();
  }

  if (view === "resultView") {
    $("pageTitle").textContent = "تحليل القرار";
    $("pageSubtitle").textContent =
      "راجع الإجابة أو تحليل القرار والمصادر.";
  }
}


$("newNav").onclick = () => showView("newView");
$("historyNav").onclick = () => showView("historyView");
$("backBtn").onclick = () => showView("historyView");
$("refreshHistory").onclick = loadHistory;


/* ==========================================
   ALTERNATIVES
========================================== */

$("addAlternative").onclick = () => {
  const count = document.querySelectorAll(".alternative").length;

  if (count >= 8) {
    return toast("الحد الأقصى 8 بدائل.");
  }

  const row = document.createElement("div");
  row.className = "alternative-row";

  row.innerHTML = `
    <input class="alternative" placeholder="بديل جديد" />
    <button type="button" class="remove" aria-label="حذف">×</button>
  `;

  $("alternatives").appendChild(row);
};


$("alternatives").addEventListener("click", e => {
  if (e.target.classList.contains("remove")) {
    if (document.querySelectorAll(".alternative").length <= 2) {
      return toast("لازم تسيب بديلين على الأقل.");
    }

    e.target.parentElement.remove();
  }
});


/* ==========================================
   CREATE DECISION
========================================== */

$("decisionForm").addEventListener("submit", async e => {
  e.preventDefault();

  const alternatives = [
    ...document.querySelectorAll(".alternative")
  ]
    .map(x => x.value.trim())
    .filter(Boolean);

  const criteria = $("criteria").value
    .split(/[،,]/)
    .map(x => x.trim())
    .filter(Boolean);

  const payload = {
    title: $("title").value.trim(),
    question: $("question").value.trim(),
    goals: $("goals").value.trim(),
    constraints: $("constraints").value.trim(),
    alternatives,
    criteria
  };

  const btn = $("createBtn");
  btn.disabled = true;
  btn.textContent = "جارٍ إنشاء القرار...";

  try {
    const decision = await api("/api/decisions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    state.currentId = decision.id;

    await renderDecision(decision.id, true);

  } catch (err) {
    toast(err.message);

  } finally {
    btn.disabled = false;
    btn.innerHTML = 'إنشاء القرار <span>←</span>';
  }
});


/* ==========================================
   LOAD DECISION
========================================== */

async function renderDecision(id, analyze = false) {
  showView("resultView");

  $("resultContent").innerHTML = `
    <div class="panel">
      <p class="muted">
        جارٍ تجهيز التحليل... قد يستغرق ذلك بعض الوقت.
      </p>
    </div>
  `;

  try {
    let decision = await api(`/api/decisions/${id}`);

    if (analyze && !decision.analysis) {
      $("resultContent").innerHTML = `
        <div class="panel">
          <p>الموديل بيحلل القرار وبيبحث في قاعدة المعرفة...</p>
          <p class="muted">قد يستغرق أول تشغيل وقتًا أطول.</p>
        </div>
      `;

      await api(`/api/decisions/${id}/analyze`, {
        method: "POST"
      });

      decision = await api(`/api/decisions/${id}`);
    }

    displayResult(decision);

  } catch (err) {
    $("resultContent").innerHTML = `
      <div class="panel">
        <h3>تعذر إكمال العملية</h3>
        <p class="muted">${escapeHtml(err.message)}</p>

        <button class="small-btn"
          onclick="renderDecision('${id}',true)">
          إعادة المحاولة
        </button>
      </div>
    `;
  }
}


/* ==========================================
   DISPLAY ALTERNATIVES
========================================== */

function renderAlternatives(value) {
  const items = toArray(value);

  if (!items.length) {
    return "<li>لا توجد تفاصيل متاحة.</li>";
  }

  return items.map(item => {
    if (typeof item !== "object" || item === null) {
      return `<li>${escapeHtml(getText(item))}</li>`;
    }

    const name =
      item.alternative ||
      item.name ||
      item.option ||
      "بديل";

    const advantages =
      item.advantages ||
      item.pros ||
      item.benefits;

    const disadvantages =
      item.disadvantages ||
      item.cons ||
      item.drawbacks;

    const fit =
      item.fit ||
      item.suitability ||
      item.compatibility;

    return `
      <li>
        <strong>${escapeHtml(getText(name))}</strong>

        <p>
          <strong>المزايا:</strong>
          ${escapeHtml(getText(advantages, "غير محدد"))}
        </p>

        <p>
          <strong>العيوب:</strong>
          ${escapeHtml(getText(disadvantages, "غير محدد"))}
        </p>

        <p>
          <strong>مدى التوافق:</strong>
          ${escapeHtml(getText(fit, "غير محدد"))}
        </p>
      </li>
    `;
  }).join("");
}


/* ==========================================
   DISPLAY CRITERIA
========================================== */

function renderCriteria(value) {
  const items = toArray(value);

  if (!items.length) {
    return "<li>لم تُذكر معايير.</li>";
  }

  return items.map(item => {
    if (typeof item !== "object" || item === null) {
      return `<li>${escapeHtml(getText(item))}</li>`;
    }

    const criterion =
      item.criterion ||
      item.name ||
      item.criteria ||
      "معيار";

    const comparison =
      item.comparison ||
      item.analysis ||
      item.description ||
      item.result ||
      "";

    return `
      <li>
        <strong>${escapeHtml(getText(criterion))}</strong>:
        ${escapeHtml(getText(comparison, "لا توجد تفاصيل."))}
      </li>
    `;
  }).join("");
}


/* ==========================================
   DISPLAY RESULT
   Knowledge Mode + Decision Mode
========================================== */

function displayResult(d) {
  const a = d.analysis;

  if (!a || typeof a !== "object") {
    $("resultContent").innerHTML = `
      <div class="panel">
        <h3>${escapeHtml(d.title)}</h3>
        <p>لم يتم تحليل القرار بعد.</p>

        <button class="small-btn"
          onclick="renderDecision('${d.id}',true)">
          ابدأ التحليل
        </button>
      </div>
    `;
    return;
  }


  /* KNOWLEDGE QUESTION MODE */

  if (a.analysis_type === "knowledge_question") {
    $("resultContent").innerHTML = `
      <div class="result-hero">
        <span class="tag">KNOWLEDGE ANSWER</span>
        <h2>${escapeHtml(d.title)}</h2>
        <p>${escapeHtml(d.question)}</p>
      </div>

      <div class="result-card recommendation">
        <h3>✦ الإجابة</h3>

        <p>${escapeHtml(
          a.decision_summary ||
          a.reasoning ||
          "لم يتم العثور على إجابة."
        )}</p>
      </div>

      <div class="result-card">
        <h3>المصادر والمعلومات المسترجعة</h3>
        ${renderEvidence(a._evidence_context)}
      </div>

      <p class="muted">
        الموديل:
        ${escapeHtml(a._model_name || "Ollama")}
      </p>
    `;

    return;
  }


  /* DECISION ANALYSIS MODE */

  const alternatives = renderAlternatives(
    a.alternatives_analysis
  );

  const criteria = renderCriteria(
    a.criteria_comparison
  );

  $("resultContent").innerHTML = `
    <div class="result-hero">
      <span class="tag">DECISION REPORT</span>

      <h2>${escapeHtml(d.title)}</h2>

      <p>${escapeHtml(
        a.decision_summary || d.question
      )}</p>
    </div>


    <div class="result-card recommendation">
      <h3>✦ البديل المقترح</h3>

      <p>
        <strong>
          ${escapeHtml(
            getText(
              a.recommended_option,
              "المعلومات غير كافية"
            )
          )}
        </strong>
      </p>

      <p>${escapeHtml(
        getText(a.reasoning, "")
      )}</p>
    </div>


    <div class="result-grid">

      <div class="result-card">
        <h3>مقارنة البدائل</h3>
        <ul>${alternatives}</ul>
      </div>


      <div class="result-card">
        <h3>معايير التقييم</h3>
        <ul>${criteria}</ul>
      </div>


      <div class="result-card">
        <h3>المخاطر والقيود</h3>
        ${asList(a.risks)}
      </div>


      <div class="result-card">
        <h3>معلومات ناقصة</h3>
        ${asList(a.missing_information)}
      </div>

    </div>


    <div class="result-card">
      <h3>خطة العمل المقترحة</h3>
      ${asList(a.action_plan)}
    </div>


    <div class="result-card">
      <h3>مقتطفات المعرفة المسترجعة</h3>
      ${renderEvidence(a._evidence_context)}
    </div>


    <p class="muted">
      الموديل:
      ${escapeHtml(a._model_name || "Ollama")}

      — راجع المعلومات بنفسك قبل اتخاذ قرار مهم.
    </p>
  `;
}


/* ==========================================
   HISTORY
========================================== */

async function loadHistory() {
  const list = $("historyList");

  list.innerHTML = `
    <div class="empty">جارٍ تحميل السجل...</div>
  `;

  try {
    const response = await api("/api/decisions");

    const items = Array.isArray(response)
      ? response
      : toArray(response.decisions);

    if (!items.length) {
      list.innerHTML = `
        <div class="empty">
          لسه مفيش قرارات محفوظة.
          ابدأ بإنشاء قرار جديد.
        </div>
      `;
      return;
    }

    list.innerHTML = items.map(d => `
      <div class="history-item">
        <div>
          <h4>${escapeHtml(d.title)}</h4>

          <p>
            ${escapeHtml(
              String(d.question || "").slice(0, 130)
            )}
            ${
              d.created_at
                ? " · " + new Date(d.created_at).toLocaleDateString("ar-EG")
                : ""
            }
          </p>
        </div>

        <div class="history-actions">

          <button class="small-btn"
            onclick="renderDecision('${d.id}',false)">
            فتح
          </button>

          <button class="small-btn danger"
            onclick="deleteItem('${d.id}')">
            حذف
          </button>

        </div>
      </div>
    `).join("");

  } catch (err) {
    list.innerHTML = `
      <div class="empty">${escapeHtml(err.message)}</div>
    `;
  }
}


async function deleteItem(id) {
  if (!confirm("متأكد إنك عايز تحذف القرار؟")) {
    return;
  }

  try {
    await api(`/api/decisions/${id}`, {
      method: "DELETE"
    });

    toast("تم حذف القرار.");
    loadHistory();

  } catch (err) {
    toast(err.message);
  }
}


/* ==========================================
   KNOWLEDGE FILE UPLOAD
========================================== */

$("knowledgeFile").addEventListener("change", async e => {
  const file = e.target.files[0];

  if (!file) return;

  $("uploadStatus").textContent =
    "جارٍ رفع الملف وفهرسته...";

  const form = new FormData();
  form.append("file", file);

  try {
    const result = await api("/api/knowledge/upload", {
      method: "POST",
      body: form
    });

    $("uploadStatus").textContent =
      `تمت إضافة ${result.filename} — عدد المقاطع: ${result.chunks_indexed}`;

    toast("تمت إضافة الملف لقاعدة المعرفة.");

  } catch (err) {
    $("uploadStatus").textContent = err.message;
  }

  e.target.value = "";
});


/* ==========================================
   OLLAMA CONNECTION
========================================== */

async function checkConnection() {
  try {
    const h = await api("/api/health");

    const ready =
      h.ollama &&
      h.ollama.ok &&
      h.ollama.model_available;

    $("connectionText").textContent = ready
      ? `Ollama متصل • ${h.ollama.model}`
      : (
          h.ollama && h.ollama.ok
            ? `الموديل غير مثبت: ${h.ollama.model}`
            : "Ollama غير متصل"
        );

    const indicator =
      $("connectionText").previousElementSibling;

    if (indicator) {
      indicator.style.background =
        ready ? "var(--accent2)" : "var(--danger)";
    }

  } catch {
    $("connectionText").textContent =
      "تعذر فحص الاتصال";
  }
}


checkConnection();

