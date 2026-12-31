/* Hayula Nabdh (هيولى نبض) — Mobile-First PWA & Widget Controller */

const I18N = {
  ar: {
    brand: 'هيولى نبض',
    subtitle: 'نبض · وكيلك الشخصي المحلي',
    tab_home: 'الرئيسية والودجات',
    tab_chat: 'المحادثة والصوت',
    tab_spaces: 'المساحات (Spaces)',
    tab_goals: 'الأهداف والموافقات',
    tab_control: 'الشبكة والتحكم',
    nav_home: 'نبض',
    nav_chat: 'محادثة',
    nav_spaces: 'مساحات',
    nav_goals: 'أهداف',
    nav_control: 'الشبكة',
    pinned_spaces: 'المساحات المثبتة',
    voice_btn: 'صوت',
    widgets_btn: 'الودجات',
    chat_title: 'تحدث مع هيولى نبض',
    chat_hint: 'اطلب ملخصاً، أنشئ مساحة (Space)، أضف هدفاً، أو افتح تذكرة هيولى',
    chat_placeholder: 'اكتب رسالتك أو صف مساحة ليبنيها نبض...',
    live_avatar: 'الأفاتار الصوتي',
    qp_space: 'اصنع مساحة تركيز',
    qp_goal: 'أضف هدفاً',
    qp_ticket: 'افتح تذكرة',
    qp_trip: 'مخطط رحلة',
    send: 'إرسال',
    spaces_heading: '✨ المساحات التفاعلية (Muse Spaces)',
    spaces_sub: 'صف أي متابع، ميزانية، مخطط رحلات أو لوحة أفكار وسيبنيها نبض فوراً',
    new_space: 'مساحة جديدة',
    sub_approvals: 'الموافقات والأفعال',
    sub_goals: 'خطط الأهداف',
    sub_tasks: 'المهام والتسليم (Handoff)',
    sub_screen: 'وعي الشاشة والأمان',
    pending_approvals: 'بوابة الموافقات الفورية',
    queue_action_title: 'تنفيذ أو جدولة إجراء (فحص الأمان + التصنيف الذكي)',
    action_kind: 'النوع',
    action_target: 'الهدف (اختياري)',
    action_desc: 'الوصف',
    run_or_queue: 'تشغيل / طلب موافقة',
    goals_title: '🎯 الأهداف الاستباقية وخطط العمل',
    new_goal: 'هدف جديد',
    browser_task_title: '🌐 مهام الخلفية وبروتوكول التسليم (Take Over / Hand Back)',
    queue_task: 'إضافة مهمة',
    screen_title: '👁️ وعي الشاشة المحلي (VLM)',
    see_screen: 'تحليل الشاشة',
    safety_title: '🛡️ ماسح البيانات الحساسة',
    scan_btn: 'فحص وإخفاء',
    network_title: '🕸️ شبكة وكلاء هيولى (Hayula Agent Network)',
    network_sub: 'تكامل حي مع Hayula Stack و Hayula Ticket ووكلاء الأصدقاء الموثوقين',
    add_peer: 'ربط وكيل',
    tickets_title: '📋 تذاكر أقسام هيولى (Hayula Tickets :9042)',
    new_ticket: 'تذكرة جديدة',
    connectors_title: '🔌 التطبيقات المربوطة وصلاحياتها',
    connectors_sub: 'تحكم في كل تطبيق: قراءة فقط، استئذان، أو تلقائي — مع إلغاء الربط بضغطة واحدة',
    link_app: 'ربط تطبيق',
    persona_title: '🐉 تخصيص وكيلك (الاسم، الشخصية، الصوت)',
    agent_name_ar: 'اسم الوكيل بالعربية',
    agent_name_en: 'اسم الوكيل بالإنجليزية',
    persona_mode: 'نمط الشخصية',
    default_model: 'النموذج المحلي الافتراضي',
    tone_lbl: 'تعليمات الأسلوب والصوت',
    save_profile: 'حفظ التخصيص',
    voice_dialog_title: '🎙️ الأفاتار الصوتي الحي — هيولى نبض',
    voice_prompt_hint: 'اضغط على الدائرة للتحدث مع نبض، أو جرّب أحد الأوامر السريعة بالأسفل',
    gen_brief: 'ملخص اليوم',
    customize_widgets_title: '⊞ تخصيص ودجات الشاشة الرئيسية',
    customize_widgets_hint: 'فعّل أو أخفِ الودجات، رتّبها، واختر الحجم لتناسب جوالك',
    build_space_title: '✨ بناء مساحة جديدة (Space)',
    space_prompt_lbl: 'صف المساحة التي تريدها',
    build_now: 'بناء الآن',
    new_goal_title: '🎯 هدف استباقي جديد',
    goal_title_lbl: 'الهدف',
    goal_cadence_lbl: 'التكرار',
    new_ticket_title: '📋 فتح تذكرة هيولى',
    link_app_title: '🔌 ربط تطبيق جديد',
    add_peer_title: '🕸️ ربط وكيل صديق أو عقدة A2A',
    cancel: 'إلغاء',
    save: 'حفظ',
    create: 'إنشاء',
    models_lbl: 'نماذج محلية',
    approvals_lbl: 'موافقات معلقة',
    goals_lbl: 'أهداف نشطة',
    spaces_lbl: 'مساحات',
    approve: 'موافقة ✓',
    reject: 'رفض ✕',
    no_approvals: 'كل شيء منجز — لا توجد موافقات معلقة 🎉',
    midday_btn: 'فحص منتصف اليوم',
    watch_btn: 'تشغيل المراقبات',
    greeting: 'أهلاً بك! أنا',
    hero_ready: 'أعمل في الخلفية على جهازك — بدون سحابة وبموافقتك دائماً.',
    take_over: 'استلام التحكم',
    hand_back: 'إعادة للوكيل',
    revoke: 'إلغاء الربط',
    pin: 'تثبيت',
    unpin: 'إلغاء التثبيت',
    open: 'فتح',
  },
  en: {
    brand: 'Hayula Nabdh',
    subtitle: 'Pulse · Local Personal AI Agent',
    tab_home: 'Home & Widgets',
    tab_chat: 'Chat & Voice',
    tab_spaces: 'Spaces',
    tab_goals: 'Goals & Approvals',
    tab_control: 'Network & Control',
    nav_home: 'Pulse',
    nav_chat: 'Chat',
    nav_spaces: 'Spaces',
    nav_goals: 'Goals',
    nav_control: 'Network',
    pinned_spaces: 'Pinned Spaces',
    voice_btn: 'Voice',
    widgets_btn: 'Widgets',
    chat_title: 'Talk to Hayula Nabdh',
    chat_hint: 'Ask for a brief, build an interactive Space, track a goal, or open a Hayula ticket',
    chat_placeholder: 'Message Nabdh or describe a Space to build...',
    live_avatar: 'Live Voice Avatar',
    qp_space: 'Build Focus Space',
    qp_goal: 'Add Goal',
    qp_ticket: 'Open Ticket',
    qp_trip: 'Trip Planner',
    send: 'Send',
    spaces_heading: '✨ Interactive Spaces (Muse Builder)',
    spaces_sub: 'Describe any tracker, budget, planner or mood board and Nabdh builds it instantly',
    new_space: 'New Space',
    sub_approvals: 'Approvals & Actions',
    sub_goals: 'Goal Plans',
    sub_tasks: 'Tasks & Handoff',
    sub_screen: 'Screen & Safety',
    pending_approvals: 'One-Tap Approval Gate',
    queue_action_title: 'Run or Queue Action (Safety Guard + AI Classifier)',
    action_kind: 'Kind',
    action_target: 'Target (optional)',
    action_desc: 'Description',
    run_or_queue: 'Execute / Request Approval',
    goals_title: '🎯 Proactive Goals & Action Plans',
    new_goal: 'New Goal',
    browser_task_title: '🌐 Background Tasks & Handoff Protocol',
    queue_task: 'Queue Task',
    screen_title: '👁️ Local Screen Awareness (VLM)',
    see_screen: 'Analyze Screen',
    safety_title: '🛡️ Sensitive-Data Guard',
    scan_btn: 'Scan & Redact',
    network_title: '🕸️ Hayula Agent Network',
    network_sub: 'Live bridge to Hayula Stack, Hayula Ticket & trusted peer agents',
    add_peer: 'Connect Peer',
    tickets_title: '📋 Hayula Department Tickets (:9042)',
    new_ticket: 'New Ticket',
    connectors_title: '🔌 Connected Apps & Permissions',
    connectors_sub: 'Control each app: Read Only, Ask, or Auto — with one-tap revoke',
    link_app: 'Link App',
    persona_title: '🐉 Personalize Your Agent (Name, Tone, Voice)',
    agent_name_ar: 'Agent Name (Arabic)',
    agent_name_en: 'Agent Name (English)',
    persona_mode: 'Persona Style',
    default_model: 'Default Local Model',
    tone_lbl: 'Tone & Communication Style',
    save_profile: 'Save Personalization',
    voice_dialog_title: '🎙️ Live Voice Avatar — Hayula Nabdh',
    voice_prompt_hint: 'Tap the orb to talk with Nabdh, or use a quick voice command below',
    gen_brief: 'Morning Brief',
    customize_widgets_title: '⊞ Customize Home Widgets',
    customize_widgets_hint: 'Toggle, reorder, and resize widgets to shape your mobile home screen',
    build_space_title: '✨ Build a New Space',
    space_prompt_lbl: 'Describe what you want Nabdh to build',
    build_now: 'Build Space',
    new_goal_title: '🎯 New Proactive Goal',
    goal_title_lbl: 'Goal',
    goal_cadence_lbl: 'Cadence',
    new_ticket_title: '📋 Open Hayula Ticket',
    link_app_title: '🔌 Link a Connector',
    add_peer_title: '🕸️ Connect Peer Agent / A2A Node',
    cancel: 'Cancel',
    save: 'Save',
    create: 'Create',
    models_lbl: 'Local Models',
    approvals_lbl: 'Pending Approvals',
    goals_lbl: 'Active Goals',
    spaces_lbl: 'Spaces',
    approve: 'Approve ✓',
    reject: 'Reject ✕',
    no_approvals: 'All clear — no pending approvals 🎉',
    midday_btn: 'Midday Pulse',
    watch_btn: 'Run Watchers',
    greeting: 'Welcome back! I am',
    hero_ready: 'Running locally on your hardware — zero cloud, always asking before acting.',
    take_over: 'Take Over',
    hand_back: 'Hand Back',
    revoke: 'Revoke',
    pin: 'Pin',
    unpin: 'Unpin',
    open: 'Open',
  },
};

let state = {
  lang: localStorage.getItem('nabdh_lang') || 'ar',
  data: null,
  activeSpaceSlug: null,
  chatHistory: [],
  voiceState: 'idle',
  recognition: null,
  draftWidgets: [],
};

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
}

function esc(s) {
  const d = document.createElement('div');
  d.textContent = s == null ? '' : String(s);
  return d.innerHTML;
}

function toast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(window._toastT);
  window._toastT = setTimeout(() => el.classList.remove('show'), 2800);
}

function getApiKey() {
  return localStorage.getItem('nabdh_api_key') || '';
}

function saveApiKey() {
  const v = document.getElementById('auth-key-input').value.trim();
  if (!v) return;
  localStorage.setItem('nabdh_api_key', v);
  document.getElementById('dlg-auth').close();
  refreshAll();
}

async function api(path, opts = {}) {
  const headers = Object.assign({ 'X-API-Key': getApiKey() }, opts.headers || {});
  if (opts.body && !headers['Content-Type']) headers['Content-Type'] = 'application/json';
  const r = await fetch(path, { ...opts, headers });
  if (r.status === 401) {
    document.getElementById('dlg-auth').showModal();
    throw new Error('unauthorized');
  }
  const dot = document.getElementById('conn-dot');
  if (dot) dot.classList.remove('offline');
  return r.json();
}

/* ── Modern Web Guidance: Safari fallback for <dialog closedby="any"> ── */
function initDialogLightDismissFallback() {
  if ('closedBy' in HTMLDialogElement.prototype) return;
  const outside = (e, dlg) => {
    const r = dlg.getBoundingClientRect();
    return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
  };
  document.querySelectorAll('dialog[closedby="any"]').forEach((dlg) => {
    let pressedOut = false;
    dlg.addEventListener('pointerdown', (e) => { pressedOut = outside(e, dlg); });
    dlg.addEventListener('pointerup', (e) => { if (pressedOut && outside(e, dlg)) dlg.close(); });
  });
}

/* ── Language & RTL/LTR Switching ── */
function applyLanguage(lang, persist = false) {
  state.lang = lang === 'en' ? 'en' : 'ar';
  localStorage.setItem('nabdh_lang', state.lang);
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
  document.getElementById('btn-toggle-lang').textContent = state.lang === 'ar' ? 'EN' : 'عربي';
  document.getElementById('top-brand-title').textContent = t('brand');
  document.getElementById('rail-brand-title').textContent = t('brand');

  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const k = el.getAttribute('data-i18n');
    el.textContent = t(k);
  });
  document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
    el.placeholder = t(el.getAttribute('data-i18n-placeholder'));
  });

  if (state.data) renderAll();
  if (persist) {
    api('/api/profile', { method: 'POST', body: JSON.stringify({ language: state.lang }) }).catch(() => {});
  }
}

/* ── Navigation ── */
function switchTab(tabId) {
  document.querySelectorAll('.view').forEach((v) => v.classList.remove('active'));
  const target = document.getElementById('view-' + tabId);
  if (target) target.classList.add('active');
  document.querySelectorAll('[data-tab]').forEach((b) => {
    b.classList.toggle('active', b.getAttribute('data-tab') === tabId);
  });
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function switchSubtab(subId, btn) {
  document.querySelectorAll('.subview').forEach((v) => { v.style.display = 'none'; });
  document.getElementById(subId).style.display = 'block';
  btn.parentElement.querySelectorAll('.pill-btn').forEach((b) => b.classList.remove('accent'));
  btn.classList.add('accent');
}

/* ── Bootstrap & Render All ── */
async function refreshAll() {
  try {
    const authStatus = await fetch('/api/auth/status').then((r) => r.json());
    if (authStatus.enabled && !getApiKey()) {
      document.getElementById('dlg-auth').showModal();
      return;
    }
    const data = await api('/api/bootstrap');
    state.data = data;
    renderAll();
  } catch (e) {
    const dot = document.getElementById('conn-dot');
    if (dot) dot.classList.add('offline');
  }
}

function renderAll() {
  if (!state.data) return;
  const { status, pending, spaces, goals, tasks, network, tickets, connectors, profile } = state.data;

  // Pending badges
  const nPend = pending.length;
  ['rail-pending-badge', 'mob-pending-badge'].forEach((id) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.style.display = nPend > 0 ? 'inline-block' : 'none';
    el.textContent = nPend;
  });

  renderHomeWidgets();
  renderRailSpaces(spaces);
  renderSpacesView(spaces);
  renderApprovalsView(pending);
  renderGoalsView(goals);
  renderTasksView(tasks);
  renderControlView(network, tickets, connectors, profile);
}

/* ── Home Customizable Widget Grid ── */
function renderHomeWidgets() {
  const grid = document.getElementById('home-widget-grid');
  const { profile, status, pending, goals, spaces, network, tickets, activity } = state.data;
  const widgets = (profile.widgets || []).filter((w) => w.enabled);

  const builders = {
    pulse_hero: () => {
      const agentName = state.lang === 'ar' ? (profile.agent_name_ar || 'نبض') : (profile.agent_name || 'Nabdh');
      return `
        <article class="widget hero-widget ${wSize('pulse_hero')}">
          <div class="hero-row">
            <button type="button" class="avatar-orb" onclick="openVoiceDialog()" aria-label="Open Voice Avatar">
              <img src="/static/icons/nabdh-icon.svg" alt="" style="width:42px;height:42px" aria-hidden="true">
            </button>
            <div class="hero-copy">
              <div class="hero-greeting">${esc(t('greeting'))} ${esc(agentName)} 🐉</div>
              <p class="hero-sub">${esc(t('hero_ready'))}</p>
              <div class="quick-pills">
                <button type="button" class="pill-btn accent" onclick="openVoiceDialog()">🎙️ ${esc(t('voice_btn'))}</button>
                <button type="button" class="pill-btn" onclick="triggerBrief()">☀️ ${esc(t('gen_brief'))}</button>
                <button type="button" class="pill-btn" onclick="openSpaceBuilder()">✨ ${esc(t('new_space'))}</button>
                <button type="button" class="pill-btn" onclick="triggerMidday()">⚡ ${esc(t('midday_btn'))}</button>
              </div>
            </div>
          </div>
          <div class="stat-strip">
            <div class="mini-stat"><div class="val">${status.ollama?.ok ? status.ollama.count : '0'}</div><div class="lbl">${esc(t('models_lbl'))}</div></div>
            <div class="mini-stat"><div class="val" style="color:${pending.length ? 'var(--amber)' : 'var(--mint)'}">${pending.length}</div><div class="lbl">${esc(t('approvals_lbl'))}</div></div>
            <div class="mini-stat"><div class="val">${status.goals_active ?? 0}</div><div class="lbl">${esc(t('goals_lbl'))}</div></div>
            <div class="mini-stat"><div class="val">${spaces.length}</div><div class="lbl">${esc(t('spaces_lbl'))}</div></div>
          </div>
        </article>`;
    },
    brief: () => {
      const briefText = status.last_brief_text || (state.lang === 'ar'
        ? 'اضغط «ملخص اليوم» ليجمع نبض تحديثات المراقبات ويلخصها محلياً.'
        : 'Tap "Morning Brief" to summarize watchers and connectors locally.');
      return `
        <article class="widget ${wSize('brief')}">
          <div class="widget-head">
            <div class="widget-title">☀️ <span>${esc(widgetLabel('brief'))}</span></div>
            <div class="row-actions">
              <button type="button" class="btn sm" onclick="triggerWatch()">👁️ ${esc(t('watch_btn'))}</button>
              <button type="button" class="btn primary sm" onclick="triggerBrief()">↻ ${esc(t('gen_brief'))}</button>
            </div>
          </div>
          <pre class="brief-box" id="home-brief-box">${esc(briefText)}</pre>
        </article>`;
    },
    approvals: () => {
      const top = pending.slice(0, 3);
      const body = top.length
        ? top.map((a) => `
            <div class="item-row warn">
              <div class="row-between"><strong>${esc(a.kind)}</strong><span class="muted">${esc(a.id)}</span></div>
              <div style="font-size:0.84rem">${esc(a.description)}</div>
              <div class="row-actions">
                <button type="button" class="btn approve sm" onclick="resolvePending('${esc(a.id)}', true)">${esc(t('approve'))}</button>
                <button type="button" class="btn reject sm" onclick="resolvePending('${esc(a.id)}', false)">${esc(t('reject'))}</button>
              </div>
            </div>`).join('')
        : `<div class="empty">${esc(t('no_approvals'))}</div>`;
      return `
        <article class="widget ${wSize('approvals')}">
          <div class="widget-head">
            <div class="widget-title">🛡️ <span>${esc(widgetLabel('approvals'))}</span></div>
            <span class="widget-badge ${pending.length ? 'warn' : ''}">${pending.length}</span>
          </div>
          <div class="stack-list">${body}</div>
        </article>`;
    },
    goals: () => {
      const active = goals.filter((g) => g.status !== 'completed');
      const avg = goals.length ? Math.round(goals.reduce((s, g) => s + (g.progress || 0), 0) / goals.length) : 0;
      const circ = 2 * Math.PI * 24;
      const offset = circ - (avg / 100) * circ;
      const list = active.slice(0, 2).map((g) => `
        <div class="item-row info">
          <div class="row-between"><strong style="font-size:0.84rem">${esc(state.lang === 'ar' ? (g.title_ar || g.title) : g.title)}</strong><span class="widget-badge">${g.progress}%</span></div>
          <div class="progress-bar"><div class="progress-fill" style="width:${g.progress}%"></div></div>
        </div>`).join('');
      return `
        <article class="widget ${wSize('goals')}">
          <div class="widget-head">
            <div class="widget-title">🎯 <span>${esc(widgetLabel('goals'))}</span></div>
            <button type="button" class="btn sm" onclick="openGoalDialog()">+</button>
          </div>
          <div class="goal-ring-row" style="margin-bottom:10px">
            <svg class="ring-svg" viewBox="0 0 60 60" aria-hidden="true">
              <defs><linearGradient id="ringGrad" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#EF4444"/><stop offset="50%" stop-color="#F97316"/><stop offset="100%" stop-color="#FACC15"/></linearGradient></defs>
              <circle class="ring-bg" cx="30" cy="30" r="24"/>
              <circle class="ring-fg" cx="30" cy="30" r="24" stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"/>
            </svg>
            <div>
              <div style="font-size:1.25rem;font-weight:800">${avg}%</div>
              <div class="muted">${active.length} ${esc(t('goals_lbl'))}</div>
            </div>
          </div>
          <div class="stack-list">${list || '<div class="empty">—</div>'}</div>
        </article>`;
    },
    spaces: () => {
      const pinned = spaces.filter((s) => s.pinned);
      const tiles = pinned.map((sp) => spaceTileHtml(sp)).join('');
      return `
        <article class="widget ${wSize('spaces')}">
          <div class="widget-head">
            <div class="widget-title">✨ <span>${esc(widgetLabel('spaces'))}</span></div>
            <button type="button" class="btn primary sm" onclick="openSpaceBuilder()">+ ${esc(t('new_space'))}</button>
          </div>
          <div class="spaces-shelf">${tiles || '<div class="empty">No pinned Spaces yet.</div>'}</div>
        </article>`;
    },
    network: () => {
      const stack = network.stack || [];
      const onlineCnt = stack.filter((n) => n.online).length;
      const cards = stack.map((n) => `
        <div class="node-card ${n.online ? 'online' : ''}">
          <div class="node-top">
            <span class="node-name">${esc(state.lang === 'ar' ? n.name_ar : n.name)}</span>
            <span class="pulse-dot ${n.online ? '' : 'offline'}"></span>
          </div>
          <div class="node-port">:${n.port} · ${esc(n.badge)}</div>
        </div>`).join('');
      return `
        <article class="widget ${wSize('network')}">
          <div class="widget-head">
            <div class="widget-title">🕸️ <span>${esc(widgetLabel('network'))}</span></div>
            <span class="widget-badge">${onlineCnt}/${stack.length}</span>
          </div>
          <div class="node-grid">${cards}</div>
        </article>`;
    },
    tickets: () => {
      const list = (tickets.tickets || []).slice(0, 3);
      const rows = list.map((tk) => `
        <div class="item-row ${tk.severity === 'critical' ? 'urgent' : tk.severity === 'high' ? 'warn' : 'info'}">
          <div class="row-between"><strong>${esc(tk.title)}</strong><span class="widget-badge violet">${esc(tk.status)}</span></div>
          <div class="muted">${esc(tk.author || tk.user)} · ${esc(tk.id)}</div>
        </div>`).join('');
      return `
        <article class="widget ${wSize('tickets')}">
          <div class="widget-head">
            <div class="widget-title">📋 <span>${esc(widgetLabel('tickets'))}</span></div>
            <button type="button" class="btn sm" onclick="openTicketDialog()">+</button>
          </div>
          <div class="stack-list">${rows || '<div class="empty">No tickets</div>'}</div>
        </article>`;
    },
    activity: () => {
      const rows = (activity || []).slice(0, 5).map((ev) => `
        <div class="item-row ${ev.status === 'danger' ? 'urgent' : ev.status === 'warn' ? 'warn' : 'ok'}">
          <div class="row-between"><strong>${esc(ev.title)}</strong><span class="muted">${esc((ev.ts || '').slice(11, 16))}</span></div>
          ${ev.detail ? `<div class="muted">${esc(ev.detail)}</div>` : ''}
        </div>`).join('');
      return `
        <article class="widget ${wSize('activity')}">
          <div class="widget-head">
            <div class="widget-title">📡 <span>${esc(widgetLabel('activity'))}</span></div>
            <span class="widget-badge">${(activity || []).length}</span>
          </div>
          <div class="stack-list">${rows || `<div class="empty">${state.lang === 'ar' ? 'سيظهر سجل النشاط المباشر هنا أثناء عمل نبض.' : 'Activity will appear here as Nabdh works.'}</div>`}</div>
        </article>`;
    },
  };

  function wSize(id) {
    const w = (profile.widgets || []).find((x) => x.id === id);
    return w && w.size === 'half' ? 'half' : 'wide';
  }
  function widgetLabel(id) {
    const w = (profile.widgets || []).find((x) => x.id === id);
    if (!w) return id;
    return state.lang === 'ar' ? (w.title_ar || w.title) : w.title;
  }

  grid.innerHTML = widgets.map((w) => (builders[w.id] ? builders[w.id]() : '')).join('');
}

function spaceIcon(icon) {
  const map = { flame: '🔥', wallet: '💳', rocket: '🚀', compass: '🧭', tag: '🏷️', palette: '🎨', sparkles: '✨' };
  return map[icon] || '✨';
}

function spaceTileHtml(sp) {
  const title = state.lang === 'ar' ? (sp.title_ar || sp.title) : sp.title;
  const pct = sp.stats ? sp.stats.progress : 0;
  const sub = sp.kind === 'budget' && sp.stats
    ? `${sp.stats.spent} ${sp.currency || 'USD'}`
    : `${sp.stats?.done || 0}/${sp.stats?.total || 0}`;
  return `
    <button type="button" class="space-tile" onclick="openSpaceDetail('${esc(sp.slug)}')" style="border-top:2px solid ${esc(sp.accent || '#F97316')}">
      <div class="sp-top">
        <span style="font-size:1.25rem">${spaceIcon(sp.icon)}</span>
        <span class="sp-kind">${esc(sp.kind)}</span>
      </div>
      <div class="sp-title">${esc(title)}</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${pct}%"></div></div>
      <div class="row-between muted"><span>${esc(sub)}</span><span>${pct}%</span></div>
    </button>`;
}

function renderRailSpaces(spaces) {
  const el = document.getElementById('rail-spaces');
  if (!el) return;
  el.innerHTML = spaces.filter((s) => s.pinned).map((sp) => `
    <button type="button" class="rail-btn" onclick="openSpaceDetail('${esc(sp.slug)}')">
      <span>${spaceIcon(sp.icon)}</span>
      <span>${esc(state.lang === 'ar' ? (sp.title_ar || sp.title) : sp.title)}</span>
    </button>`).join('');
}

/* ── Spaces View ── */
function renderSpacesView(spaces) {
  const grid = document.getElementById('spaces-grid');
  grid.innerHTML = spaces.map((sp) => spaceTileHtml(sp)).join('');

  if (state.activeSpaceSlug) {
    const sp = spaces.find((s) => s.slug === state.activeSpaceSlug);
    if (sp) renderSpaceDetailCard(sp);
  } else if (spaces.length) {
    renderSpaceDetailCard(spaces[0]);
  }
}

function openSpaceDetail(slug) {
  state.activeSpaceSlug = slug;
  switchTab('spaces');
  const sp = (state.data?.spaces || []).find((s) => s.slug === slug);
  if (sp) renderSpaceDetailCard(sp);
}

function renderSpaceDetailCard(sp) {
  const card = document.getElementById('space-detail-card');
  card.style.display = 'block';
  const title = state.lang === 'ar' ? (sp.title_ar || sp.title) : sp.title;
  const desc = state.lang === 'ar' ? (sp.description_ar || sp.description) : sp.description;

  const itemsHtml = (sp.items || []).map((it) => `
    <div class="check-item ${it.done ? 'done' : ''}">
      <input type="checkbox" ${it.done ? 'checked' : ''} onchange="toggleSpaceItem('${esc(sp.slug)}', '${esc(it.id)}')" aria-label="${esc(it.text)}">
      <span class="ci-text">${esc(it.text)}</span>
      ${it.amount != null ? `<span class="widget-badge">${esc(it.amount)}</span>` : ''}
      ${it.meta ? `<span class="ci-meta">${esc(it.meta)}</span>` : ''}
      <button type="button" class="btn sm" onclick="removeSpaceItem('${esc(sp.slug)}', '${esc(it.id)}')" aria-label="Remove">✕</button>
    </div>`).join('');

  card.innerHTML = `
    <div class="row-between" style="margin-bottom:10px">
      <div>
        <h3 style="font-size:1.08rem">${spaceIcon(sp.icon)} ${esc(title)}</h3>
        <div class="muted">${esc(desc)}</div>
      </div>
      <div class="row-actions">
        <button type="button" class="btn sm" onclick="toggleSpacePin('${esc(sp.slug)}')">${sp.pinned ? '📌 ' + esc(t('unpin')) : '📌 ' + esc(t('pin'))}</button>
        <button type="button" class="btn reject sm" onclick="deleteSpace('${esc(sp.slug)}')">🗑️</button>
      </div>
    </div>
    <div class="progress-bar" style="margin-bottom:12px"><div class="progress-fill" style="width:${sp.stats?.progress || 0}%"></div></div>
    <div class="stack-list" style="margin-bottom:12px">${itemsHtml || '<div class="empty">Empty Space — add an item below</div>'}</div>
    <div class="row-actions">
      <input id="new-space-item-text" placeholder="Add item..." style="flex:1;min-inline-size:180px">
      ${sp.kind === 'budget' ? '<input id="new-space-item-amt" type="number" placeholder="$" style="width:95px">' : ''}
      <button type="button" class="btn primary sm" onclick="addSpaceItem('${esc(sp.slug)}')">+</button>
    </div>`;
}

/* ── Approvals, Goals & Tasks Views ── */
function renderApprovalsView(pending) {
  const el = document.getElementById('approvals-list');
  el.innerHTML = pending.length
    ? pending.map((a) => `
        <div class="item-row warn">
          <div class="row-between"><strong>${esc(a.kind)}</strong><span class="muted">${esc(a.id)}</span></div>
          <div>${esc(a.description)}</div>
          ${a.target ? `<div class="muted">→ ${esc(a.target)}</div>` : ''}
          <div class="row-actions">
            <button type="button" class="btn approve sm" onclick="resolvePending('${esc(a.id)}', true)">${esc(t('approve'))}</button>
            <button type="button" class="btn reject sm" onclick="resolvePending('${esc(a.id)}', false)">${esc(t('reject'))}</button>
          </div>
        </div>`).join('')
    : `<div class="empty">${esc(t('no_approvals'))}</div>`;
}

function renderGoalsView(goals) {
  const el = document.getElementById('goals-list');
  el.innerHTML = goals.map((g) => `
    <div class="item-row info">
      <div class="row-between">
        <strong>${esc(state.lang === 'ar' ? (g.title_ar || g.title) : g.title)}</strong>
        <div class="row-actions">
          <span class="widget-badge">${esc(g.cadence)}</span>
          <span class="widget-badge violet">${g.progress}%</span>
        </div>
      </div>
      <div class="progress-bar"><div class="progress-fill" style="width:${g.progress}%"></div></div>
      <div class="stack-list" style="margin-top:6px">
        ${(g.steps || []).map((s) => `
          <div class="check-item ${s.done ? 'done' : ''}">
            <input type="checkbox" ${s.done ? 'checked' : ''} onchange="toggleGoalStep('${esc(g.id)}', '${esc(s.id)}')" aria-label="${esc(s.title)}">
            <span class="ci-text">${esc(s.title)}</span>
            ${s.requires_approval ? '<span class="widget-badge warn">Gate</span>' : ''}
          </div>`).join('')}
      </div>
    </div>`).join('') || '<div class="empty">No goals yet.</div>';
}

function renderTasksView(tasks) {
  const el = document.getElementById('tasks-list');
  el.innerHTML = tasks.map((tk) => `
    <div class="item-row ${tk.status === 'user_control' ? 'warn' : 'info'}">
      <div class="row-between">
        <strong>${esc(tk.goal)}</strong>
        <span class="widget-badge">${esc(tk.status)}</span>
      </div>
      <div class="muted">${esc(tk.id)}</div>
      <div class="row-actions">
        ${tk.status === 'user_control'
          ? `<button type="button" class="btn approve sm" onclick="handbackTask('${esc(tk.id)}')">🔄 ${esc(t('hand_back'))}</button>`
          : `<button type="button" class="btn sm" onclick="handoffTask('${esc(tk.id)}')">🤝 ${esc(t('take_over'))}</button>`}
      </div>
    </div>`).join('') || '<div class="empty">No background tasks queued yet.</div>';
}

/* ── Control, Network, Tickets, Connectors, Persona ── */
function renderControlView(network, tickets, connectors, profile) {
  document.getElementById('network-nodes-full').innerHTML = (network.stack || []).map((n) => `
    <div class="node-card ${n.online ? 'online' : ''}">
      <div class="node-top">
        <span class="node-name">${esc(state.lang === 'ar' ? n.name_ar : n.name)}</span>
        <span class="pulse-dot ${n.online ? '' : 'offline'}"></span>
      </div>
      <div class="node-port">:${n.port} · ${esc(n.badge)}</div>
      <div class="muted" style="font-size:0.74rem;margin-top:4px">${esc(n.role)}</div>
    </div>`).join('');

  document.getElementById('network-peers-list').innerHTML = (network.peers || []).map((p) => `
    <div class="item-row ok">
      <div class="row-between">
        <div><strong>🤝 ${esc(p.name)}</strong> <span class="muted">${esc(p.url)}</span></div>
        <button type="button" class="btn reject sm" onclick="deletePeer('${esc(p.id)}')">✕</button>
      </div>
      <div class="muted">${esc(p.role)}</div>
    </div>`).join('');

  document.getElementById('tickets-list-full').innerHTML = (tickets.tickets || []).map((tk) => `
    <div class="item-row ${tk.severity === 'critical' ? 'urgent' : tk.severity === 'high' ? 'warn' : 'info'}">
      <div class="row-between">
        <div><strong>${esc(tk.title)}</strong> <span class="muted">${esc(tk.author || tk.user)}</span></div>
        <select style="width:auto;padding:4px 8px;font-size:0.78rem" onchange="changeTicketStatus('${esc(tk.id)}', this.value)" aria-label="Ticket status">
          <option value="open" ${tk.status === 'open' ? 'selected' : ''}>🟡 open</option>
          <option value="in_progress" ${tk.status === 'in_progress' ? 'selected' : ''}>🔵 in_progress</option>
          <option value="closed" ${tk.status === 'closed' ? 'selected' : ''}>✅ closed</option>
        </select>
      </div>
      ${tk.desc ? `<div class="muted">${esc(tk.desc)}</div>` : ''}
    </div>`).join('');

  document.getElementById('connectors-list-full').innerHTML = (connectors || []).map((c) => `
    <div class="item-row ${c.connected ? 'ok' : ''}">
      <div class="row-between">
        <div>
          <strong>${esc(state.lang === 'ar' ? c.label_ar : c.label)}</strong>
          <span class="widget-badge ${c.connected ? '' : 'warn'}" style="margin-inline-start:6px">${c.connected ? 'ON' : 'OFF'}</span>
          <div class="muted">${esc(c.desc)}</div>
        </div>
        <div class="row-actions">
          <select style="width:auto;padding:5px 8px;font-size:0.78rem" onchange="setConnectorMode('${esc(c.name)}', this.value)" aria-label="Permission mode for ${esc(c.name)}">
            <option value="read_only" ${c.mode === 'read_only' ? 'selected' : ''}>Read Only</option>
            <option value="ask" ${c.mode === 'ask' ? 'selected' : ''}>Ask</option>
            <option value="auto" ${c.mode === 'auto' ? 'selected' : ''}>Auto</option>
          </select>
          ${c.has_token ? `<button type="button" class="btn reject sm" onclick="revokeConnector('${esc(c.name)}')">${esc(t('revoke'))}</button>` : ''}
        </div>
      </div>
    </div>`).join('');

  // Fill profile fields
  document.getElementById('prof-name-ar').value = profile.agent_name_ar || 'نبض';
  document.getElementById('prof-name-en').value = profile.agent_name || 'Nabdh';
  document.getElementById('prof-persona').value = profile.persona || 'proactive';
  document.getElementById('prof-model').value = profile.default_model || 'qwen4:35b-a3b';
  document.getElementById('prof-tone').value = profile.tone || '';
}

/* ── API Actions & Interactions ── */
async function triggerBrief() {
  const box = document.getElementById('home-brief-box');
  if (box) box.textContent = state.lang === 'ar' ? '⏳ جاري توليد الملخص محلياً...' : '⏳ Generating local pulse brief...';
  const r = await api('/api/brief?lang=' + state.lang);
  if (box) box.textContent = r.brief || '';
  toast('☀️ Brief updated');
  refreshAll();
}

async function triggerWatch() {
  toast('👁️ Scanning watchers...');
  const r = await api('/api/watch');
  toast(`Found ${(r.findings || []).length} updates`);
  refreshAll();
}

async function triggerMidday() {
  const r = await api('/api/midday?force=1');
  toast(r.notify ? `⚡ ${(r.actionable || []).length} urgent alerts!` : '✅ Quiet — nothing urgent');
  refreshAll();
}

async function resolvePending(id, approve) {
  await api(`/api/${approve ? 'approve' : 'reject'}/${encodeURIComponent(id)}`, { method: 'POST' });
  toast(approve ? '✅ Approved' : '✗ Rejected');
  refreshAll();
}

async function submitAction() {
  const body = {
    kind: document.getElementById('act-kind').value,
    description: document.getElementById('act-desc').value.trim(),
    target: document.getElementById('act-target').value.trim(),
  };
  if (!body.description) return toast('Enter a description');
  const r = await api('/api/act', { method: 'POST', body: JSON.stringify(body) });
  const out = document.getElementById('act-result');
  if (r.blocked) out.innerHTML = `<div class="item-row urgent">🚫 ${esc(r.message)}</div>`;
  else if (r.approved) out.innerHTML = `<div class="item-row ok">✅ Auto-approved (${esc(r.id)})</div>`;
  else out.innerHTML = `<div class="item-row warn">📋 Queued for approval (${esc(r.id)})</div>`;
  refreshAll();
}

async function submitBrowserTask() {
  const goal = document.getElementById('task-goal').value.trim();
  if (!goal) return;
  await api('/api/task', { method: 'POST', body: JSON.stringify({ goal }) });
  document.getElementById('task-goal').value = '';
  toast('🌐 Task queued');
  refreshAll();
}

async function handoffTask(id) {
  await api(`/api/tasks/${encodeURIComponent(id)}/handoff`, { method: 'POST' });
  toast('🤝 You are now in control');
  refreshAll();
}

async function handbackTask(id) {
  await api(`/api/tasks/${encodeURIComponent(id)}/handback`, { method: 'POST', body: JSON.stringify({ notes: 'Handed back from mobile' }) });
  toast('🔄 Returned to Nabdh');
  refreshAll();
}

async function checkScreen() {
  const q = encodeURIComponent(document.getElementById('screen-q').value);
  const out = document.getElementById('screen-result');
  out.innerHTML = '<div class="muted">Analyzing screen...</div>';
  const r = await api('/api/screen?q=' + q);
  out.innerHTML = `<pre class="brief-box">${esc(r.description || JSON.stringify(r))}</pre>`;
}

async function runSafetyScan() {
  const text = document.getElementById('safety-input').value;
  const r = await api('/api/safety?text=' + encodeURIComponent(text));
  const out = document.getElementById('safety-result');
  if (!r.findings?.length) {
    out.innerHTML = '<div class="item-row ok">✅ No sensitive data detected.</div>';
  } else {
    out.innerHTML = `<div class="item-row urgent">⚠️ ${r.findings.length} item(s) masked:<pre class="brief-box" style="margin-top:6px">${esc(r.safe_text)}</pre></div>`;
  }
}

/* ── Spaces Actions ── */
function openSpaceBuilder() { document.getElementById('dlg-space').showModal(); }
function fillSpacePrompt(txt) { document.getElementById('space-prompt-input').value = txt; }

async function submitBuildSpace() {
  const prompt = document.getElementById('space-prompt-input').value.trim();
  if (!prompt) return;
  const r = await api('/api/spaces/build', { method: 'POST', body: JSON.stringify({ prompt }) });
  document.getElementById('dlg-space').close();
  document.getElementById('space-prompt-input').value = '';
  toast(`✨ Built Space: ${r.space?.title}`);
  state.activeSpaceSlug = r.space?.slug;
  await refreshAll();
  switchTab('spaces');
}

async function addSpaceItem(slug) {
  const text = document.getElementById('new-space-item-text').value.trim();
  if (!text) return;
  const amtEl = document.getElementById('new-space-item-amt');
  const amount = amtEl && amtEl.value !== '' ? Number(amtEl.value) : null;
  await api(`/api/spaces/${encodeURIComponent(slug)}/item`, { method: 'POST', body: JSON.stringify({ text, amount }) });
  refreshAll();
}

async function toggleSpaceItem(slug, itemId) {
  await api(`/api/spaces/${encodeURIComponent(slug)}/toggle`, { method: 'POST', body: JSON.stringify({ item_id: itemId }) });
  refreshAll();
}

async function removeSpaceItem(slug, itemId) {
  await api(`/api/spaces/${encodeURIComponent(slug)}/remove_item`, { method: 'POST', body: JSON.stringify({ item_id: itemId }) });
  refreshAll();
}

async function toggleSpacePin(slug) {
  await api(`/api/spaces/${encodeURIComponent(slug)}/pin`, { method: 'POST', body: JSON.stringify({}) });
  toast('📌 Updated Space pin');
  refreshAll();
}

async function deleteSpace(slug) {
  await api(`/api/spaces/${encodeURIComponent(slug)}/delete`, { method: 'POST' });
  state.activeSpaceSlug = null;
  document.getElementById('space-detail-card').style.display = 'none';
  toast('🗑️ Space deleted');
  refreshAll();
}

/* ── Goals, Tickets, Peers, Connectors & Persona ── */
function openGoalDialog() { document.getElementById('dlg-goal').showModal(); }
async function submitNewGoal() {
  const title = document.getElementById('goal-title-input').value.trim();
  if (!title) return;
  const cadence = document.getElementById('goal-cadence-input').value;
  await api('/api/goals', { method: 'POST', body: JSON.stringify({ title, cadence }) });
  document.getElementById('dlg-goal').close();
  document.getElementById('goal-title-input').value = '';
  toast('🎯 Goal created');
  refreshAll();
}

async function toggleGoalStep(gid, stepId) {
  await api(`/api/goals/${encodeURIComponent(gid)}/step`, { method: 'POST', body: JSON.stringify({ step_id: stepId }) });
  refreshAll();
}

function openTicketDialog() { document.getElementById('dlg-ticket').showModal(); }
async function submitNewTicket() {
  const title = document.getElementById('tkt-title').value.trim();
  if (!title) return;
  await api('/api/tickets', {
    method: 'POST',
    body: JSON.stringify({
      dept: document.getElementById('tkt-dept').value,
      title,
      desc: document.getElementById('tkt-desc').value.trim(),
      severity: document.getElementById('tkt-sev').value,
    }),
  });
  document.getElementById('dlg-ticket').close();
  document.getElementById('tkt-title').value = '';
  document.getElementById('tkt-desc').value = '';
  toast('📋 Ticket opened');
  refreshAll();
}

async function changeTicketStatus(tid, status) {
  await api(`/api/tickets/${encodeURIComponent(tid)}/status`, { method: 'POST', body: JSON.stringify({ status }) });
  toast('Ticket updated');
  refreshAll();
}

function openConnectorDialog() { document.getElementById('dlg-connector').showModal(); }
async function submitNewConnector() {
  const name = document.getElementById('conn-name').value.trim();
  const token = document.getElementById('conn-token').value.trim();
  const mode = document.getElementById('conn-mode').value;
  if (!name || !token) return;
  await api('/api/connector', { method: 'POST', body: JSON.stringify({ name, token, mode }) });
  document.getElementById('dlg-connector').close();
  document.getElementById('conn-name').value = '';
  document.getElementById('conn-token').value = '';
  toast(`🔌 Linked ${name}`);
  refreshAll();
}

async function setConnectorMode(name, mode) {
  await api('/api/connector/permission', { method: 'POST', body: JSON.stringify({ name, mode }) });
  toast(`🔒 ${name} → ${mode}`);
}

async function revokeConnector(name) {
  await api('/api/connector/revoke', { method: 'POST', body: JSON.stringify({ name }) });
  toast(`Revoked ${name}`);
  refreshAll();
}

function openPeerDialog() { document.getElementById('dlg-peer').showModal(); }
async function submitNewPeer() {
  const name = document.getElementById('peer-name').value.trim();
  const url = document.getElementById('peer-url').value.trim();
  const role = document.getElementById('peer-role').value.trim();
  if (!name || !url) return;
  await api('/api/network/peer', { method: 'POST', body: JSON.stringify({ name, url, role }) });
  document.getElementById('dlg-peer').close();
  document.getElementById('peer-name').value = '';
  document.getElementById('peer-url').value = '';
  toast('🕸️ Peer agent connected');
  refreshAll();
}

async function deletePeer(id) {
  await api('/api/network/peer/delete', { method: 'POST', body: JSON.stringify({ id }) });
  refreshAll();
}

async function savePersonaProfile() {
  await api('/api/profile', {
    method: 'POST',
    body: JSON.stringify({
      agent_name_ar: document.getElementById('prof-name-ar').value.trim() || 'نبض',
      agent_name: document.getElementById('prof-name-en').value.trim() || 'Nabdh',
      persona: document.getElementById('prof-persona').value,
      default_model: document.getElementById('prof-model').value.trim(),
      tone: document.getElementById('prof-tone').value.trim(),
    }),
  });
  toast('🐉 Persona saved');
  refreshAll();
}

/* ── Widget Customizer Dialog ── */
function openWidgetCustomizer() {
  state.draftWidgets = JSON.parse(JSON.stringify(state.data?.profile?.widgets || []));
  renderWidgetEditor();
  document.getElementById('dlg-widgets').showModal();
}

function renderWidgetEditor() {
  const el = document.getElementById('widget-editor-list');
  el.innerHTML = state.draftWidgets.map((w, idx) => `
    <div class="check-item">
      <input type="checkbox" ${w.enabled ? 'checked' : ''} onchange="state.draftWidgets[${idx}].enabled = this.checked" aria-label="${esc(w.title)}">
      <span class="ci-text">${esc(state.lang === 'ar' ? (w.title_ar || w.title) : w.title)}</span>
      <button type="button" class="btn sm" onclick="toggleDraftSize(${idx})">${w.size === 'half' ? '½' : 'Full'}</button>
      <button type="button" class="btn sm" onclick="moveDraftWidget(${idx}, -1)" aria-label="Move up">↑</button>
      <button type="button" class="btn sm" onclick="moveDraftWidget(${idx}, 1)" aria-label="Move down">↓</button>
    </div>`).join('');
}

function toggleDraftSize(idx) {
  state.draftWidgets[idx].size = state.draftWidgets[idx].size === 'half' ? 'wide' : 'half';
  renderWidgetEditor();
}

function moveDraftWidget(idx, delta) {
  const next = idx + delta;
  if (next < 0 || next >= state.draftWidgets.length) return;
  const tmp = state.draftWidgets[idx];
  state.draftWidgets[idx] = state.draftWidgets[next];
  state.draftWidgets[next] = tmp;
  renderWidgetEditor();
}

async function saveWidgetLayout() {
  await api('/api/widgets', { method: 'POST', body: JSON.stringify({ widgets: state.draftWidgets }) });
  document.getElementById('dlg-widgets').close();
  toast('⊞ Home widgets updated');
  refreshAll();
}

/* ── Chat & Voice Avatar ── */
function appendChatMessage(role, text, meta = '') {
  state.chatHistory.push({ role, text, meta });
  const stream = document.getElementById('chat-stream');
  const div = document.createElement('div');
  div.className = `msg ${role}`;
  if (meta) {
    const m = document.createElement('div');
    m.className = 'msg-meta';
    m.textContent = meta;
    div.appendChild(m);
  }
  if (role === 'agent' && window.HayulaRichUI && window.HayulaRichUI.hasBlocks(text)) {
    window.HayulaRichUI.renderInto(div, text);
  } else {
    const body = document.createElement('div');
    body.textContent = text;
    div.appendChild(body);
  }
  stream.appendChild(div);
  div.scrollIntoView({ behavior: 'smooth', block: 'end' });
}

async function sendChatMessage(text, speakBack = false) {
  const clean = text.trim();
  if (!clean) return;
  appendChatMessage('user', clean, state.lang === 'ar' ? 'أنت' : 'You');
  setVoiceState('thinking');
  try {
    const r = await api('/api/chat', { method: 'POST', body: JSON.stringify({ message: clean, lang: state.lang }) });
    const reply = r.choices?.[0]?.message?.content || r.error || '...';
    const model = r.model || 'nabdh';
    appendChatMessage('agent', reply, `🐉 ${model}`);
    if (r.created_space || r.created_goal || r.created_ticket) refreshAll();
    if (speakBack) speakText(reply);
    else setVoiceState('idle');
    return reply;
  } catch (e) {
    setVoiceState('idle');
    appendChatMessage('agent', 'Connection error: ' + e.message);
  }
}

function sendQuickPrompt(prompt) {
  switchTab('chat');
  sendChatMessage(prompt, false);
}

function openVoiceDialog() {
  setVoiceState('idle');
  document.getElementById('dlg-voice').showModal();
}

function setVoiceState(mode) {
  state.voiceState = mode;
  const orb = document.getElementById('voice-orb-btn');
  const pill = document.getElementById('voice-state-pill');
  if (orb) orb.className = `avatar-orb voice-orb-lg ${mode}`;
  if (pill) pill.textContent = mode.toUpperCase();
}

function speakText(text) {
  const cap = document.getElementById('voice-caption');
  if (cap) cap.textContent = text;
  if (!('speechSynthesis' in window)) { setVoiceState('idle'); return; }
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text.replace(/[*`#]/g, ''));
  u.lang = state.lang === 'ar' ? 'ar-SA' : 'en-US';
  u.onstart = () => setVoiceState('speaking');
  u.onend = () => setVoiceState('idle');
  u.onerror = () => setVoiceState('idle');
  window.speechSynthesis.speak(u);
}

function toggleVoiceListening() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    toast('Browser speech input unavailable — using quick voice commands');
    voiceQuickCommand('build space: Daily Focus & Habits');
    return;
  }
  if (state.voiceState === 'listening' && state.recognition) {
    state.recognition.stop();
    setVoiceState('idle');
    return;
  }
  const rec = new SR();
  state.recognition = rec;
  rec.lang = state.lang === 'ar' ? 'ar-SA' : 'en-US';
  rec.interimResults = false;
  rec.onstart = () => {
    setVoiceState('listening');
    document.getElementById('voice-caption').textContent = state.lang === 'ar' ? 'أستمع إليك الآن...' : 'Listening...';
  };
  rec.onresult = async (ev) => {
    const transcript = ev.results[0][0].transcript;
    document.getElementById('voice-caption').textContent = transcript;
    await sendChatMessage(transcript, true);
  };
  rec.onerror = () => setVoiceState('idle');
  rec.start();
}

async function voiceQuickCommand(cmd) {
  document.getElementById('voice-caption').textContent = cmd;
  if (cmd === 'Generate morning brief') {
    setVoiceState('thinking');
    const r = await api('/api/brief?lang=' + state.lang);
    speakText(r.brief || 'Done.');
    refreshAll();
    return;
  }
  await sendChatMessage(cmd, true);
}

/* ── Init ── */
document.addEventListener('DOMContentLoaded', () => {
  initDialogLightDismissFallback();

  document.querySelectorAll('[data-tab]').forEach((btn) => {
    btn.addEventListener('click', () => switchTab(btn.getAttribute('data-tab')));
  });

  document.getElementById('btn-toggle-lang').addEventListener('click', () => {
    applyLanguage(state.lang === 'ar' ? 'en' : 'ar', true);
  });
  document.getElementById('btn-open-voice').addEventListener('click', openVoiceDialog);
  document.getElementById('btn-customize-widgets').addEventListener('click', openWidgetCustomizer);
  document.getElementById('btn-chat-mic').addEventListener('click', openVoiceDialog);

  document.getElementById('chat-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const inp = document.getElementById('chat-input');
    const msg = inp.value;
    inp.value = '';
    sendChatMessage(msg, false);
  });

  applyLanguage(state.lang, false);
  appendChatMessage(
    'agent',
    state.lang === 'ar'
      ? '🐉 أهلاً! أنا هيولى نبض — وكيلك الشخصي المحلي. يمكنك سؤالي عن أي شيء، أو كتابة «اصنع مساحة ...» لبناء ودجت جديد.'
      : '🐉 Hi! I am Hayula Nabdh — your local personal AI agent. Ask me anything, or type "build space: ..." to create an interactive Space.',
    '🐉 Hayula Nabdh'
  );

  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/sw.js').catch(() => {});
  }

  refreshAll();
  setInterval(refreshAll, 30000);
});
