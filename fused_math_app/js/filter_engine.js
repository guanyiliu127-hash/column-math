/**
 * filter_engine.js — 双科 Gzip 离线解压加载器与多维筛选 / 分面计数缓存引擎
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;
  const scriptLoadPromises = {};

  let cachedFilterKey = "";
  let cachedFilterEntries = null;
  let cachedFacetKey = "";
  let cachedFacetResult = null;
  let cacheCreatedAt = 0;

  function buildFilterCacheKey() {
    const snap = getCurrentFilterSnapshot();
    return CM.state.activeSubject + "|" + (CM.state.progressRev || 0) + "|" + CM.state.appMode + "|" + JSON.stringify(snap);
  }

  function invalidateFilterCache() {
    cachedFilterKey = "";
    cachedFilterEntries = null;
    cachedFacetKey = "";
    cachedFacetResult = null;
  }

  function loadScriptOnce(src) {
    if (scriptLoadPromises[src]) return scriptLoadPromises[src];
    scriptLoadPromises[src] = new Promise(function (resolve, reject) {
      const script = document.createElement("script");
      script.src = src;
      script.async = true;
      script.onload = function () {
        resolve();
      };
      script.onerror = function () {
        delete scriptLoadPromises[src];
        reject(new Error("无法加载离线数据包：" + src));
      };
      document.body.appendChild(script);
    });
    return scriptLoadPromises[src];
  }

  async function decodeGzipBase64(b64) {
    const binStr = atob(b64);
    const bytes = new Uint8Array(binStr.length);
    for (let i = 0; i < binStr.length; i++) {
      bytes[i] = binStr.charCodeAt(i);
    }
    if (typeof DecompressionStream !== "undefined") {
      const ds = new DecompressionStream("gzip");
      const writer = ds.writable.getWriter();
      writer.write(bytes);
      writer.close();
      const resp = new Response(ds.readable);
      const jsonText = await resp.text();
      return JSON.parse(jsonText);
    }
    throw new Error("当前浏览器不支持原生 DecompressionStream，请升级至现代版 Edge / Chrome / Firefox。");
  }

  async function ensureSubjectLoaded(subjectKey) {
    if (CM.state.datasets[subjectKey]) return CM.state.datasets[subjectKey];

    const cfg = CM.cfg.SUBJECT_CONFIG[subjectKey];
    if (!window[cfg.globalVar]) {
      await loadScriptOnce(cfg.scriptFile);
    }

    const b64 = window[cfg.globalVar];
    if (!b64) {
      throw new Error("数据包加载完成但未找到 window." + cfg.globalVar);
    }

    const parsed = await decodeGzipBase64(b64);
    const entries = Array.isArray(parsed.entries) ? parsed.entries : [];

    parsed.chapterMap = new Map();
    (parsed.chapters || []).forEach(function (ch) {
      parsed.chapterMap.set(ch.slug, ch);
    });
    parsed.topicMap = new Map();
    (parsed.topics || []).forEach(function (tp) {
      parsed.topicMap.set(tp.id, tp);
    });

    for (let i = 0; i < entries.length; i++) {
      const item = entries[i];
      const ch = parsed.chapterMap.get(item.chapterSlug);
      item.chapterPdfFile = ch ? ch.pdf_file || "" : "";

      item.searchHigh = [
        item.id,
        item.code,
        item.title,
        item.frameworkTitle,
        item.topicTitle,
        item.topicStage,
        item.type,
        item.typeGroup,
        item.sourceLabel,
        item.difficulty,
        item.tier,
        item.tier && CM.cfg.PROBLEM_TIER_LABELS ? CM.cfg.PROBLEM_TIER_LABELS[item.tier] : "",
        item.chapterTitle,
        item.sectionTitle,
        item.origin,
        (item.tags || []).join(" ")
      ]
        .join(" ")
        .toLowerCase();
      item.searchMid = String(item.primary || "").toLowerCase();
      item.searchLow = String(item.secondary || "").toLowerCase();
      CM.state.entryIndex.set(item.id, item);
    }

    // 重建反向关联索引（母题 -> 同源变式，定理/知识点 -> 代表题目）
    const subjectIds = new Set(entries.map(function (x) { return x.id; }));
    subjectIds.forEach(function (eid) {
      CM.state.variantsByCoreId.delete(eid);
      CM.state.problemsByKnowledgeId.delete(eid);
    });
    for (let i = 0; i < entries.length; i++) {
      const item = entries[i];
      if (item.category !== "problem") continue;
      if (item.duplicate_of && CM.state.entryIndex.has(item.duplicate_of)) {
        let vList = CM.state.variantsByCoreId.get(item.duplicate_of);
        if (!vList) {
          vList = [];
          CM.state.variantsByCoreId.set(item.duplicate_of, vList);
        }
        vList.push(item);
      }
      if (Array.isArray(item.related_knowledge_ids)) {
        for (let k = 0; k < item.related_knowledge_ids.length; k++) {
          const kid = item.related_knowledge_ids[k];
          if (!CM.state.entryIndex.has(kid)) continue;
          let pList = CM.state.problemsByKnowledgeId.get(kid);
          if (!pList) {
            pList = [];
            CM.state.problemsByKnowledgeId.set(kid, pList);
          }
          pList.push(item);
        }
      }
    }
    const tierRank = { core: 0, challenge: 1, archive: 2 };
    CM.state.problemsByKnowledgeId.forEach(function (list) {
      list.sort(function (a, b) {
        const ra = tierRank[a.tier] != null ? tierRank[a.tier] : 2;
        const rb = tierRank[b.tier] != null ? tierRank[b.tier] : 2;
        if (ra !== rb) return ra - rb;
        return (a.order || 0) - (b.order || 0);
      });
    });

    try {
      delete window[cfg.globalVar];
    } catch (e) {
      window[cfg.globalVar] = null;
    }

    CM.state.datasets[subjectKey] = parsed;
    if (parsed.idRedirects) {
      CM.storage.applyIdRedirects(parsed.idRedirects);
    }
    CM.bumpProgressRev();
    invalidateFilterCache();
    return parsed;
  }


  function matchesTypeFilter(item, selectedType) {
    if (!selectedType || selectedType === "all") return true;
    const t = item.type || item.typeGroup;
    if (selectedType === "定理+命题+推论") {
      return CM.cfg.THEOREM_FAMILY_TYPES.has(t);
    }
    return t === selectedType;
  }

  function isTopicNavActive(opts) {
    const o = opts || CM.state;
    return o.appMode === "framework" || (o.appMode === "practice" && o.practiceNavBy === "topic");
  }

  function matchesCommonFilters(item, opts, nowTs) {
    if (opts.focusedEntryId) {
      return item.id === opts.focusedEntryId;
    }
    if (opts.appMode === "framework" && item.category !== "knowledge") return false;
    if (opts.appMode === "practice" && item.category !== "problem") return false;

    if (opts.statusFilter === "starred" && !CM.state.userProgress.starred[item.id]) return false;
    if (opts.statusFilter === "review" && !CM.render.isItemInReviewQueue(item.id, nowTs)) return false;
    if (opts.statusFilter === "mastered" && CM.state.userProgress.status[item.id] !== "mastered") return false;
    if (opts.statusFilter === "unmastered" && CM.state.userProgress.status[item.id] === "mastered") return false;
    if (opts.statusFilter === "notes" && !CM.storage.hasEntryNote(item.id)) return false;

    if (isTopicNavActive(opts)) {
      if (opts.selectedTopic !== "all" && item.topicId !== opts.selectedTopic) return false;
      if (opts.selectedStage !== "all" && String(item.topicStageIdx) !== String(opts.selectedStage)) return false;
    } else {
      if (opts.selectedVol !== "all" && item.volGroup !== opts.selectedVol) return false;
      if (opts.selectedChap !== "all" && item.chapterSlug !== opts.selectedChap) return false;
      if (opts.selectedSec !== "all" && item.sectionId !== opts.selectedSec) return false;
    }
    if (opts.selectedTag !== "all" && (!item.tags || item.tags.indexOf(opts.selectedTag) === -1)) return false;

    if (opts.keywords.length > 0) {
      for (let i = 0; i < opts.keywords.length; i++) {
        const kw = opts.keywords[i];
        if (
          item.searchHigh.indexOf(kw) === -1 &&
          item.searchMid.indexOf(kw) === -1 &&
          item.searchLow.indexOf(kw) === -1
        ) {
          return false;
        }
      }
    }
    return true;
  }

  function matchesSourceFilter(item, opts) {
    if (opts.appMode === "framework" || opts.selectedSource === "all") return true;
    return Boolean(item.sourceGroups && item.sourceGroups.indexOf(opts.selectedSource) !== -1);
  }

  function matchesDiffFilter(item, opts) {
    if (opts.appMode === "framework" || opts.selectedDiff === "all") return true;
    return item.category === "problem" && item.difficulty === opts.selectedDiff;
  }

  function getEffectiveHint(item) {
    if (!item || item.category !== "problem") return null;
    if (item.hint && item.hint.trim()) {
      return { text: item.hint.trim(), inheritedFrom: null };
    }
    if (item.duplicate_of) {
      const mother = CM.state.entryIndex.get(item.duplicate_of);
      if (mother && mother.hint && mother.hint.trim()) {
        return { text: mother.hint.trim(), inheritedFrom: mother };
      }
    }
    return null;
  }

  function matchProblemTierScope(item, scope, opts) {
    if (item.category !== "problem") return true; // 知识条目永远不受隐藏
    if (opts && (opts.isSearching || opts.isReviewQueueWithHistory)) return true; // 搜索必达 & 已刷保护
    const sc = scope === "core_challenge" || scope === "all" ? scope : "core";
    if (sc === "all") return true;
    if (!item.tier) return true; // 无 tier 降级放行
    return sc === "core_challenge"
      ? item.tier === "core" || item.tier === "challenge"
      : item.tier === "core";
  }

  function matchesFilters(item, opts, nowTs) {
    if (!matchesCommonFilters(item, opts, nowTs)) return false;
    if (!opts.focusedEntryId) {
      if (!matchesSourceFilter(item, opts)) return false;
      if (!matchesTypeFilter(item, opts.selectedType)) return false;
      if (!matchesDiffFilter(item, opts)) return false;
      if (!matchProblemTierScope(item, opts.problemTierScope || "core", opts)) return false;
    }
    return true;
  }

  function computeRelevanceScore(item, fullQuery, keywords) {
    let score = 0;
    if (fullQuery && item.searchHigh.indexOf(fullQuery) !== -1) score += 80;
    for (let i = 0; i < keywords.length; i++) {
      const kw = keywords[i];
      if (item.searchHigh.indexOf(kw) !== -1) score += 100;
      else if (item.searchMid.indexOf(kw) !== -1) score += 20;
      else if (item.searchLow.indexOf(kw) !== -1) score += 1;
    }
    return score;
  }

  function getCurrentFilterSnapshot() {
    const q = CM.state.searchQuery.trim().toLowerCase();
    return {
      focusedEntryId: CM.state.focusedEntryId,
      appMode: CM.state.appMode,
      statusFilter: CM.state.statusFilter,
      practiceNavBy: CM.state.practiceNavBy,
      selectedTopic: CM.state.selectedTopic,
      selectedStage: CM.state.selectedStage,
      selectedSource: CM.state.selectedSource,
      selectedType: CM.state.selectedType,
      selectedDiff: CM.state.selectedDiff,
      problemTierScope: CM.state.problemTierScope || "core",
      isSearching: q.length > 0,
      isReviewQueueWithHistory: CM.state.statusFilter === "review",
      selectedVol: CM.state.selectedVol,
      selectedChap: CM.state.selectedChap,
      selectedSec: CM.state.selectedSec,
      selectedTag: CM.state.selectedTag,
      fullQuery: q,
      keywords: q ? q.split(/\s+/).filter(Boolean) : []
    };
  }

  function compareTopicChain(a, b, topicMap) {
    const tA = topicMap.get(a.topicId);
    const tB = topicMap.get(b.topicId);
    const rA = tA ? tA.order : 999;
    const rB = tB ? tB.order : 999;
    if (rA !== rB) return rA - rB;
    const oA = a.topicOrder || 99999;
    const oB = b.topicOrder || 99999;
    if (oA !== oB) return oA - oB;
    return a.order - b.order;
  }

  function getFilteredEntries() {
    const ds = CM.getActiveDataset();
    const entries = ds.entries || [];
    const topicMap = ds.topicMap || new Map();
    const snap = getCurrentFilterSnapshot();
    const nowTs = Date.now();
    const useTopicOrder = isTopicNavActive(snap);
    const boostMap = CM.tutor && typeof CM.tutor.getWeaknessBoostMap === "function"
      ? CM.tutor.getWeaknessBoostMap()
      : {};

    const matched = [];
    for (let i = 0; i < entries.length; i++) {
      if (matchesFilters(entries[i], snap, nowTs)) matched.push(entries[i]);
    }

    if (snap.keywords.length > 0) {
      const scoreMap = new Map();
      for (let i = 0; i < matched.length; i++) {
        scoreMap.set(matched[i].id, computeRelevanceScore(matched[i], snap.fullQuery, snap.keywords));
      }
      matched.sort(function (a, b) {
        const diff = scoreMap.get(b.id) - scoreMap.get(a.id);
        if (diff !== 0) return diff;
        return useTopicOrder ? compareTopicChain(a, b, topicMap) : a.order - b.order;
      });
    } else if (CM.state.statusFilter === "review") {
      matched.sort(function (a, b) {
        const bwDiff = (boostMap[b.id] || 0) - (boostMap[a.id] || 0);
        if (bwDiff !== 0) return bwDiff;
        const dueA = CM.render.isItemDueNow(a.id, nowTs) ? 0 : 1;
        const dueB = CM.render.isItemDueNow(b.id, nowTs) ? 0 : 1;
        if (dueA !== dueB) return dueA - dueB;
        const metaA = CM.state.userProgress.reviewMeta[a.id];
        const metaB = CM.state.userProgress.reviewMeta[b.id];
        const nextA = metaA && typeof metaA.nextReviewAt === "number" ? metaA.nextReviewAt : 0;
        const nextB = metaB && typeof metaB.nextReviewAt === "number" ? metaB.nextReviewAt : 0;
        if (nextA !== nextB) return nextA - nextB;
        return useTopicOrder ? compareTopicChain(a, b, topicMap) : a.order - b.order;
      });
    } else if (CM.state.statusFilter === "unmastered") {
      matched.sort(function (a, b) {
        const bwDiff = (boostMap[b.id] || 0) - (boostMap[a.id] || 0);
        if (bwDiff !== 0) return bwDiff;
        return useTopicOrder ? compareTopicChain(a, b, topicMap) : a.order - b.order;
      });
    } else if (useTopicOrder) {
      matched.sort(function (a, b) {
        return compareTopicChain(a, b, topicMap);
      });
    }

    return matched;
  }

  function computeFacetCounts() {
    const ds = CM.getActiveDataset();
    const entries = ds.entries || [];
    const snap = getCurrentFilterSnapshot();
    const nowTs = Date.now();

    const sourceCounts = { all: 0 };
    const typeCounts = { all: 0 };
    const diffCounts = { all: 0, 基础: 0, 强化: 0, 压轴: 0 };
    const tierCounts = { all: 0, core: 0, core_challenge: 0, challenge: 0, archive: 0 };

    for (let i = 0; i < entries.length; i++) {
      const item = entries[i];
      if (!matchesCommonFilters(item, snap, nowTs)) continue;

      const okSource = snap.focusedEntryId ? true : matchesSourceFilter(item, snap);
      const okType = snap.focusedEntryId ? true : matchesTypeFilter(item, snap.selectedType);
      const okDiff = snap.focusedEntryId ? true : matchesDiffFilter(item, snap);
      const okTier = snap.focusedEntryId ? true : matchProblemTierScope(item, snap.problemTierScope || "core", snap);

      if (okType && okDiff && okTier) {
        sourceCounts.all++;
        const sgs = item.sourceGroups || [];
        for (let j = 0; j < sgs.length; j++) {
          sourceCounts[sgs[j]] = (sourceCounts[sgs[j]] || 0) + 1;
        }
      }
      if (okSource && okDiff && okTier) {
        const tKey = item.type || item.typeGroup;
        typeCounts.all++;
        typeCounts[tKey] = (typeCounts[tKey] || 0) + 1;
        if (CM.cfg.THEOREM_FAMILY_TYPES.has(tKey)) {
          typeCounts["定理+命题+推论"] = (typeCounts["定理+命题+推论"] || 0) + 1;
        }
      }
      if (okSource && okType && okTier) {
        diffCounts.all++;
        if (item.category === "problem" && item.difficulty) {
          diffCounts[item.difficulty] = (diffCounts[item.difficulty] || 0) + 1;
        }
      }
      if (okSource && okType && okDiff) {
        tierCounts.all++;
        if (item.category === "problem" && item.tier) {
          tierCounts[item.tier] = (tierCounts[item.tier] || 0) + 1;
          if (item.tier === "core" || item.tier === "challenge") {
            tierCounts.core_challenge++;
          }
        }
      }
    }

    return { sourceCounts: sourceCounts, typeCounts: typeCounts, diffCounts: diffCounts, tierCounts: tierCounts };
  }

  const _rawGetFilteredEntries = getFilteredEntries;
  getFilteredEntries = function () {
    const now = Date.now();
    if (now - cacheCreatedAt > 30000) {
      invalidateFilterCache();
    }
    const key = buildFilterCacheKey();
    if (key === cachedFilterKey && cachedFilterEntries) {
      return cachedFilterEntries.slice();
    }
    const res = _rawGetFilteredEntries();
    cachedFilterKey = key;
    cachedFilterEntries = res;
    cacheCreatedAt = now;
    return res.slice();
  };

  const _rawComputeFacetCounts = computeFacetCounts;
  computeFacetCounts = function () {
    const now = Date.now();
    if (now - cacheCreatedAt > 30000) {
      invalidateFilterCache();
    }
    const key = buildFilterCacheKey();
    if (key === cachedFacetKey && cachedFacetResult) {
      return cachedFacetResult;
    }
    const res = _rawComputeFacetCounts();
    cachedFacetKey = key;
    cachedFacetResult = res;
    cacheCreatedAt = now;
    return res;
  };

  Object.assign(CM.filter, {
    loadScriptOnce, decodeGzipBase64, ensureSubjectLoaded, invalidateFilterCache,
    matchesTypeFilter, matchProblemTierScope, getEffectiveHint, isTopicNavActive, matchesFilters, computeRelevanceScore,
    getCurrentFilterSnapshot, compareTopicChain, getFilteredEntries, computeFacetCounts
  });
})();
