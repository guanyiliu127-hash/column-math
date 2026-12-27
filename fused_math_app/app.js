/**
 * app.js — 数学分析 × 高等代数 多书融合精装讲义工作台 (Modular Coordinator)
 * 职责：协调双科/模式切换、全局事件委派、外部 SAO Portal 桥接与启动生命周期。
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;

  async function switchSubject(subjectKey) {
    if (!CM.cfg.SUBJECT_CONFIG[subjectKey]) return;
    if (CM.state.activeSubject === subjectKey && CM.state.datasets[subjectKey]) return;

    CM.store.setSubject(subjectKey);
    CM.ui.resetSinglePracticeTimer();
    CM.ui.updateSubjectHeaderUI();

    const container = document.getElementById("cardsContainer");
    if (!CM.state.datasets[subjectKey] && container) {
      container.innerHTML =
        '<div class="empty-state"><p>正在加载「' +
        CM.utils.escapeHtml(CM.cfg.SUBJECT_CONFIG[subjectKey].shortName) +
        "」离线数据包...</p></div>";
    }

    try {
      await CM.filter.ensureSubjectLoaded(subjectKey);
      if (CM.state.activeSubject !== subjectKey) return;
      CM.ui.updateProgressUI();
      CM.ui.renderSidebarFilters();
      CM.ui.renderSubfilterBar();
      if (CM.state.layerDepth === "desk" && !CM.ui.hasCrossFloorQuery()) {
        CM.ui.setLayerDepth("hub");
      } else {
        CM.ui.renderMainContent();
      }

      const scrollEl = document.getElementById("contentScroll");
      if (scrollEl) scrollEl.scrollTop = 0;
    } catch (err) {
      if (container) {
        container.innerHTML =
          '<div class="empty-state"><p>加载失败：' +
          CM.utils.escapeHtml(err && err.message ? err.message : String(err)) +
          "</p></div>";
      }
    }
  }

  function closeAllPopovers() {
    CM.ui.closeCascadePanel();
  }

  function switchAppMode(nextMode, opts) {
    if (!CM.store.setMode(nextMode, opts)) return;
    if (nextMode !== "practice") {
      CM.ui.resetSinglePracticeTimer();
    }

    if (CM.state.layerDepth === "desk") {
      CM.ui.ensureActiveScopeOrHub(true);
    }

    CM.ui.syncNavModeButtons();
    CM.ui.updateProgressUI();
    CM.ui.renderSidebarFilters();
    CM.ui.renderSubfilterBar();
    CM.ui.renderMainContent();
    const scrollEl = document.getElementById("contentScroll");
    if (scrollEl) scrollEl.scrollTop = 0;
  }

  function jumpToEntryAnchor(entryId) {
    if (!entryId) return;
    const targetItem = CM.state.entryIndex.get(entryId);
    if (!targetItem) {
      CM.utils.showToast("未找到对应条目：" + entryId);
      return;
    }

    // 跨类别跳转（如刷题模式点关联定理，或知识库模式点代表精刷题）：
    // 直接在右侧 Layer 04 详览面板展开，不破坏用户当前刷题/阅读列表
    const isCrossCategory =
      (CM.state.appMode === "practice" && targetItem.category === "knowledge") ||
      (CM.state.appMode === "framework" && targetItem.category === "problem");
    if (isCrossCategory) {
      CM.state.expandedIds.add(entryId);
      if (CM.ui && typeof CM.ui.openLayer4Inspector === "function") {
        CM.ui.openLayer4Inspector(entryId, "inspector");
      }
      CM.utils.showToast(
        targetItem.category === "knowledge"
          ? "已在右侧栏打开关联定理"
          : "已在右侧栏打开配套例题"
      );
      return;
    }

    const filtered = CM.filter.getFilteredEntries();
    let idx = filtered.findIndex(function (x) {
      return x.id === entryId;
    });
    if (idx === -1) {
      // 若当前筛选阶段/搜索/标签过滤掉了锚点条目，先切回全部后再定位
      CM.state.selectedStage = "all";
      CM.state.statusFilter = "all";
      CM.state.selectedType = "all";
      CM.state.problemTierScope = "all";
      CM.state.selectedDiff = "all";
      CM.state.selectedTag = "all";
      CM.state.searchQuery = "";
      const sInput = document.getElementById("searchInput");
      if (sInput) sInput.value = "";
      CM.ui.renderSidebarFilters();
      CM.ui.renderSubfilterBar();
      const refreshed = CM.filter.getFilteredEntries();
      idx = refreshed.findIndex(function (x) {
        return x.id === entryId;
      });
    }
    if (idx === -1) {
      // 跨章/跨专题直达：使用聚焦态定位并保留返回原范围能力
      if (CM.ui && typeof CM.ui.savePreFocusScopeIfNeeded === "function") {
        CM.ui.savePreFocusScopeIfNeeded();
      }
      CM.state.focusedEntryId = entryId;
      CM.state.currentPage = 1;
      CM.state.expandedIds.add(entryId);
      CM.ui.renderSidebarFilters();
      CM.ui.renderSubfilterBar();
      CM.ui.renderMainContent();
      if (CM.ui && typeof CM.ui.openLayer4Inspector === "function") {
        CM.ui.openLayer4Inspector(entryId, "inspector");
      }
      CM.utils.showToast("已跨章定位至 " + entryId + "（可随时返回原范围）");
      return;
    }
    CM.state.currentPage = Math.floor(idx / CM.state.pageSize) + 1;
    CM.state.expandedIds.add(entryId);
    CM.ui.renderMainContent();
    setTimeout(function () {
      const targetCard = document.querySelector('.entry-item[data-entry-id="' + CSS.escape(entryId) + '"]');
      if (targetCard) {
        targetCard.scrollIntoView({ behavior: "smooth", block: "center" });
        targetCard.classList.remove("is-flash-target");
        void targetCard.offsetWidth;
        targetCard.classList.add("is-flash-target");
      }
    }, 30);
  }

  function advanceSinglePracticeAfterMark(curId, markFn) {
    if (!curId) return;
    markFn(curId);
    const nextList = CM.filter.getFilteredEntries();
    const stillAtSameSlot = nextList[CM.state.singleIndex] && nextList[CM.state.singleIndex].id === curId;
    if (stillAtSameSlot) {
      CM.state.singleIndex++;
    }
    CM.ui.renderMainContent();
  }

  function bindEvents() {
    // 1. 双科切换
    document.getElementById("subjectSwitcher").addEventListener("click", function (e) {
      const btn = e.target.closest("[data-subject]");
      if (!btn) return;
      switchSubject(btn.getAttribute("data-subject"));
    });

    // 2. 搜索（防抖 160ms）
    const searchInput = document.getElementById("searchInput");
    const triggerSearch = CM.utils.debounce(function (val) {
      CM.state.focusedEntryId = null;
      CM.state.searchQuery = val;
      CM.state.currentPage = 1;
      CM.ui.renderSidebarFilters();
      if (val && val.trim() && CM.state.layerDepth === "hub") {
        CM.ui.setLayerDepth("desk");
      } else {
        CM.ui.renderMainContent();
      }
    }, 160);

    if (searchInput) {
      searchInput.addEventListener("input", function () {
        triggerSearch(searchInput.value);
      });
    }
    document.getElementById("searchClearBtn").addEventListener("click", function () {
      if (searchInput) searchInput.value = "";
      CM.state.focusedEntryId = null;
      CM.state.searchQuery = "";
      CM.state.currentPage = 1;
      CM.ui.renderSidebarFilters();
      if (CM.state.layerDepth !== "desk" || CM.ui.ensureActiveScopeOrHub(false)) {
        CM.ui.renderMainContent();
      }
    });

    // 3. 点击空白收起级联浮板（捕获阶段标记 rail 内点击，防止重绘 innerHTML 剥离 e.target 导致误关）
    const saoRailEl = document.getElementById("saoActionRail");
    const railClickEvents = typeof WeakSet !== "undefined" ? new WeakSet() : null;
    if (saoRailEl && railClickEvents) {
      saoRailEl.addEventListener("click", function (e) {
        railClickEvents.add(e);
      }, true);
    }
    document.addEventListener("click", function (e) {
      if ((railClickEvents && railClickEvents.has(e)) || (e.target && e.target.closest && e.target.closest("#saoActionRail"))) {
        return;
      }
      CM.ui.closeCascadePanel();
    });

    // 4. 筛选弹出面板内重置 & 已选筛选回显条清除
    document.getElementById("resetPopoverFiltersBtn").addEventListener("click", function () {
      CM.store.resetFilters("popover");
      CM.ui.renderSidebarFilters();
      if (CM.state.layerDepth !== "desk" || CM.ui.ensureActiveScopeOrHub(false)) {
        CM.ui.renderMainContent();
      }
    });

    document.getElementById("activeFiltersBar").addEventListener("click", function (e) {
      const chapBtn = e.target.closest("[data-focus-chapter]");
      if (chapBtn) {
        const slug = chapBtn.getAttribute("data-focus-chapter");
        switchAppMode("book", { selectedChap: slug || "all" });
        return;
      }
      const fwTopicBtn = e.target.closest("[data-framework-topic]");
      if (fwTopicBtn) {
        switchAppMode("framework", { selectedTopic: fwTopicBtn.getAttribute("data-framework-topic") || "all" });
        return;
      }

      const btn = e.target.closest("[data-clear-filter]");
      if (!btn) return;
      const which = btn.getAttribute("data-clear-filter");
      const prevFocusId = CM.state.focusedEntryId;
      if (which === "focus" || which === "all") CM.state.focusedEntryId = null;
      if (which === "status" || which === "all") CM.state.statusFilter = "all";
      if (which === "search" || which === "all") {
        CM.state.searchQuery = "";
        if (searchInput) searchInput.value = "";
      }
      if (which === "source" || which === "all") CM.state.selectedSource = "all";
      if (which === "type" || which === "all") CM.state.selectedType = "all";
      if (which === "diff" || which === "all") CM.state.selectedDiff = "all";
      if (which === "v3levels" || which === "all") CM.state.selectedDiffLevels = [];
      if (which === "tag" || which === "all") CM.state.selectedTag = "all";
      if (which === "method" || which === "all") CM.state.selectedMethodTag = "all";
      if (which === "kp" || which === "all") {
        CM.state.selectedKp = "all";
        CM.state.includeSecondaryKp = false;
      }
      CM.state.currentPage = 1;
      CM.state.singleIndex = 0;

      let canStayDesk = CM.state.layerDepth !== "desk";
      if (CM.state.layerDepth === "desk") {
        if ((which === "focus" || which === "all") && prevFocusId) {
          canStayDesk = CM.ui.restoreScopeAfterFocus(prevFocusId, which === "all");
        } else {
          canStayDesk = CM.ui.ensureActiveScopeOrHub(false);
        }
      }
      CM.ui.syncNavModeButtons();
      CM.ui.renderSidebarFilters();
      CM.ui.renderSubfilterBar();
      if (canStayDesk) {
        CM.ui.renderMainContent();
      }
    });

    // 5. 全局快捷键 + 沉浸单题流键盘控制
    document.addEventListener("keydown", function (e) {
      if (window.ColumnMathPortal && typeof window.ColumnMathPortal.isOpen === "function" && window.ColumnMathPortal.isOpen()) {
        return;
      }
      const tag = document.activeElement ? document.activeElement.tagName : "";
      const isEditing = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";

      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        CM.ui.openCascadePanel("railPanelFilter");
        if (searchInput) searchInput.focus();
        return;
      }

      if (e.key === "Escape") {
        const lvBanner = document.getElementById("saoLevelUpBanner");
        if (lvBanner && lvBanner.classList.contains("is-show")) {
          lvBanner.classList.remove("is-show");
          lvBanner.setAttribute("aria-hidden", "true");
        }
        const openModals = document.querySelectorAll(".modal-backdrop.open");
        if (openModals.length > 0) {
          openModals.forEach(function (m) {
            m.classList.remove("open");
          });
          CM.utils.playSaoSfx("back");
          return;
        }
        if (CM.state.activeCascadePanel) {
          CM.ui.closeCascadePanel();
          CM.utils.playSaoSfx("back");
          return;
        }
        if (CM.state.layer4Open) {
          CM.ui.closeLayer4Drawer();
          CM.utils.playSaoSfx("back");
          return;
        }
        if (CM.state.focusedEntryId) {
          const prevFocused = CM.state.focusedEntryId;
          CM.state.focusedEntryId = null;
          CM.ui.restoreScopeAfterFocus(prevFocused, true);
          CM.ui.syncNavModeButtons();
          CM.ui.renderSidebarFilters();
          CM.ui.renderSubfilterBar();
          CM.ui.renderMainContent();
          CM.utils.showToast("已退出单条定位");
          return;
        }
        if (CM.state.layerDepth === "desk") {
          CM.ui.setLayerDepth("hub");
          CM.utils.playSaoSfx("back");
        }
        return;
      }

      if (isEditing) return;

      // 模式一「沉浸单题流」全键盘流（无弹窗遮挡时直接生效）
      const anyOpenModal = document.querySelector(".modal-backdrop.open");
      if (!anyOpenModal && CM.state.appMode === "practice" && CM.state.practiceLayout === "single") {
        const cardEl = document.querySelector("#cardsContainer .entry-item");
        const curId = cardEl ? cardEl.getAttribute("data-entry-id") : null;
        const curItem = curId ? CM.state.entryIndex.get(curId) : null;

        if (e.code === "Space") {
          e.preventDefault();
          if (cardEl && curItem) CM.ui.toggleCardProof(cardEl, curItem);
          return;
        }
        if (!e.ctrlKey && !e.metaKey && !e.altKey && e.key.toLowerCase() === "h") {
          e.preventDefault();
          if (cardEl && curItem && curItem.hint) CM.ui.toggleCardHint(cardEl, curItem);
          return;
        }
        if (e.key === "1" && curId) {
          e.preventDefault();
          advanceSinglePracticeAfterMark(curId, CM.ui.applyMarkMastered);
          return;
        }
        if (e.key === "2" && curId) {
          e.preventDefault();
          advanceSinglePracticeAfterMark(curId, CM.ui.applyMarkReview);
          return;
        }
        if (e.key === "ArrowLeft") {
          e.preventDefault();
          if (CM.state.singleIndex > 0) {
            CM.state.singleIndex--;
            CM.ui.renderMainContent();
          }
          return;
        }
        if (e.key === "ArrowRight" || (!e.ctrlKey && !e.metaKey && !e.altKey && e.key.toLowerCase() === "n")) {
          e.preventDefault();
          const totalFiltered = CM.filter.getFilteredEntries().length;
          if (CM.state.singleIndex < totalFiltered - 1) {
            CM.state.singleIndex++;
            CM.ui.renderMainContent();
          }
          return;
        }
      }

      if (e.key === "/") {
        e.preventDefault();
        CM.ui.openCascadePanel("railPanelFilter");
        if (searchInput) searchInput.focus();
      }
    });

    // 6. 三模式切换（刷题 / 知识库 / 融合书本）& 全局状态药丸
    document.getElementById("appModeSwitcher").addEventListener("click", function (e) {
      const btn = e.target.closest("[data-app-mode]");
      if (!btn) return;
      switchAppMode(btn.getAttribute("data-app-mode"));
    });

    document.getElementById("statusPillsBar").addEventListener("click", function (e) {
      const btn = e.target.closest("[data-status-filter]");
      if (!btn) return;
      CM.utils.playSaoSfx("select");
      CM.state.focusedEntryId = null;
      CM.state.statusFilter = btn.getAttribute("data-status-filter") || "all";
      CM.state.currentPage = 1;
      CM.state.singleIndex = 0;
      CM.ui.syncNavModeButtons();
      CM.ui.renderSidebarFilters();
      if (CM.state.statusFilter !== "all") {
        CM.ui.closeCascadePanel();
        CM.ui.setLayerDepth("desk");
      } else if (CM.state.layerDepth === "desk") {
        if (CM.ui.ensureActiveScopeOrHub(false)) {
          CM.ui.renderMainContent();
        }
      } else {
        CM.ui.closeCascadePanel();
      }
    });

    const bookQuickBar = document.getElementById("bookTypeQuickBar");
    if (bookQuickBar) {
      bookQuickBar.addEventListener("click", function (e) {
        const btn = e.target.closest("[data-book-type]");
        if (!btn) return;
        const nextType = btn.getAttribute("data-book-type") || "all";
        const res = CM.store.setFilter("selectedType", nextType);
        if (!res.applied) return;
        if (res.note) CM.utils.showToast(res.note);
        CM.ui.renderSidebarFilters();
        if (nextType !== "all" && CM.state.layerDepth !== "desk") {
          CM.ui.closeCascadePanel();
          CM.ui.setLayerDepth("desk");
        } else {
          CM.ui.renderMainContent();
        }
      });
    }

    const pnavToggle = document.getElementById("practiceNavToggle");
    if (pnavToggle) {
      pnavToggle.addEventListener("click", function (e) {
        const btn = e.target.closest("[data-pnav]");
        if (!btn) return;
        if (!CM.store.setPracticeNavBy(btn.getAttribute("data-pnav"))) return;
        if (CM.state.layerDepth === "desk") {
          CM.ui.ensureActiveScopeOrHub(true);
        } else {
          CM.ui.renderLayer1Hub();
        }
        CM.ui.renderSidebarFilters();
        CM.ui.renderSubfilterBar();
        CM.ui.renderMainContent();
      });
    }

    const playoutToggle = document.getElementById("practiceLayoutToggle");
    if (playoutToggle) {
      playoutToggle.addEventListener("click", function (e) {
        const btn = e.target.closest("[data-playout]");
        if (!btn) return;
        const nextLayout = btn.getAttribute("data-playout");
        if (!CM.store.setPracticeLayout(nextLayout)) return;
        if (nextLayout !== "single") {
          CM.ui.resetSinglePracticeTimer();
        }
        CM.ui.renderMainContent();
      });
    }

    // 7. 来源 / 类型 / 难度（严格受当前模式白名单约束，绝不隐式强切模式）
    document.getElementById("sourcePillsContainer").addEventListener("click", function (e) {
      const btn = e.target.closest("[data-source-filter]");
      if (!btn) return;
      const res = CM.store.setFilter("selectedSource", btn.getAttribute("data-source-filter"));
      if (!res.applied) {
        if (res.note) CM.utils.showToast(res.note);
        return;
      }
      CM.ui.renderSidebarFilters();
      CM.ui.renderMainContent();
    });

    document.getElementById("typePillsContainer").addEventListener("click", function (e) {
      const btn = e.target.closest("[data-type-filter]");
      if (!btn) return;
      const res = CM.store.setFilter("selectedType", btn.getAttribute("data-type-filter"));
      if (!res.applied) {
        if (res.note) CM.utils.showToast(res.note);
        return;
      }
      if (res.note) CM.utils.showToast(res.note);
      CM.ui.renderSidebarFilters();
      CM.ui.renderMainContent();
    });

    const tierPillsEl = document.getElementById("tierPillsContainer");
    if (tierPillsEl) {
      tierPillsEl.addEventListener("click", function (e) {
        const btn = e.target.closest("[data-tier-scope]");
        if (!btn) return;
        CM.store.setProblemTierScope(btn.getAttribute("data-tier-scope"));
        CM.ui.renderSidebarFilters();
        CM.ui.renderMainContent();
      });
    }

    document.getElementById("diffPillsContainer").addEventListener("click", function (e) {
      const btn = e.target.closest("[data-diff-filter]");
      if (!btn) return;
      const res = CM.store.setFilter("selectedDiff", btn.getAttribute("data-diff-filter"));
      if (!res.applied) {
        if (res.note) CM.utils.showToast(res.note);
        return;
      }
      if (res.note) CM.utils.showToast(res.note);
      CM.ui.renderSidebarFilters();
      CM.ui.renderMainContent();
    });

    // 8. 分册 / 章节 / 专题 / 逻辑阶段（自动退出单条定位）
    document.getElementById("volTabsContainer").addEventListener("click", function (e) {
      const btn = e.target.closest("[data-vol-filter]");
      if (!btn) return;
      CM.state.focusedEntryId = null;
      CM.state.selectedVol = btn.getAttribute("data-vol-filter");
      CM.state.selectedChap = "all";
      CM.state.selectedSec = "all";
      CM.state.currentPage = 1;
      CM.state.singleIndex = 0;
      CM.ui.renderSidebarFilters();
      CM.ui.renderSubfilterBar();
      CM.ui.renderMainContent();
    });

    document.getElementById("chapterListContainer").addEventListener("click", function (e) {
      const topicBtn = e.target.closest("[data-topic-filter]");
      if (topicBtn) {
        CM.utils.playSaoSfx("select");
        CM.state.focusedEntryId = null;
        CM.state.preFocusScope = null;
        CM.state.selectedTopic = topicBtn.getAttribute("data-topic-filter") || "all";
        CM.state.selectedStage = "all";
        CM.state.selectedKp = "all";
        CM.state.includeSecondaryKp = false;
        CM.state.selectedMethodTag = "all";
        CM.state.kpBarExpanded = false;
        CM.state.currentPage = 1;
        CM.state.singleIndex = 0;
        CM.filter.invalidateFilterCache();
        CM.ui.renderSidebarFilters();
        CM.ui.renderSubfilterBar();
        CM.ui.closeCascadePanel();
        CM.ui.setLayerDepth("desk");
        const scrollEl = document.getElementById("contentScroll");
        if (scrollEl) scrollEl.scrollTop = 0;
        closeMobileSidebar();
        return;
      }

      const btn = e.target.closest("[data-chap-filter]");
      if (!btn) return;
      CM.utils.playSaoSfx("select");
      CM.state.focusedEntryId = null;
      CM.state.preFocusScope = null;
      CM.state.selectedChap = btn.getAttribute("data-chap-filter");
      CM.state.selectedSec = "all";
      CM.state.currentPage = 1;
      CM.state.singleIndex = 0;
      CM.ui.renderSidebarFilters();
      CM.ui.renderSubfilterBar();
      CM.ui.closeCascadePanel();
      CM.ui.setLayerDepth("desk");
      const scrollEl = document.getElementById("contentScroll");
      if (scrollEl) scrollEl.scrollTop = 0;
      closeMobileSidebar();
    });

    document.getElementById("subfilterBar").addEventListener("click", function (e) {
      const moreBtn = e.target.closest("[data-toggle-kp-more]");
      if (moreBtn) {
        CM.state.kpBarExpanded = !CM.state.kpBarExpanded;
        CM.ui.renderSubfilterBar();
        return;
      }

      const kpBtn = e.target.closest("[data-kp-filter]");
      if (kpBtn) {
        CM.utils.playSaoSfx("select");
        CM.state.selectedKp = kpBtn.getAttribute("data-kp-filter") || "all";
        CM.state.currentPage = 1;
        CM.state.singleIndex = 0;
        CM.filter.invalidateFilterCache();
        CM.ui.renderSidebarFilters();
        CM.ui.renderSubfilterBar();
        CM.ui.renderMainContent();
        const scrollEl = document.getElementById("contentScroll");
        if (scrollEl) scrollEl.scrollTop = 0;
        return;
      }

      const stBtn = e.target.closest("[data-stage-filter]");
      if (stBtn) {
        CM.state.selectedStage = stBtn.getAttribute("data-stage-filter") || "all";
        CM.state.selectedKp = "all";
        CM.state.kpBarExpanded = false;
        CM.state.currentPage = 1;
        CM.state.singleIndex = 0;
        CM.filter.invalidateFilterCache();
        CM.ui.renderSidebarFilters();
        CM.ui.renderSubfilterBar();
        CM.ui.renderMainContent();
        const scrollEl = document.getElementById("contentScroll");
        if (scrollEl) scrollEl.scrollTop = 0;
        return;
      }

      const btn = e.target.closest("[data-sec-filter]");
      if (!btn) return;
      CM.state.selectedSec = btn.getAttribute("data-sec-filter");
      CM.state.currentPage = 1;
      CM.state.singleIndex = 0;
      CM.ui.renderSidebarFilters();
      CM.ui.renderSubfilterBar();
      CM.ui.renderMainContent();
      const scrollEl = document.getElementById("contentScroll");
      if (scrollEl) scrollEl.scrollTop = 0;
    });

    // 8B. 知识库骨架图锚点、跨模块桥梁、v3 阶梯难度/手法控制、刷题分层速筛 & 跨模式一键直达
    document.getElementById("chapterOverviewContainer").addEventListener("click", function (e) {
      const presetBtn = e.target.closest("[data-v3-preset]");
      if (presetBtn) {
        const key = presetBtn.getAttribute("data-v3-preset");
        const found = (CM.cfg.V3_STAGE_PRESETS || []).find(function (p) { return p.key === key; });
        CM.state.selectedDiffLevels = found ? found.levels.slice() : [];
        CM.state.currentPage = 1;
        CM.state.singleIndex = 0;
        CM.filter.invalidateFilterCache();
        CM.ui.renderSidebarFilters();
        CM.ui.renderMainContent();
        return;
      }
      const lvBtn = e.target.closest("[data-v3-level]");
      if (lvBtn) {
        const lv = lvBtn.getAttribute("data-v3-level");
        const arr = Array.isArray(CM.state.selectedDiffLevels) ? CM.state.selectedDiffLevels.slice() : [];
        const idx = arr.indexOf(lv);
        if (idx === -1) arr.push(lv);
        else arr.splice(idx, 1);
        CM.state.selectedDiffLevels = arr;
        CM.state.currentPage = 1;
        CM.state.singleIndex = 0;
        CM.filter.invalidateFilterCache();
        CM.ui.renderSidebarFilters();
        CM.ui.renderMainContent();
        return;
      }
      const varBtn = e.target.closest("[data-v3-toggle-variants]");
      if (varBtn) {
        CM.state.showVariantsInList = !CM.state.showVariantsInList;
        CM.state.currentPage = 1;
        CM.state.singleIndex = 0;
        CM.filter.invalidateFilterCache();
        CM.ui.renderSidebarFilters();
        CM.ui.renderMainContent();
        return;
      }
      const secBtn = e.target.closest("[data-v3-toggle-secondary]");
      if (secBtn) {
        CM.state.includeSecondaryKp = !CM.state.includeSecondaryKp;
        CM.state.currentPage = 1;
        CM.state.singleIndex = 0;
        CM.filter.invalidateFilterCache();
        CM.ui.renderSidebarFilters();
        CM.ui.renderMainContent();
        return;
      }
      const mBtn = e.target.closest("[data-method-tag]");
      if (mBtn) {
        const mt = mBtn.getAttribute("data-method-tag") || "all";
        CM.state.selectedMethodTag = CM.state.selectedMethodTag === mt && mt !== "all" ? "all" : mt;
        CM.state.currentPage = 1;
        CM.state.singleIndex = 0;
        CM.filter.invalidateFilterCache();
        CM.ui.renderSidebarFilters();
        CM.ui.renderMainContent();
        return;
      }
      const tierBtn = e.target.closest("[data-tier-scope]");
      if (tierBtn) {
        CM.store.setProblemTierScope(tierBtn.getAttribute("data-tier-scope"));
        CM.ui.renderSidebarFilters();
        CM.ui.renderMainContent();
        return;
      }
      const skelBtn = e.target.closest("[data-skel-jump]");
      if (skelBtn) {
        jumpToEntryAnchor(skelBtn.getAttribute("data-skel-jump"));
        return;
      }
      const jumpTopicBtn = e.target.closest("[data-jump-topic]");
      if (jumpTopicBtn) {
        CM.state.focusedEntryId = null;
        CM.state.selectedTopic = jumpTopicBtn.getAttribute("data-jump-topic") || "all";
        CM.state.selectedStage = "all";
        CM.state.selectedKp = "all";
        CM.state.includeSecondaryKp = false;
        CM.state.selectedMethodTag = "all";
        CM.state.kpBarExpanded = false;
        CM.state.currentPage = 1;
        CM.filter.invalidateFilterCache();
        CM.ui.renderSidebarFilters();
        CM.ui.renderSubfilterBar();
        CM.ui.renderMainContent();
        const scrollEl = document.getElementById("contentScroll");
        if (scrollEl) scrollEl.scrollTop = 0;
        return;
      }
      const pracBtn = e.target.closest("[data-practice-topic]");
      if (pracBtn) {
        switchAppMode("practice", {
          practiceNavBy: "topic",
          practiceLayout: "list",
          selectedTopic: pracBtn.getAttribute("data-practice-topic") || "all"
        });
        CM.utils.showToast("已切至本专题刷题");
        return;
      }
      const fwBtn = e.target.closest("[data-framework-topic]");
      if (fwBtn) {
        switchAppMode("framework", {
          selectedTopic: fwBtn.getAttribute("data-framework-topic") || "all"
        });
        CM.utils.showToast("已切至知识库");
      }
    });

    function persistV3Override(entryId, patchObj) {
      const item = CM.state.entryIndex.get(entryId);
      if (!item) return;
      const subj = item.subject || CM.state.activeSubject;
      const cur = Object.assign({}, (CM.state.v3Overrides && CM.state.v3Overrides[entryId]) || {}, patchObj, {
        subject: subj,
        updatedAt: new Date().toISOString()
      });
      if (!CM.state.v3Overrides) CM.state.v3Overrides = {};
      CM.state.v3Overrides[entryId] = cur;
      try {
        localStorage.setItem(CM.cfg.V3_OVERRIDES_STORAGE_KEY, JSON.stringify(CM.state.v3Overrides));
      } catch (err) {}

      // 立即更新内存条目并刷新视图
      const ds = CM.state.datasets[subj];
      if (patchObj.difficulty_level) {
        item.difficulty_level = patchObj.difficulty_level;
        item.difficulty = patchObj.difficulty_level === "L1" || patchObj.difficulty_level === "L2" ? "基础" : (patchObj.difficulty_level === "L3" ? "强化" : "压轴");
      }
      if (patchObj.primary_kp && ds && ds.kpMap && ds.kpMap.has(patchObj.primary_kp)) {
        const kpi = ds.kpMap.get(patchObj.primary_kp);
        item.primary_kp = kpi.kp_id;
        item.kpCode = kpi.code;
        item.kpTitle = kpi.title;
        item.topicId = kpi.topic_id;
        item.topicStageIdx = kpi.stage_idx;
      }
      CM.filter.invalidateFilterCache();
      CM.ui.renderSidebarFilters();
      CM.ui.renderSubfilterBar();
      CM.ui.renderMainContent();

      // 桌面端自动写回 user_data/v3_overrides.json 并同步 SSOT
      if (CM.state.desktopServerMode || /^https?:\/\/(127\.0\.0\.1|localhost)/.test(window.location.origin || "")) {
        fetch("/api/v3_overrides", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(Object.assign({ id: entryId, subject: subj, sync_ssot: true }, patchObj))
        })
          .then(function (r) { return r.json(); })
          .then(function () {
            CM.utils.showToast("已保存修改");
          })
          .catch(function () {
            CM.utils.showToast("已保存到本地浏览器");
          });
      } else {
        CM.utils.showToast("已保存到本地浏览器");
      }
    }

    // 9A. 刷题模式展开后回跳知识库 + 同源母题直达 + v3 变式组/手法/微调 + 沉浸单题流控制
    document.getElementById("cardsContainer").addEventListener("change", function (e) {
      const kpSel = e.target.closest('[data-action="v3-override-kp"]');
      if (kpSel && kpSel.value) {
        const eid = kpSel.getAttribute("data-id");
        if (eid) persistV3Override(eid, { primary_kp: kpSel.value });
      }
    });
    document.getElementById("cardsContainer").addEventListener("click", function (e) {
      const ovLvBtn = e.target.closest('[data-action="v3-override-level"]');
      if (ovLvBtn) {
        const eid = ovLvBtn.getAttribute("data-id");
        const lv = ovLvBtn.getAttribute("data-level");
        if (eid && lv) persistV3Override(eid, { difficulty_level: lv });
        return;
      }
      const varDrawBtn = e.target.closest('[data-action="toggle-variants-drawer"]');
      if (varDrawBtn) {
        const eid = varDrawBtn.getAttribute("data-id");
        if (eid) {
          if (CM.state.openVariantGroups.has(eid)) CM.state.openVariantGroups.delete(eid);
          else CM.state.openVariantGroups.add(eid);
          CM.ui.renderMainContent();
        }
        return;
      }
      const mTagBtn = e.target.closest("[data-method-tag]");
      if (mTagBtn) {
        const mt = mTagBtn.getAttribute("data-method-tag");
        if (mt) {
          CM.state.selectedMethodTag = CM.state.selectedMethodTag === mt ? "all" : mt;
          CM.state.currentPage = 1;
          CM.filter.invalidateFilterCache();
          CM.ui.renderSidebarFilters();
          CM.ui.renderMainContent();
        }
        return;
      }
      const jumpEntryBtn = e.target.closest("[data-jump-entry]");
      if (jumpEntryBtn) {
        const targetId = jumpEntryBtn.getAttribute("data-jump-entry");
        if (targetId) {
          if (CM.state.appMode === "practice" && CM.state.practiceLayout === "single") {
            CM.store.setPracticeLayout("list");
          }
          jumpToEntryAnchor(targetId);
        }
        return;
      }
      const fwBtn = e.target.closest("[data-framework-topic]");
      if (fwBtn) {
        switchAppMode("framework", {
          selectedTopic: fwBtn.getAttribute("data-framework-topic") || "all"
        });
        CM.utils.showToast("已切至知识库");
        return;
      }
      if (CM.state.appMode !== "practice" || CM.state.practiceLayout !== "single") return;

      if (e.target.closest("#singleTimerToggleBtn")) {
        CM.ui.toggleSinglePracticeTimer();
        return;
      }
      if (e.target.closest("#singleTimerResetBtn")) {
        CM.ui.resetSinglePracticeTimer();
        const disp = document.getElementById("singleTimerDisplay");
        if (disp) disp.textContent = "00:00";
        const btn = document.getElementById("singleTimerToggleBtn");
        if (btn) btn.textContent = "计时自测";
        return;
      }
      if (e.target.closest("#singlePrevBtn")) {
        if (CM.state.singleIndex > 0) {
          CM.state.singleIndex--;
          CM.ui.renderMainContent();
        }
        return;
      }
      if (e.target.closest("#singleNextBtn")) {
        CM.state.singleIndex++;
        CM.ui.renderMainContent();
        return;
      }
      if (e.target.closest("#singleToggleProofBtn")) {
        const cardEl = document.querySelector("#cardsContainer .entry-item");
        const curId = cardEl ? cardEl.getAttribute("data-entry-id") : null;
        const curItem = curId ? CM.state.entryIndex.get(curId) : null;
        if (cardEl && curItem) CM.ui.toggleCardProof(cardEl, curItem);
        return;
      }
      if (e.target.closest("#singleMasterNextBtn")) {
        const cardEl = document.querySelector("#cardsContainer .entry-item");
        const curId = cardEl ? cardEl.getAttribute("data-entry-id") : null;
        advanceSinglePracticeAfterMark(curId, CM.ui.applyMarkMastered);
        return;
      }
      if (e.target.closest("#singleReviewNextBtn")) {
        const cardEl = document.querySelector("#cardsContainer .entry-item");
        const curId = cardEl ? cardEl.getAttribute("data-entry-id") : null;
        advanceSinglePracticeAfterMark(curId, CM.ui.applyMarkReview);
      }
    });

    // 9. 条目流与个人笔记 Ctrl+V 贴图交互
    ["cardsContainer"].forEach(function (cid) {
      const el = document.getElementById(cid);
      if (!el) return;
      el.addEventListener("click", CM.ui.handleCardInteraction);
      el.addEventListener("input", function (e) {
        const ta = e.target.closest("[data-note-input]");
        if (!ta) return;
        const id = ta.getAttribute("data-note-input");
        CM.ui.handleNoteInputDebounced(id, ta.value, ta.closest(".entry-item"));
      });
      el.addEventListener("paste", function (e) {
        const ta = e.target.closest("[data-note-input]");
        if (!ta) return;
        CM.storage.handleNoteImagePaste(
          e,
          ta.getAttribute("data-note-input"),
          ta.closest(".entry-item"),
          "已粘贴笔记附图（点击可放大）"
        );
      });
    });

    const noteImgInput = document.getElementById("noteImageFileInput");
    if (noteImgInput) {
      noteImgInput.addEventListener("change", function () {
        const file = noteImgInput.files && noteImgInput.files[0];
        const entryId = CM.state.pendingNoteImageEntryId;
        CM.state.pendingNoteImageEntryId = null;
        noteImgInput.value = "";
        if (!file || !entryId) return;
        CM.storage.compressImageBlobToDataUrl(file, 1400, 0.84)
          .then(function (dataUrl) {
            CM.storage.attachImageToNote(entryId, dataUrl, null);
            CM.utils.showToast("已插入笔记附图（点击可放大）");
          })
          .catch(function () {
            CM.utils.showToast("插入图片失败");
          });
      });
    }

    // 10. 顶栏「展开」
    const expandAllBtn = document.getElementById("toggleExpandAllBtn");
    expandAllBtn.addEventListener("click", function () {
      CM.state.expandAllOnPage = !CM.state.expandAllOnPage;
      if (!CM.state.expandAllOnPage) CM.state.expandedIds.clear();
      expandAllBtn.textContent = CM.state.expandAllOnPage ? "全部收起" : "全部展开";
      CM.ui.renderMainContent();
    });

    // 11. ··· 菜单项：仪表盘 / 打印 / PDF 目录设置 / 主题 / 导出 / 导入
    document.getElementById("openDashboardBtn").addEventListener("click", function () {
      closeAllPopovers();
      CM.ui.openDashboardModal();
    });
    const openNotationBtn = document.getElementById("openNotationModalBtn");
    if (openNotationBtn) {
      openNotationBtn.addEventListener("click", function () {
        closeAllPopovers();
        CM.ui.openNotationModal();
      });
    }
    const notationModalBody = document.getElementById("notationModalBody");
    if (notationModalBody) {
      notationModalBody.addEventListener("click", function (e) {
        if (CM.ui && typeof CM.ui.handleNotationModalClick === "function") {
          CM.ui.handleNotationModalClick(e);
        }
      });
    }
    const topLvPill = document.getElementById("workbenchLevelPill");
    if (topLvPill) topLvPill.addEventListener("click", CM.ui.openDashboardModal);

    document.getElementById("dashboardModalBody").addEventListener("click", function (e) {
      if (CM.ui && typeof CM.ui.handleDashboardModalClick === "function") {
        CM.ui.handleDashboardModalClick(e);
      }
    });

    document.getElementById("printCurrentBtn").addEventListener("click", function () {
      closeAllPopovers();
      CM.storage.triggerPrint(false);
    });

    document.getElementById("openPdfSettingBtn").addEventListener("click", function () {
      closeAllPopovers();
      CM.ui.openPdfSettingModal();
    });

    // 壁纸与透明度设置（由 storage_sync 模块统一绑定）
    CM.storage.bindWallpaperControls();

    const replayBootBtn = document.getElementById("replayBootAnimBtn");
    if (replayBootBtn) {
      replayBootBtn.addEventListener("click", function () {
        closeAllPopovers();
        if (window.ColumnMathBoot && typeof window.ColumnMathBoot.replay === "function") {
          window.ColumnMathBoot.replay();
        }
      });
    }

    const openSaoBtn = document.getElementById("openSaoPortalBtn");
    if (openSaoBtn) {
      openSaoBtn.addEventListener("click", function () {
        closeAllPopovers();
        if (window.ColumnMathPortal && typeof window.ColumnMathPortal.open === "function") {
          window.ColumnMathPortal.open({ step: 1 });
        }
      });
    }

    const toggleBgmBtn = document.getElementById("togglePortalBgmBtn");
    if (toggleBgmBtn) {
      toggleBgmBtn.addEventListener("click", function () {
        closeAllPopovers();
        if (window.ColumnMathAudio && typeof window.ColumnMathAudio.toggleWorkspaceBgm === "function") {
          const isOn = window.ColumnMathAudio.toggleWorkspaceBgm();
          CM.utils.showToast(isOn ? "背景音乐已开启" : "背景音乐已关闭");
        }
      });
    }

    const toggleSfxBtn = document.getElementById("toggleSfxBtn");
    if (toggleSfxBtn) {
      toggleSfxBtn.addEventListener("click", function () {
        closeAllPopovers();
        if (window.ColumnMathAudio && typeof window.ColumnMathAudio.toggleSfx === "function") {
          const isOn = window.ColumnMathAudio.toggleSfx();
          CM.utils.showToast(isOn ? "界面音效已开启" : "界面音效已关闭");
        }
      });
    }

    const toggleAutoBootBtn = document.getElementById("toggleAutoBootBtn");
    const syncAutoBootLabel = function () {
      if (!toggleAutoBootBtn || !window.ColumnMathBoot) return;
      const enabled = window.ColumnMathBoot.isAutoEnabled();
      toggleAutoBootBtn.textContent = enabled ? "开场动画：开启" : "开场动画：关闭";
    };
    syncAutoBootLabel();
    if (toggleAutoBootBtn) {
      toggleAutoBootBtn.addEventListener("click", function () {
        if (!window.ColumnMathBoot) return;
        const next = !window.ColumnMathBoot.isAutoEnabled();
        window.ColumnMathBoot.setAutoEnabled(next);
        syncAutoBootLabel();
        CM.utils.showToast(next ? "已开启开场动画" : "已关闭开场动画");
      });
    }

    document.getElementById("exportAnkiCurrentBtn").addEventListener("click", function () {
      closeAllPopovers();
      CM.ui.exportCurrentToAnkiTsv();
    });

    // 交互式逻辑图谱弹窗事件（由 graph_engine 模块统一绑定）
    CM.graph.bindGraphEvents();

    document.getElementById("savePdfBaseDirBtn").addEventListener("click", function () {
      const val = document.getElementById("pdfBaseDirInput").value;
      const normalized = CM.store.setPdfBaseDir(val);
      document.getElementById("pdfSettingModal").classList.remove("open");
      CM.ui.renderMainContent();
      CM.utils.showToast("PDF 目录已更新：" + normalized);
    });

    document.getElementById("resetPdfBaseDirBtn").addEventListener("click", function () {
      CM.store.setPdfBaseDir("../");
      document.getElementById("pdfBaseDirInput").value = "../";
      CM.ui.renderMainContent();
      CM.utils.showToast("已恢复默认目录 ../");
    });

    document.getElementById("themeToggleBtn").addEventListener("click", function () {
      closeAllPopovers();
      const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
      const next = CM.store.setTheme(cur === "dark" ? "light" : "dark");
      CM.utils.showToast(next === "dark" ? "深色外观" : "浅色外观");
    });

    document.getElementById("exportDataJsonBtn").addEventListener("click", function () {
      closeAllPopovers();
      if (!CM.state.userProgress.meta) {
        CM.state.userProgress.meta = { updatedAt: Date.now(), lastExportAt: 0, changesSinceExport: 0 };
      }
      CM.state.userProgress.meta.lastExportAt = Date.now();
      CM.state.userProgress.meta.changesSinceExport = 0;
      CM.storage.saveUserProgress(true);

      const payload = typeof CM.storage.buildExportPayload === "function"
        ? CM.storage.buildExportPayload()
        : {
            schema: "fused_math_workbench_v4",
            exportedAt: new Date().toISOString(),
            userProgress: CM.state.userProgress
          };
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "fused_math_workbench_progress.json";
      a.click();
      setTimeout(function () {
        URL.revokeObjectURL(url);
      }, 1000);
      CM.utils.showToast("已导出学习记录");
    });

    const importFileInput = document.getElementById("importFileInput");
    document.getElementById("importDataJsonBtn").addEventListener("click", function () {
      closeAllPopovers();
      if (importFileInput) importFileInput.click();
    });
    if (importFileInput) {
      importFileInput.addEventListener("change", function () {
        const file = importFileInput.files && importFileInput.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = function () {
          try {
            const parsed = JSON.parse(String(reader.result || "{}"));
            const incoming = parsed.userProgress || parsed;
            if (!incoming || typeof incoming !== "object") throw new Error("格式无效");
            const incomingTutorMem = parsed.tutorMemory || (incoming && incoming.tutorMemory) || null;
            CM.storage.openImportModeModal(incoming, file.name, incomingTutorMem);
          } catch (err) {
            CM.utils.showToast("导入失败：JSON 格式无效");
          }
          importFileInput.value = "";
        };
        reader.readAsText(file, "utf-8");
      });
    }

    document.getElementById("confirmImportMergeBtn").addEventListener("click", function () {
      CM.storage.executeImport("merge");
    });
    document.getElementById("confirmImportReplaceBtn").addEventListener("click", function () {
      CM.storage.executeImport("replace");
    });

    // 12. 移动端主控轨 & 模态窗关闭
    const mobileBackdrop = document.getElementById("mobileBackdrop");
    if (mobileBackdrop) mobileBackdrop.addEventListener("click", closeMobileSidebar);

    document.querySelectorAll("[data-close-modal]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const modal = document.getElementById(btn.getAttribute("data-close-modal"));
        if (modal) modal.classList.remove("open");
      });
    });
    document.querySelectorAll(".modal-backdrop").forEach(function (backdrop) {
      backdrop.addEventListener("click", function (e) {
        if (e.target === backdrop) backdrop.classList.remove("open");
      });
    });

    // 13. 分页
    const scrollContainer = document.getElementById("contentScroll");
    document.getElementById("prevPageBtn").addEventListener("click", function () {
      if (CM.state.currentPage > 1) {
        CM.state.currentPage--;
        CM.ui.renderMainContent();
        if (scrollContainer) scrollContainer.scrollTop = 0;
      }
    });
    document.getElementById("nextPageBtn").addEventListener("click", function () {
      CM.state.currentPage++;
      CM.ui.renderMainContent();
      if (scrollContainer) scrollContainer.scrollTop = 0;
    });
    document.getElementById("pageSizeSelect").addEventListener("change", function (e) {
      CM.state.pageSize = Number(e.target.value) || 30;
      CM.state.currentPage = 1;
      CM.ui.renderMainContent();
      if (scrollContainer) scrollContainer.scrollTop = 0;
    });
  }

  function closeMobileSidebar() {
    const rail = document.getElementById("saoActionRail");
    const bd = document.getElementById("mobileBackdrop");
    if (rail) rail.classList.remove("mobile-open");
    if (bd) bd.classList.remove("open");
  }

  window.ColumnMathApp = {
    preloadSubject: function (subjectKey) {
      if (!CM.cfg.SUBJECT_CONFIG[subjectKey] || CM.state.datasets[subjectKey]) return;
      CM.filter.ensureSubjectLoaded(subjectKey).catch(function () {});
    },
    isPortalTargetReady: function (subjectKey, nextMode) {
      return (
        (!CM.cfg.SUBJECT_CONFIG[subjectKey] || CM.state.activeSubject === subjectKey) &&
        (!CM.cfg.VALID_APP_MODES.has(nextMode) || CM.state.appMode === nextMode) &&
        Boolean(CM.state.datasets[CM.state.activeSubject])
      );
    },
    enterFromPortal: async function (subjectKey, nextMode) {
      await runHydrationOnce();
      CM.state.focusedEntryId = null;
      CM.state.statusFilter = "all";
      CM.state.selectedTopic = "all";
      CM.state.selectedChap = "all";
      CM.state.selectedStage = "all";
      CM.state.selectedSec = "all";
      if (CM.cfg.SUBJECT_CONFIG[subjectKey] && CM.state.activeSubject !== subjectKey) {
        await switchSubject(subjectKey);
      } else {
        await CM.filter.ensureSubjectLoaded(CM.state.activeSubject);
      }
      if (CM.cfg.VALID_APP_MODES.has(nextMode) && CM.state.appMode !== nextMode) {
        switchAppMode(nextMode);
      } else {
        CM.ui.syncNavModeButtons();
        CM.ui.updateProgressUI();
        CM.ui.renderSidebarFilters();
        CM.ui.renderSubfilterBar();
      }
      CM.ui.setLayerDepth("hub");
    },
    getMasteryStats: function (subjectKey) {
      const targetSubj = CM.cfg.SUBJECT_CONFIG[subjectKey] ? subjectKey : CM.state.activeSubject;
      const ds = CM.state.datasets[targetSubj];
      const entries = (ds && ds.entries) || [];
      const total = entries.length || 0;
      let mastered = 0;
      for (let i = 0; i < entries.length; i++) {
        if (CM.state.userProgress.status[entries[i].id] === "mastered") mastered++;
      }
      const pct = total > 0 ? Math.round((mastered / total) * 100) : 0;
      const progSnap =
        CM.progression && typeof CM.progression.computeProgressionSnapshot === "function"
          ? CM.progression.computeProgressionSnapshot(false)
          : null;
      return {
        mastered: mastered,
        total: total,
        pct: pct,
        globalLevel: progSnap ? progSnap.level : 1,
        levelPct: progSnap ? progSnap.levelPct : pct,
        inLevelExp: progSnap ? progSnap.inLevelExp : 0,
        inLevelNeed: progSnap ? progSnap.inLevelNeed : 100,
        activeTitleName: progSnap && progSnap.activeTitle ? progSnap.activeTitle.name : "起始之街旅人",
        totalExp: progSnap ? progSnap.totalExp : 0
      };
    }
  };

  /* ==========================================================================
     启动入口
     ========================================================================== */
  let _hydratePromise = null;
  function runHydrationOnce() {
    if (!_hydratePromise) {
      _hydratePromise = CM.storage.hydrateAsyncStorageAndDesktopSync().catch(function () {});
    }
    return _hydratePromise;
  }

  let _initialDataStarted = false;
  async function startDataAndRender() {
    if (_initialDataStarted) return;
    _initialDataStarted = true;
    try {
      await runHydrationOnce();
      if (CM.state.desktopServerMode || /^https?:\/\/(127\.0\.0\.1|localhost)/.test(window.location.origin || "")) {
        try {
          const ovResp = await fetch("/api/v3_overrides");
          if (ovResp.ok) {
            const ovData = await ovResp.json();
            if (ovData && ovData.overrides && typeof ovData.overrides === "object") {
              CM.state.v3Overrides = Object.assign({}, CM.state.v3Overrides || {}, ovData.overrides);
            }
          }
        } catch (err) {}
      }
      await CM.filter.ensureSubjectLoaded(CM.state.activeSubject);
      if (CM.progression && typeof CM.progression.syncLevelBaselineSilently === "function") {
        CM.progression.syncLevelBaselineSilently();
      }
      CM.ui.updateProgressUI();
      CM.ui.renderSidebarFilters();
      CM.ui.renderSubfilterBar();
      CM.ui.setLayerDepth("hub");
      window.dispatchEvent(new CustomEvent("columnmath:ready"));

      // 静默后台预加载另一学科，保证双科全局等级与六维能力雷达实时精准
      const otherSubj = CM.state.activeSubject === "math_analysis" ? "advanced_algebra" : "math_analysis";
      setTimeout(function () {
        CM.filter.ensureSubjectLoaded(otherSubj).then(function () {
          if (CM.progression && typeof CM.progression.syncLevelBaselineSilently === "function") {
            CM.progression.syncLevelBaselineSilently();
          }
          CM.ui.updateProgressUI();
          window.dispatchEvent(new CustomEvent("columnmath:ready"));
        }).catch(function () {});
      }, 120);
    } catch (err) {
      const container = document.getElementById("cardsContainer");
      if (container) {
        container.innerHTML =
          '<div class="empty-state"><p>数据加载失败：' +
          CM.utils.escapeHtml(err && err.message ? err.message : String(err)) +
          "</p></div>";
      }
    }
  }

  function initApp() {
    CM.storage.loadUserProgress();
    CM.ui.loadLastFloor();
    bindEvents();
    CM.ui.bindHakoniwaEvents();
    if (CM.tutor && typeof CM.tutor.init === "function") {
      CM.tutor.init();
    }
    CM.ui.updateSubjectHeaderUI();
    CM.ui.syncNavModeButtons();

    if (window.ColumnMathBoot && typeof window.ColumnMathBoot.isPlaying === "function" && window.ColumnMathBoot.isPlaying()) {
      window.addEventListener("columnmath:boot-done", function () {
        startDataAndRender();
      }, { once: true });
      return;
    }
    startDataAndRender();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initApp);
  } else {
    initApp();
  }

  Object.assign(CM.actions, {
    switchSubject, switchAppMode, jumpToEntryAnchor, closeAllPopovers, closeMobileSidebar
  });
})();
