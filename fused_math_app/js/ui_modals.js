/**
 * ui_modals.js — SAO 战力档案（六维雷达/称号/诊断）、PDF 设置与 Anki 导出弹窗
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;

  let _levelUpBannerTimer = null;
  function showLevelUpBanner(info) {
    const banner = document.getElementById("saoLevelUpBanner");
    if (!banner || !info) return;
    const lvEl = document.getElementById("saoLevelUpLv");
    const titleEl = document.getElementById("saoLevelUpTitle");
    const subEl = document.getElementById("saoLevelUpSub");
    if (lvEl) lvEl.textContent = "LV." + info.prevLevel + " → LV." + info.newLevel;
    if (titleEl) {
      titleEl.textContent = info.unlockedTitle
        ? "解锁新称号「" + info.unlockedTitle.name + "」"
        : info.activeTitle
          ? info.activeTitle.name
          : "能力境界提升";
    }
    if (subEl) {
      if (CM.tutor && typeof CM.tutor.getLevelUpSubtitle === "function") {
        subEl.textContent = CM.tutor.getLevelUpSubtitle(info.newLevel);
      } else {
        subEl.textContent = info.unlockedTitle
          ? info.unlockedTitle.desc + " · 点击打开角色档案"
          : "点击查看六维能力雷达与战力明细";
      }
    }
    banner.setAttribute("aria-hidden", "false");
    banner.classList.add("is-show");
    CM.utils.playSaoSfx("teleport");
    if (_levelUpBannerTimer) clearTimeout(_levelUpBannerTimer);
    _levelUpBannerTimer = setTimeout(function () {
      banner.classList.remove("is-show");
      banner.setAttribute("aria-hidden", "true");
    }, 4800);
  }

  const dashboardState = {
    tab: "profile",
    chapSubject: "math_analysis"
  };

  function formatRelativeTs(ts) {
    if (!ts) return "";
    const d = new Date(ts);
    const pad = function (n) { return n < 10 ? "0" + n : String(n); };
    return (d.getMonth() + 1) + "/" + d.getDate() + " " + pad(d.getHours()) + ":" + pad(d.getMinutes());
  }

  function renderDashboardProfileTab(snap) {
    const ma = snap.subjectStats.math_analysis;
    const aa = snap.subjectStats.advanced_algebra;
    const weakest = snap.weakestAxis || snap.radar[0];
    const expPctText = snap.level >= 100
      ? "已满级 · 溢出 " + snap.inLevelExp + " EXP"
      : snap.inLevelExp + " / " + snap.inLevelNeed + " EXP (" + snap.levelPct + "%)";

    const heroHtml =
      '<div class="prof-hero-card">' +
      '<div class="prof-hero-main">' +
      '<div class="prof-lv-box">' +
      '<div class="prof-lv-kicker">GLOBAL RANK</div>' +
      '<div class="prof-lv-num">LV.' + snap.level + "</div>" +
      '<div class="prof-lv-code">' + CM.utils.escapeHtml(snap.activeTitle.code) + "</div>" +
      "</div>" +
      '<div class="prof-hero-info">' +
      '<div class="prof-title-line">' +
      '<span class="prof-active-title">' + CM.utils.escapeHtml(snap.activeTitle.name) + "</span>" +
      '<span class="prof-streak-pill' + (snap.checkedInToday ? " is-checked" : "") + '">' +
      (snap.checkedInToday ? "今日已攻略" : "今日待打卡") +
      " · 连续 " + snap.streakDays + " 天</span>" +
      "</div>" +
      '<div class="prof-title-desc">' + CM.utils.escapeHtml(snap.activeTitle.desc) + "</div>" +
      '<div class="prof-exp-row">' +
      '<div class="prof-exp-track"><div class="prof-exp-fill" style="width:' +
      (snap.level >= 100 ? 100 : Math.max(3, snap.levelPct)) +
      '%;"></div></div>' +
      '<span class="prof-exp-text">' + CM.utils.escapeHtml(expPctText) + "</span>" +
      "</div>" +
      '<div class="prof-hero-meta">' +
      "<span>总经验 <strong>" + snap.totalExp + "</strong> / " + snap.lv100Exp + " EXP</span>" +
      "<span>全库已掌握 <strong>" + snap.totalMasteredAll + "</strong> / " + snap.totalEntriesAll + " (" + snap.globalMasteryPct + "%)</span>" +
      "<span>全库到期复盘 <strong>" + snap.totalDueAll + "</strong> 条</span>" +
      (snap.nextTitle
        ? "<span>下一称号 <strong>" + CM.utils.escapeHtml(snap.nextTitle.name) + "</strong> (LV." + snap.nextTitle.minLv + ")</span>"
        : "") +
      "</div>" +
      "</div>" +
      "</div>" +
      '<div class="prof-subj-strip">' +
      [ma, aa].map(function (st) {
        return (
          '<div class="prof-subj-box">' +
          '<div class="prof-subj-head">' +
          '<span class="prof-subj-name">' + CM.utils.escapeHtml(st.label) + "</span>" +
          '<span class="prof-subj-pct">' + st.weightedPct + "% 战力 · " + st.mastered + "/" + st.total + "</span>" +
          "</div>" +
          '<div class="dash-bar-outer"><div class="dash-bar-inner" style="width:' + Math.max(2, st.pct) + '%;"></div></div>' +
          '<div class="prof-subj-sub">覆盖率 ' + st.pct + "% · 到期复盘 " + st.due + " · 笔记 " + st.notes + "</div>" +
          "</div>"
        );
      }).join("") +
      "</div>" +
      "</div>";

    const weakTopicsHtml = snap.weakTopics.length
      ? snap.weakTopics.map(function (wt) {
          const dwBadge = (wt.weaknessCount || 0) > 0
            ? '<span class="tutor-dot is-review" style="margin-right:6px;" title="含错因档案待巩固条目"></span>'
            : "";
          const remText = wt.unmastered > 0
            ? "未掌握 " + wt.unmastered + ((wt.weaknessCount || 0) > 0 ? " · 错因 " + wt.weaknessCount : "") + " →"
            : "待巩固 " + (wt.weaknessCount || 0) + " →";
          return (
            '<button type="button" class="prof-weak-row" data-dash-jump="topic" data-jump-subj="' +
            CM.utils.escapeHtml(wt.subjectKey) +
            '" data-jump-topic="' +
            CM.utils.escapeHtml(wt.topicId) +
            '">' +
            '<div class="prof-weak-left">' +
            '<span class="prof-weak-subj">' + CM.utils.escapeHtml(wt.subjectLabel) + "</span>" +
            '<span class="prof-weak-title">' + dwBadge + CM.utils.escapeHtml(wt.title) + "</span>" +
            "</div>" +
            '<div class="prof-weak-right">' +
            '<span class="prof-weak-pct">' + wt.weightedPct + "%</span>" +
            '<span class="prof-weak-rem">' + CM.utils.escapeHtml(remText) + "</span>" +
            "</div>" +
            "</button>"
          );
        }).join("")
      : '<div class="prof-empty-hint">全专题已全面掌握！建议前往复盘队列巩固高轮次记忆。</div>';

    const radarSectionHtml =
      '<div class="prof-radar-grid">' +
      '<div class="prof-radar-panel">' +
      '<div class="prof-section-head"><span>SIX-AXIS RADAR // 考研六维能力雷达</span><span class="prof-section-note">双科加权实时评估</span></div>' +
      '<div class="prof-radar-svg-wrap">' + CM.progression.buildRadarSvg(snap.radar, 320) + "</div>" +
      '<div class="prof-axis-list">' +
      snap.radar.map(function (ax) {
        return (
          '<button type="button" class="prof-axis-chip" data-dash-jump="axis" data-axis-key="' +
          CM.utils.escapeHtml(ax.key) +
          '" title="' + CM.utils.escapeHtml(ax.detail) + ' · 点击前往特训">' +
          '<div class="prof-axis-top"><span>' + CM.utils.escapeHtml(ax.label) + '</span><span class="prof-axis-score">' + ax.score + "%</span></div>" +
          '<div class="dash-bar-outer"><div class="dash-bar-inner" style="width:' + Math.max(3, ax.score) + '%;"></div></div>' +
          "</button>"
        );
      }).join("") +
      "</div>" +
      "</div>" +
      '<div class="prof-diag-panel">' +
      '<div class="prof-section-head"><span>TACTICAL DIAGNOSIS // 短板诊断与一键特训</span></div>' +
      '<div class="prof-diag-callout">' +
      '<div class="prof-diag-kicker">当前最弱能力维</div>' +
      '<div class="prof-diag-title">' + CM.utils.escapeHtml(weakest.label) + "（" + weakest.score + "%）</div>" +
      '<div class="prof-diag-desc">' + CM.utils.escapeHtml(weakest.detail) + "</div>" +
      '<div class="prof-diag-actions">' +
      '<button type="button" class="sao-chamfer-btn is-primary" data-dash-jump="axis" data-axis-key="' +
      CM.utils.escapeHtml(weakest.key) +
      '"><span>一键攻克「' + CM.utils.escapeHtml(weakest.label) + "」</span></button>" +
      (snap.totalDueAll > 0
        ? '<button type="button" class="sao-chamfer-btn" data-dash-jump="due_reviews"><span>清理到期复盘 (' + snap.totalDueAll + ")</span></button>"
        : "") +
      "</div>" +
      "</div>" +
      '<div class="prof-section-head prof-sub-head"><span>WEAKEST SECTORS // 最薄弱专题直达（未掌握）</span></div>' +
      '<div class="prof-weak-list">' + weakTopicsHtml + "</div>" +
      "</div>" +
      "</div>";

    const titleGalleryHtml =
      '<div class="prof-title-gallery">' +
      '<div class="prof-section-head">' +
      "<span>SAO TITLES // 阶梯称号切换（已解锁 " + snap.unlockedTitles.length + " / " + snap.allTitles.length + "）</span>" +
      '<button type="button" class="sao-win-mini-btn' + (snap.selectedTitleId === "auto" ? " is-active" : "") + '" data-select-title="auto">跟随最高等级</button>' +
      "</div>" +
      '<div class="prof-title-grid">' +
      snap.allTitles.map(function (t) {
        const unlocked = snap.level >= t.minLv;
        const equipped = snap.activeTitle.id === t.id;
        return (
          '<button type="button" class="prof-title-card' +
          (unlocked ? " is-unlocked" : " is-locked") +
          (equipped ? " is-equipped" : "") +
          '" data-select-title="' + CM.utils.escapeHtml(t.id) + '"' +
          (unlocked ? "" : " disabled") +
          ' title="' + CM.utils.escapeHtml(t.desc) + '">' +
          '<div class="prof-title-card-top"><span>LV.' + t.minLv + '</span><span>' + (equipped ? "佩戴中" : unlocked ? "已解锁" : "未解锁") + "</span></div>" +
          '<div class="prof-title-card-name">' + CM.utils.escapeHtml(t.name) + "</div>" +
          "</button>"
        );
      }).join("") +
      "</div>" +
      "</div>";

    return heroHtml + radarSectionHtml + titleGalleryHtml;
  }

  function renderDashboardChaptersTab(subjKey, snap) {
    const targetSubj = CM.cfg.SUBJECT_CONFIG[subjKey] ? subjKey : CM.state.activeSubject;
    const cfg = CM.cfg.SUBJECT_CONFIG[targetSubj];
    const st = snap && snap.subjectStats ? snap.subjectStats[targetSubj] : null;

    const switcherHtml =
      '<div class="prof-chap-toolbar">' +
      '<div class="mode-segmented">' +
      ["math_analysis", "advanced_algebra"].map(function (sk) {
        const c = CM.cfg.SUBJECT_CONFIG[sk];
        return (
          '<button type="button" class="mode-seg-btn' + (sk === targetSubj ? " active" : "") + '" data-dash-subj="' + sk + '">' +
          CM.utils.escapeHtml(c.shortName) +
          "</button>"
        );
      }).join("") +
      "</div>" +
      '<span class="prof-section-note">点击任意章节行可直达该章融合书本流</span>' +
      "</div>";

    if (!st || !st.loaded) {
      return switcherHtml + '<div class="empty-state"><p>正在后台加载「' + CM.utils.escapeHtml(cfg.shortName) + '」数据，请稍候...</p></div>';
    }

    const kpiHtml =
      '<div class="dash-kpi-grid">' +
      '<div><div class="dash-kpi-label">总条目</div><div class="dash-kpi-value">' + st.total + "</div></div>" +
      '<div><div class="dash-kpi-label">已掌握</div><div class="dash-kpi-value">' + st.mastered + " (" + st.pct + "%)</div></div>" +
      '<div><div class="dash-kpi-label">待复盘 / 到期</div><div class="dash-kpi-value">' + st.review + (st.due > 0 ? " / " + st.due : "") + "</div></div>" +
      '<div><div class="dash-kpi-label">收藏</div><div class="dash-kpi-value">' + st.starred + "</div></div>" +
      '<div><div class="dash-kpi-label">笔记</div><div class="dash-kpi-value">' + st.notes + "</div></div>" +
      "</div>";

    const rowsHtml =
      '<div class="dash-chap-list">' +
      (st.chapterRows || []).map(function (c) {
        return (
          '<div class="dash-chap-row" data-jump-chap="' +
          CM.utils.escapeHtml(c.slug) +
          '" data-jump-subj="' +
          CM.utils.escapeHtml(targetSubj) +
          '">' +
          '<div><div class="dash-chap-name">' +
          CM.utils.escapeHtml(c.title) +
          '</div><div class="dash-chap-sub">' +
          CM.utils.escapeHtml(c.volume) +
          " · " + c.knowledgeCount + " 知识 / " + c.problemCount + " 题 · 待复盘 " + c.review +
          (c.due > 0 ? "（到期 " + c.due + "）" : "") +
          "</div></div>" +
          '<div class="dash-bar-outer"><div class="dash-bar-inner" style="width:' + c.pct + '%;"></div></div>' +
          '<div class="dash-chap-nums">' + c.mastered + " / " + c.totalCount + " (" + c.pct + "%)</div>" +
          "</div>"
        );
      }).join("") +
      "</div>";

    return switcherHtml + kpiHtml + rowsHtml;
  }

  function renderDashboardRulesTab(snap) {
    const expCardsHtml =
      '<div class="dash-kpi-grid">' +
      '<div><div class="dash-kpi-label">核心掌握经验 (90%主体)</div><div class="dash-kpi-value">' + snap.coreEarnedExp + " / " + snap.coreMaxExp + "</div></div>" +
      '<div><div class="dash-kpi-label">额外经验生效 / 上限</div><div class="dash-kpi-value">' + snap.bonusEffectiveExp + " / " + snap.bonusCap + "</div></div>" +
      '<div><div class="dash-kpi-label">连续打卡累计</div><div class="dash-kpi-value">' + snap.checkInRawExp + " EXP</div></div>" +
      '<div><div class="dash-kpi-label">按时复盘加分</div><div class="dash-kpi-value">' + snap.timelyReviewRawExp + " EXP</div></div>" +
      '<div><div class="dash-kpi-label">个人笔记沉淀</div><div class="dash-kpi-value">' + snap.noteRawExp + " EXP</div></div>" +
      "</div>";

    const rulesHtml =
      '<div class="prof-rules-box">' +
      '<div class="prof-section-head"><span>EXP MECHANICS // 经验与等级计算规则</span></div>' +
      '<ul class="prof-rules-list">' +
      "<li><strong>双科全局等级（LV.1–LV.100）</strong>：合并数学分析（2,786 条）与高等代数（1,159 条）统一计算；升级曲线采用前快后稳的凸函数，前期快速获得正反馈，<code>LV.100</code> 严格对应接近 100% 全库高轮次掌握。</li>" +
      "<li><strong>难度权重 × SRS 深度阶梯</strong>：条目基础分按难度区分（<code>基础 10</code> / <code>强化 16</code> / <code>压轴 25</code>）；首次点亮「已掌握」仅获 <code>50%</code>，完成第 2 / 3 / 4 / 5 轮 SRS 间隔复盘分别解锁 <code>68% / 82% / 92% / 100%</code>。</li>" +
      "<li><strong>防灌水额外经验池（封顶 ~10%）</strong>：每日首次有效学习自动记连续打卡（<code>20 + min(streak,10)×3</code> EXP）、到期复盘按时清理奖励（<code>+50% 基础分</code>）、撰写笔记（<code>+4/条</code>），均受全池 10% 上限与自身掌握分比例约束，杜绝空刷满级。</li>" +
      "</ul>" +
      "</div>";

    const logsHtml =
      '<div class="prof-log-box">' +
      '<div class="prof-section-head"><span>GROWTH LOG // 近期成长记录（最近 ' + snap.growthLog.length + " 条）</span></div>" +
      (snap.growthLog.length
        ? '<div class="prof-log-list">' +
          snap.growthLog.map(function (ev) {
            const kindLabelMap = {
              levelup: "LEVEL UP",
              checkin: "CHECK-IN",
              review: "ON-TIME SRS",
              mastered: "MASTERED",
              note: "NOTE"
            };
            return (
              '<div class="prof-log-item is-' + CM.utils.escapeHtml(ev.kind || "mastered") + '">' +
              '<span class="prof-log-badge">' + CM.utils.escapeHtml(kindLabelMap[ev.kind] || "STUDY") + "</span>" +
              '<div class="prof-log-body">' +
              '<div class="prof-log-title">' + CM.utils.escapeHtml(ev.title) + "</div>" +
              (ev.detail ? '<div class="prof-log-detail">' + CM.utils.escapeHtml(ev.detail) + "</div>" : "") +
              "</div>" +
              '<div class="prof-log-right">' +
              (ev.deltaExp > 0 ? '<span class="prof-log-exp">+' + ev.deltaExp + " EXP</span>" : "") +
              '<span class="prof-log-time">' + formatRelativeTs(ev.ts) + "</span>" +
              "</div>" +
              "</div>"
            );
          }).join("") +
          "</div>"
        : '<div class="prof-empty-hint">暂无成长日志，点亮任意条目的「已掌握」或完成复盘后将自动记录！</div>') +
      "</div>";

    return expCardsHtml + rulesHtml + logsHtml;
  }

  function renderDashboardModalBody() {
    const bodyEl = document.getElementById("dashboardModalBody");
    const titleEl = document.getElementById("dashboardTitle");
    if (!bodyEl) return;

    const snap = CM.progression
      ? CM.progression.computeProgressionSnapshot(false)
      : null;
    if (!snap) return;

    if (titleEl) {
      titleEl.textContent = "SAO 玩家档案 · LV." + snap.level + " " + snap.activeTitle.name;
    }

    const tabsHtml =
      '<div class="prof-modal-tabs" role="tablist">' +
      '<button type="button" class="prof-modal-tab' + (dashboardState.tab === "profile" ? " active" : "") + '" data-dash-tab="profile">角色战力与六维雷达</button>' +
      '<button type="button" class="prof-modal-tab' + (dashboardState.tab === "chapters" ? " active" : "") + '" data-dash-tab="chapters">双科各章掌握度</button>' +
      '<button type="button" class="prof-modal-tab' + (dashboardState.tab === "rules" ? " active" : "") + '" data-dash-tab="rules">经验规则与成长日志</button>' +
      "</div>";

    let contentHtml = "";
    if (dashboardState.tab === "chapters") {
      contentHtml = renderDashboardChaptersTab(dashboardState.chapSubject, snap);
    } else if (dashboardState.tab === "rules") {
      contentHtml = renderDashboardRulesTab(snap);
    } else {
      contentHtml = renderDashboardProfileTab(snap);
    }

    bodyEl.innerHTML = tabsHtml + contentHtml;
  }

  function openDashboardModal(initialTab) {
    if (initialTab === "profile" || initialTab === "chapters" || initialTab === "rules") {
      dashboardState.tab = initialTab;
    } else if (!dashboardState.tab) {
      dashboardState.tab = "profile";
    }
    dashboardState.chapSubject = CM.state.activeSubject;
    renderDashboardModalBody();
    const modal = document.getElementById("dashboardModal");
    if (modal) modal.classList.add("open");
  }

  async function jumpFromDiagnosis(jumpOpts) {
    const modal = document.getElementById("dashboardModal");
    if (modal) modal.classList.remove("open");

    if (jumpOpts.subjectKey && jumpOpts.subjectKey !== CM.state.activeSubject) {
      await CM.actions.switchSubject(jumpOpts.subjectKey);
    }

    CM.state.focusedEntryId = null;
    CM.state.searchQuery = "";
    const searchInp = document.getElementById("searchInput");
    if (searchInp) searchInp.value = "";
    CM.state.selectedSource = "all";
    CM.state.selectedType = "all";
    CM.state.selectedDiff = jumpOpts.diff || "all";
    CM.state.selectedVol = "all";
    CM.state.selectedChap = jumpOpts.chap || "all";
    CM.state.selectedSec = "all";
    CM.state.selectedTopic = jumpOpts.topic || "all";
    CM.state.selectedStage = "all";
    CM.state.selectedTag = "all";
    CM.state.statusFilter = jumpOpts.statusFilter || "all";
    CM.state.currentPage = 1;
    CM.state.singleIndex = 0;

    CM.actions.switchAppMode(jumpOpts.mode || "book", {
      practiceNavBy: jumpOpts.practiceNavBy || "topic",
      selectedTopic: jumpOpts.topic || "all",
      selectedChap: jumpOpts.chap || "all"
    });
    CM.ui.setLayerDepth("desk");
  }

  async function handleDashboardModalClick(e) {
    const tabBtn = e.target.closest("[data-dash-tab]");
    if (tabBtn) {
      dashboardState.tab = tabBtn.getAttribute("data-dash-tab") || "profile";
      CM.utils.playSaoSfx("select");
      renderDashboardModalBody();
      const modalBody = document.getElementById("dashboardModalBody");
      if (modalBody) modalBody.scrollTop = 0;
      return;
    }

    const subjBtn = e.target.closest("[data-dash-subj]");
    if (subjBtn) {
      const sk = subjBtn.getAttribute("data-dash-subj");
      if (sk && CM.cfg.SUBJECT_CONFIG[sk]) {
        dashboardState.chapSubject = sk;
        CM.utils.playSaoSfx("select");
        if (!CM.state.datasets[sk]) {
          renderDashboardModalBody();
          try {
            await CM.filter.ensureSubjectLoaded(sk);
          } catch (err) {}
        }
        renderDashboardModalBody();
      }
      return;
    }

    const titleBtn = e.target.closest("[data-select-title]");
    if (titleBtn && !titleBtn.disabled) {
      const tid = titleBtn.getAttribute("data-select-title");
      if (CM.progression && CM.progression.setSelectedTitle(tid)) {
        CM.utils.playSaoSfx("select");
        CM.storage.saveUserProgress(true);
        renderDashboardModalBody();
        CM.utils.showToast("已切换佩戴称号");
      }
      return;
    }

    const jumpBtn = e.target.closest("[data-dash-jump]");
    if (jumpBtn) {
      const jKind = jumpBtn.getAttribute("data-dash-jump");
      const snap = CM.progression ? CM.progression.computeProgressionSnapshot(false) : null;
      CM.utils.playSaoSfx("select");

      if (jKind === "due_reviews") {
        // 优先跳转到有到期复盘的学科
        const targetSubj =
          snap && snap.subjectStats[CM.state.activeSubject].due > 0
            ? CM.state.activeSubject
            : snap && snap.subjectStats.math_analysis.due > 0
              ? "math_analysis"
              : "advanced_algebra";
        await jumpFromDiagnosis({
          subjectKey: targetSubj,
          mode: "book",
          statusFilter: "review"
        });
        return;
      }

      if (jKind === "topic") {
        const targetSubj = jumpBtn.getAttribute("data-jump-subj") || CM.state.activeSubject;
        const targetTopicId = jumpBtn.getAttribute("data-jump-topic") || "all";
        const matchedTopic = snap && snap.weakTopics.find(function (wt) {
          return wt.subjectKey === targetSubj && wt.topicId === targetTopicId;
        });
        const targetMode = matchedTopic && matchedTopic.knowledgeUnmastered === 0 && matchedTopic.problemUnmastered > 0
          ? "practice"
          : "framework";
        await jumpFromDiagnosis({
          subjectKey: targetSubj,
          mode: targetMode,
          practiceNavBy: "topic",
          topic: targetTopicId,
          statusFilter: matchedTopic && matchedTopic.unmastered === 0 && (matchedTopic.weaknessCount || 0) > 0 ? "all" : "unmastered"
        });
        return;
      }

      if (jKind === "axis") {
        const axKey = jumpBtn.getAttribute("data-axis-key");
        if (axKey === "retentionPower") {
          const targetSubj =
            snap && snap.subjectStats[CM.state.activeSubject].due > 0
              ? CM.state.activeSubject
              : snap && snap.subjectStats.math_analysis.due > 0
                ? "math_analysis"
                : "advanced_algebra";
          await jumpFromDiagnosis({
            subjectKey: targetSubj,
            mode: "book",
            statusFilter: snap && snap.totalReviewAll > 0 ? "review" : "mastered"
          });
          return;
        }
        if (axKey === "hardPower") {
          const orderSubjs = [CM.state.activeSubject, CM.state.activeSubject === "math_analysis" ? "advanced_algebra" : "math_analysis"];
          let pickedSubj = CM.state.activeSubject;
          let pickedDiff = "压轴";
          let found = false;
          ["压轴", "强化"].forEach(function (df) {
            if (found) return;
            orderSubjs.forEach(function (sk) {
              if (found) return;
              const ds = CM.state.datasets[sk];
              const list = (ds && ds.entries) || [];
              if (list.some(function (it) { return it.category === "problem" && it.difficulty === df && CM.state.userProgress.status[it.id] !== "mastered"; })) {
                pickedSubj = sk;
                pickedDiff = df;
                found = true;
              }
            });
          });
          await jumpFromDiagnosis({
            subjectKey: pickedSubj,
            mode: "practice",
            practiceNavBy: "topic",
            diff: pickedDiff,
            statusFilter: "unmastered"
          });
          return;
        }
        if (axKey === "theoryPower") {
          const weakT = snap && (snap.weakTopics.find(function (wt) { return wt.knowledgeUnmastered > 0; }) || snap.weakTopics[0]);
          await jumpFromDiagnosis({
            subjectKey: weakT ? weakT.subjectKey : CM.state.activeSubject,
            mode: "framework",
            topic: weakT ? weakT.topicId : "all",
            statusFilter: "unmastered"
          });
          return;
        }
        if (axKey === "problemPower") {
          const weakT = snap && (snap.weakTopics.find(function (wt) { return wt.problemUnmastered > 0; }) || snap.weakTopics[0]);
          await jumpFromDiagnosis({
            subjectKey: weakT ? weakT.subjectKey : CM.state.activeSubject,
            mode: "practice",
            practiceNavBy: "topic",
            topic: weakT ? weakT.topicId : "all",
            statusFilter: "unmastered"
          });
          return;
        }
        const targetSubj = axKey === "aaPower" ? "advanced_algebra" : "math_analysis";
        const subjWeakTopic = snap && snap.weakTopics.find(function (wt) { return wt.subjectKey === targetSubj; });
        const subjMode = subjWeakTopic && subjWeakTopic.knowledgeUnmastered === 0 && subjWeakTopic.problemUnmastered > 0
          ? "practice"
          : "framework";
        await jumpFromDiagnosis({
          subjectKey: targetSubj,
          mode: subjMode,
          practiceNavBy: "topic",
          topic: subjWeakTopic ? subjWeakTopic.topicId : "all",
          statusFilter: "unmastered"
        });
      }
      return;
    }

    const row = e.target.closest("[data-jump-chap]");
    if (row) {
      const chapSlug = row.getAttribute("data-jump-chap") || "all";
      const subj = row.getAttribute("data-jump-subj") || CM.state.activeSubject;
      CM.utils.playSaoSfx("select");
      await jumpFromDiagnosis({
        subjectKey: subj,
        mode: "book",
        chap: chapSlug,
        statusFilter: "all"
      });
    }
  }


  function openPdfSettingModal() {
    const input = document.getElementById("pdfBaseDirInput");
    if (input) input.value = CM.state.pdfBaseDir;
    document.getElementById("pdfSettingModal").classList.add("open");
  }


  function toAnkiMathJaxHtml(raw) {
    if (!raw) return "";
    const store = [];
    let text = String(raw);
    text = text.replace(/\$\$([\s\S]*?)\$\$/g, function (_, tex) {
      const idx = store.length;
      store.push("\\[" + CM.utils.escapeHtml(tex.trim()) + "\\]");
      return "\u0000AM" + idx + "\u0000";
    });
    text = text.replace(/\$([^\n$]+?)\$/g, function (_, tex) {
      const idx = store.length;
      store.push("\\(" + CM.utils.escapeHtml(tex.trim()) + "\\)");
      return "\u0000AM" + idx + "\u0000";
    });
    text = CM.utils.escapeHtml(text);
    text = text.replace(/\*\*([^*]+?)\*\*/g, "<strong>$1</strong>");
    text = text.replace(/(^|[^\*])\*([^\s*][^*]*?[^\s*]|[^\s*])\*(?!\*)/g, "$1<em>$2</em>");
    text = text.replace(/`([^`]+?)`/g, "<code>$1</code>");
    text = text.replace(/^#{1,4}\s+(.+)$/gm, "<strong>$1</strong>");
    const paras = text
      .split(/\n{2,}/)
      .map(function (b) {
        const t = b.trim();
        if (!t) return "";
        if (/^(?:-{3,}|\*{3,})$/.test(t)) return "<hr>";
        const lines = t.split("\n");
        if (lines.every(function (ln) { return /^[-*•]\s+/.test(ln.trim()); })) {
          return "<ul>" + lines.map(function (ln) { return "<li>" + ln.trim().replace(/^[-*•]\s+/, "") + "</li>"; }).join("") + "</ul>";
        }
        if (lines.length >= 2 && lines.every(function (ln) { return /^\d+\.\s+/.test(ln.trim()); })) {
          return "<ol>" + lines.map(function (ln) { return "<li>" + ln.trim().replace(/^\d+\.\s+/, "") + "</li>"; }).join("") + "</ol>";
        }
        return "<p>" + lines.join("<br>") + "</p>";
      })
      .join("");
    return paras.replace(/\u0000AM(\d+)\u0000/g, function (_, i) {
      return store[Number(i)] || "";
    });
  }

  function exportCurrentToAnkiTsv() {
    const items = CM.filter.getFilteredEntries();
    if (!items.length) {
      CM.utils.showToast("当前列表为空，无可导出的 Anki 卡片");
      return;
    }
    const subjZh = CM.cfg.SUBJECT_CONFIG[CM.state.activeSubject].shortName;
    const header = ["#separator:tab", "#html:true", "#deck column:1", "#tags column:4"];
    const rows = items.map(function (it) {
      const deck = ("考研数学导出::" + subjZh + "::" + it.chapterTitle).replace(/[\t\r\n]+/g, " ");
      const meta = CM.utils.escapeHtml(
        [it.sourceLabel, it.type, it.chapterTitle + " " + it.sectionTitle, it.origin].filter(Boolean).join(" · ")
      );
      const front = (
        '<div class="meta">' +
        meta +
        '</div><div class="title">' +
        toAnkiMathJaxHtml(it.title) +
        '</div><div class="body">' +
        toAnkiMathJaxHtml(it.primary) +
        "</div>"
      ).replace(/[\t\r\n]+/g, " ");
      const back = (
        '<div class="proof">' +
        toAnkiMathJaxHtml(it.secondary || "（基本定义或直接结论）") +
        '<div class="qed">□</div></div>'
      ).replace(/[\t\r\n]+/g, " ");
      const tags = [subjZh, it.sourceLabel, it.type]
        .concat(it.tags || [])
        .map(function (t) {
          return String(t || "").trim().replace(/\s+/g, "_");
        })
        .filter(Boolean)
        .join(" ");
      return [deck, front, back, tags].join("\t");
    });

    const blob = new Blob([header.concat(rows).join("\n") + "\n"], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "anki_" + CM.state.activeSubject + "_" + items.length + "cards.txt";
    a.click();
    setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 1000);
    CM.utils.showToast("已导出 " + items.length + " 张 Anki MathJax 卡片 (.txt)");
  }


  const notationModalState = {
    subject: "all",
    query: "",
    focusedConvId: ""
  };

  function getActiveNotationRegistry() {
    const ds = (CM.getActiveDataset && CM.getActiveDataset()) ||
      CM.state.datasets.math_analysis ||
      CM.state.datasets.advanced_algebra;
    return (ds && ds.notationRegistry) || { enforced_macros: [], conventions: [] };
  }

  function renderNotationModalBody() {
    const bodyEl = document.getElementById("notationModalBody");
    if (!bodyEl) return;
    const reg = getActiveNotationRegistry();
    const macros = Array.isArray(reg.enforced_macros) ? reg.enforced_macros : [];
    const convs = Array.isArray(reg.conventions) ? reg.conventions : [];
    const q = String(notationModalState.query || "").trim().toLowerCase();

    const filtered = convs.filter(function (c) {
      if (notationModalState.subject !== "all" && c.subject !== notationModalState.subject) return false;
      if (!q) return true;
      const blob = [
        c.concept,
        c.canonical_latex,
        c.pitfall,
        (c.book_variants || []).map(function (b) { return b.book + " " + b.notation + " " + b.note; }).join(" ")
      ].join(" ").toLowerCase();
      return blob.indexOf(q) !== -1;
    });

    const macrosStripHtml = macros.length
      ? '<div class="notation-enforced-box">' +
        '<div class="notation-enforced-title">MATH 3.0 // 构建期全库强制统一排版规范（已通过自动化断言 0 违例）</div>' +
        '<div class="notation-enforced-grid">' +
        macros.map(function (m) {
          return (
            '<div class="notation-macro-item">' +
            '<strong>' + CM.utils.escapeHtml(m.name) + "</strong>" +
            '<code>' + CM.utils.escapeHtml(m.canonical) + "</code>" +
            '<span>' + CM.utils.escapeHtml(m.rationale) + "</span>" +
            "</div>"
          );
        }).join("") +
        "</div></div>"
      : "";

    const cardsHtml = filtered.length
      ? '<div class="notation-cards-list">' +
        filtered.map(function (c) {
          const isFocused = notationModalState.focusedConvId === c.id;
          const subjLabel = c.subject === "advanced_algebra" ? "高等代数" : "数学分析";
          const variantsRows = (c.book_variants || []).map(function (bv) {
            return (
              '<div class="notation-book-row">' +
              '<span class="notation-book-name">' + CM.utils.escapeHtml(bv.book) + "</span>" +
              '<span class="notation-book-sym">' + CM.render.renderInlineMathText(bv.notation || "", "") + "</span>" +
              '<span class="notation-book-note">' + CM.render.renderInlineMathText(bv.note || "", "") + "</span>" +
              "</div>"
            );
          }).join("");
          return (
            '<article class="notation-conv-card' + (isFocused ? " is-focused" : "") + '" id="notation-card-' + CM.utils.escapeHtml(c.id) + '">' +
            '<div class="notation-conv-head">' +
            '<div class="notation-conv-title-wrap">' +
            '<span class="notation-subj-pill is-' + CM.utils.escapeHtml(c.subject) + '">' + subjLabel + "</span>" +
            '<h4 class="notation-conv-title">' + CM.render.renderInlineMathText(c.concept, "") + "</h4>" +
            "</div>" +
            '<div class="notation-canonical">' + CM.render.renderInlineMathText("主记号：" + (c.canonical_latex || ""), "") + "</div>" +
            "</div>" +
            '<div class="notation-books-table">' + variantsRows + "</div>" +
            (c.pitfall
              ? '<div class="notation-pitfall-row"><span class="notation-pitfall-tag">审题陷阱</span><div>' +
                CM.render.renderInlineMathText(c.pitfall, "") +
                "</div></div>"
              : "") +
            "</article>"
          );
        }).join("") +
        "</div>"
      : '<div class="empty-state"><p>未找到匹配的符号或术语约定</p></div>';

    bodyEl.innerHTML =
      '<div class="notation-toolbar">' +
      '<div class="notation-filter-tabs">' +
      [
        { key: "all", label: "全部双科 (" + convs.length + ")" },
        { key: "math_analysis", label: "数学分析" },
        { key: "advanced_algebra", label: "高等代数" }
      ].map(function (t) {
        return (
          '<button type="button" class="status-pill' +
          (notationModalState.subject === t.key ? " active" : "") +
          '" data-notation-subj="' + t.key + '">' +
          CM.utils.escapeHtml(t.label) +
          "</button>"
        );
      }).join("") +
      "</div>" +
      '<input type="search" id="notationSearchInput" class="setting-input notation-search-input" placeholder="搜索记号（如 转置、伴随、凸函数、内积、上下极限）..." value="' +
      CM.utils.escapeHtml(notationModalState.query) +
      '">' +
      "</div>" +
      macrosStripHtml +
      cardsHtml;

    const sInput = document.getElementById("notationSearchInput");
    if (sInput) {
      sInput.addEventListener("input", function () {
        notationModalState.query = sInput.value;
        const pos = sInput.selectionStart;
        renderNotationModalBody();
        const nextInput = document.getElementById("notationSearchInput");
        if (nextInput) {
          nextInput.focus();
          try { nextInput.setSelectionRange(pos, pos); } catch (e) {}
        }
      });
    }
  }

  async function openNotationModal(focusConvId) {
    await CM.filter.ensureSubjectLoaded(CM.state.activeSubject);
    notationModalState.focusedConvId = focusConvId || "";
    if (focusConvId) {
      notationModalState.subject = "all";
      notationModalState.query = "";
    }
    const modal = document.getElementById("notationModal");
    if (!modal) return;
    renderNotationModalBody();
    modal.classList.add("open");
    if (focusConvId) {
      setTimeout(function () {
        const card = document.getElementById("notation-card-" + focusConvId);
        if (card) card.scrollIntoView({ behavior: "smooth", block: "center" });
      }, 40);
    }
  }

  function handleNotationModalClick(e) {
    const subjBtn = e.target.closest("[data-notation-subj]");
    if (subjBtn) {
      notationModalState.subject = subjBtn.getAttribute("data-notation-subj") || "all";
      notationModalState.focusedConvId = "";
      CM.utils.playSaoSfx("select");
      renderNotationModalBody();
    }
  }

  Object.assign(CM.ui, {
    showLevelUpBanner,
    formatRelativeTs,
    renderDashboardProfileTab,
    renderDashboardChaptersTab,
    renderDashboardRulesTab,
    renderDashboardModalBody,
    openDashboardModal,
    jumpFromDiagnosis,
    handleDashboardModalClick,
    openPdfSettingModal,
    openNotationModal,
    renderNotationModalBody,
    handleNotationModalClick,
    toAnkiMathJaxHtml,
    exportCurrentToAnkiTsv
  });
})();
