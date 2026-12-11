/**
 * progression_engine.js — 全局考研深度经验系统、SAO 阶梯称号、六维能力雷达与短板诊断引擎
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;

  const DIFF_WEIGHTS = {
    基础: 10,
    强化: 16,
    压轴: 25
  };

  const SRS_ROUND_MULTS = [0, 0.5, 0.68, 0.82, 0.92, 1.0];
  const CURVE_EXPONENT = 1.45;
  const FALLBACK_ENTRY_AVG_WEIGHT = 12.6;
  const FALLBACK_TOTALS = {
    math_analysis: 2778,
    advanced_algebra: 1158
  };

  const SAO_TITLES = [
    { id: "t_lv1", minLv: 1, name: "起始之街旅人", code: "BEGINNER", desc: "初入艾恩葛朗特，开启数分高代攻略之路" },
    { id: "t_lv5", minLv: 5, name: "托尔巴纳见习剑士", code: "CHALLENGER", desc: "夯实第一层根基，初步建立定理与计算手牌" },
    { id: "t_lv15", minLv: 15, name: "攻略前线剑士", code: "FRONTLINER", desc: "稳定推进知识楼层，能够独立应对常规题型" },
    { id: "t_lv30", minLv: 30, name: "封弊者 · Beater", code: "BEATER", desc: "兼顾教材主线与题海实战，拉开同阶层差距" },
    { id: "t_lv45", minLv: 45, name: "微笑棺木猎手", code: "STRIKER", desc: "开始成片清理强化题型与核心证明链" },
    { id: "t_lv60", minLv: 60, name: "血盟骑士团", code: "KNIGHTS OF BLOOD", desc: "双科防线稳固，多轮 SRS 复盘保持高留存" },
    { id: "t_lv75", minLv: 75, name: "攻略组主力", code: "ASSAULT TEAM", desc: "主干定理与高频压轴题已纳入绝对掌控" },
    { id: "t_lv88", minLv: 88, name: "绝剑 · 星爆气流", code: "STARBURST", desc: "高强度连贯推导与压轴攻坚皆可正面击穿" },
    { id: "t_lv95", minLv: 95, name: "黑衣剑士 / 闪光", code: "BLACK SWORDSMAN", desc: "距离全书完全制霸仅一步之遥" },
    { id: "t_lv100", minLv: 100, name: "艾恩葛朗特制霸者", code: "AINCRAD CONQUEROR", desc: "数分 × 高代全库高轮次深度制霸达成" }
  ];

  let _cachedRev = -1;
  let _cachedDayKey = "";
  let _cachedTierScope = "";
  let _cachedSnapshot = null;

  function getTodayDateKey(nowTs) {
    const d = new Date(nowTs || Date.now());
    const y = d.getFullYear();
    const m = d.getMonth() + 1;
    const day = d.getDate();
    return y + "-" + (m < 10 ? "0" + m : m) + "-" + (day < 10 ? "0" + day : day);
  }

  function parseDateKeyToDayNum(dateKey) {
    if (!dateKey || typeof dateKey !== "string") return 0;
    const m = dateKey.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (!m) return 0;
    return Math.floor(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])) / CM.cfg.DAY_MS);
  }

  function ensureXpProfileShape(rawProfile) {
    const src = rawProfile && typeof rawProfile === "object" ? rawProfile : {};
    const bonusSrc = src.bonusExp && typeof src.bonusExp === "object" ? src.bonusExp : {};
    const logs = Array.isArray(src.growthLog) ? src.growthLog.slice(0, 40) : [];
    return {
      bonusExp: {
        checkIn: Math.max(0, Math.round(Number(bonusSrc.checkIn) || 0)),
        timelyReview: Math.max(0, Math.round(Number(bonusSrc.timelyReview) || 0))
      },
      streakDays: Math.max(0, Math.round(Number(src.streakDays) || 0)),
      lastCheckInDate: typeof src.lastCheckInDate === "string" ? src.lastCheckInDate : "",
      selectedTitleId: typeof src.selectedTitleId === "string" && src.selectedTitleId ? src.selectedTitleId : "auto",
      lastKnownLevel: Math.max(0, Math.round(Number(src.lastKnownLevel) || 0)),
      growthLog: logs
    };
  }

  function getXpProfile() {
    if (!CM.state.userProgress.xpProfile) {
      CM.state.userProgress.xpProfile = ensureXpProfileShape(null);
    }
    return CM.state.userProgress.xpProfile;
  }

  function getEntryBaseWeight(item) {
    if (!item) return DIFF_WEIGHTS.基础;
    return DIFF_WEIGHTS[item.difficulty] || DIFF_WEIGHTS.基础;
  }

  function getSrsRoundMultiplier(roundCount) {
    const idx = Math.max(1, Math.min(5, Math.round(Number(roundCount) || 1)));
    return SRS_ROUND_MULTS[idx] || 0.5;
  }

  function getEntryEarnedExp(item, statusMap, reviewMetaMap) {
    if (!item || statusMap[item.id] !== "mastered") return 0;
    const base = getEntryBaseWeight(item);
    const meta = reviewMetaMap[item.id];
    const round = meta && meta.count ? meta.count : 1;
    return base * getSrsRoundMultiplier(round);
  }

  function getUnlockedTitles(level) {
    return SAO_TITLES.filter(function (t) {
      return level >= t.minLv;
    });
  }

  function getHighestTitleForLevel(level) {
    let best = SAO_TITLES[0];
    for (let i = 0; i < SAO_TITLES.length; i++) {
      if (level >= SAO_TITLES[i].minLv) best = SAO_TITLES[i];
    }
    return best;
  }

  function getNextTitleForLevel(level) {
    for (let i = 0; i < SAO_TITLES.length; i++) {
      if (SAO_TITLES[i].minLv > level) return SAO_TITLES[i];
    }
    return null;
  }

  function resolveActiveTitle(level, selectedTitleId) {
    if (selectedTitleId && selectedTitleId !== "auto") {
      for (let i = 0; i < SAO_TITLES.length; i++) {
        if (SAO_TITLES[i].id === selectedTitleId && level >= SAO_TITLES[i].minLv) {
          return SAO_TITLES[i];
        }
      }
    }
    return getHighestTitleForLevel(level);
  }

  function expThresholdForLevel(level, lv100Exp) {
    if (level <= 1) return 0;
    if (level >= 100) return lv100Exp;
    const ratio = (level - 1) / 99;
    return Math.round(lv100Exp * Math.pow(ratio, CURVE_EXPONENT));
  }

  function computeLevelFromExp(totalExp, lv100Exp) {
    if (lv100Exp <= 0 || totalExp <= 0) {
      return {
        level: 1,
        curLevelStartExp: 0,
        nextLevelExp: Math.max(1, expThresholdForLevel(2, Math.max(100, lv100Exp))),
        inLevelExp: 0,
        inLevelNeed: Math.max(1, expThresholdForLevel(2, Math.max(100, lv100Exp))),
        levelPct: 0
      };
    }
    if (totalExp >= lv100Exp) {
      const prevFloor = expThresholdForLevel(99, lv100Exp);
      return {
        level: 100,
        curLevelStartExp: lv100Exp,
        nextLevelExp: lv100Exp,
        inLevelExp: totalExp - lv100Exp,
        inLevelNeed: Math.max(1, lv100Exp - prevFloor),
        levelPct: 100
      };
    }
    let lv = 1;
    for (let L = 2; L <= 100; L++) {
      if (totalExp >= expThresholdForLevel(L, lv100Exp)) {
        lv = L;
      } else {
        break;
      }
    }
    const startExp = expThresholdForLevel(lv, lv100Exp);
    const nextExp = expThresholdForLevel(lv + 1, lv100Exp);
    const need = Math.max(1, nextExp - startExp);
    const gained = Math.max(0, totalExp - startExp);
    const levelPct = Math.min(99, Math.max(0, Math.round((gained / need) * 100)));
    return {
      level: lv,
      curLevelStartExp: startExp,
      nextLevelExp: nextExp,
      inLevelExp: gained,
      inLevelNeed: need,
      levelPct: levelPct
    };
  }

  function computeProgressionSnapshot(forceRecompute) {
    const rev = CM.state.progressRev || 0;
    const nowTs = Date.now();
    const todayKey = getTodayDateKey(nowTs);
    const tierScope = CM.state.problemTierScope || "core";
    if (!forceRecompute && _cachedSnapshot && _cachedRev === rev && _cachedDayKey === todayKey && _cachedTierScope === tierScope) {
      return _cachedSnapshot;
    }

    const prog = CM.state.userProgress || {};
    const statusMap = prog.status || {};
    const reviewMetaMap = prog.reviewMeta || {};
    const starredMap = prog.starred || {};
    const xpProfile = ensureXpProfileShape(prog.xpProfile);

    const subjectStats = {
      math_analysis: {
        key: "math_analysis",
        label: "数学分析",
        loaded: false,
        total: FALLBACK_TOTALS.math_analysis,
        mastered: 0,
        review: 0,
        due: 0,
        notes: 0,
        starred: 0,
        coreEarned: 0,
        coreMax: Math.round(FALLBACK_TOTALS.math_analysis * FALLBACK_ENTRY_AVG_WEIGHT),
        pct: 0,
        weightedPct: 0,
        chapterRows: []
      },
      advanced_algebra: {
        key: "advanced_algebra",
        label: "高等代数",
        loaded: false,
        total: FALLBACK_TOTALS.advanced_algebra,
        mastered: 0,
        review: 0,
        due: 0,
        notes: 0,
        starred: 0,
        coreEarned: 0,
        coreMax: Math.round(FALLBACK_TOTALS.advanced_algebra * FALLBACK_ENTRY_AVG_WEIGHT),
        pct: 0,
        weightedPct: 0,
        chapterRows: []
      }
    };

    let theoryEarned = 0;
    let theoryMax = 0;
    let problemEarned = 0;
    let problemMax = 0;
    let hardEarned = 0;
    let hardMax = 0;
    let totalMasteredAll = 0;
    let totalDueAll = 0;
    let totalReviewAll = 0;
    let totalNotesAll = 0;
    let totalEntriesAll = 0;
    let srsDepthSum = 0;

    const topicBuckets = [];
    const chapBuckets = [];
    const weaknessBoostMap =
      CM.tutor && typeof CM.tutor.getWeaknessBoostMap === "function"
        ? CM.tutor.getWeaknessBoostMap()
        : {};

    ["math_analysis", "advanced_algebra"].forEach(function (subjKey) {
      const ds = CM.state.datasets[subjKey];
      const st = subjectStats[subjKey];
      if (!ds || !Array.isArray(ds.entries) || ds.entries.length === 0) {
        totalEntriesAll += st.total;
        return;
      }

      st.loaded = true;
      st.total = ds.entries.length;
      st.coreMax = 0;
      totalEntriesAll += st.total;

      const tMap = {};
      const cMap = {};
      (ds.topics || []).forEach(function (tp) {
        tMap[tp.id] = {
          subjectKey: subjKey,
          subjectLabel: st.label,
          topicId: tp.id,
          title: tp.title,
          order: tp.order || 99,
          total: 0,
          mastered: 0,
          unmastered: 0,
          due: 0,
          knowledgeUnmastered: 0,
          problemUnmastered: 0,
          weaknessCount: 0,
          weaknessBoost: 0,
          weightedEarned: 0,
          weightedMax: 0
        };
      });
      (ds.chapters || []).forEach(function (ch) {
        cMap[ch.slug] = {
          subjectKey: subjKey,
          subjectLabel: st.label,
          slug: ch.slug,
          title: ch.title,
          volume: ch.volume || "",
          knowledgeCount: ch.knowledgeCount || 0,
          problemCount: ch.problemCount || 0,
          totalCount: ch.totalCount || 0,
          total: 0,
          mastered: 0,
          unmastered: 0,
          review: 0,
          due: 0,
          weaknessCount: 0,
          weaknessBoost: 0,
          weightedEarned: 0,
          weightedMax: 0
        };
      });

      const entries = ds.entries;
      for (let i = 0; i < entries.length; i++) {
        const item = entries[i];
        const baseW = getEntryBaseWeight(item);
        const isMastered = statusMap[item.id] === "mastered";
        const isStarred = Boolean(starredMap[item.id]);
        const hasNote = CM.storage.hasEntryNote(item.id);
        const inQueue = CM.render.isItemInReviewQueue(item.id, nowTs);
        const isDue = CM.render.isItemDueNow(item.id, nowTs);
        const meta = reviewMetaMap[item.id];
        const round = isMastered ? Math.max(1, Math.min(5, (meta && meta.count) || 1)) : 0;
        const earned = isMastered ? baseW * getSrsRoundMultiplier(round) : 0;
        const dwBoost = weaknessBoostMap[item.id] || 0;
        const scopeSkipped =
          item.category === "problem" &&
          !CM.filter.matchProblemTierScope(item, tierScope, { isSearching: false, isReviewQueueWithHistory: false });

        st.coreMax += baseW;
        st.coreEarned += earned;
        if (isMastered) {
          st.mastered++;
          totalMasteredAll++;
          srsDepthSum += round / 5;
        }
        if (inQueue) {
          st.review++;
          totalReviewAll++;
        }
        if (isDue) {
          st.due++;
          totalDueAll++;
        }
        if (hasNote) {
          st.notes++;
          totalNotesAll++;
        }
        if (isStarred) st.starred++;

        if (item.category === "knowledge") {
          theoryMax += baseW;
          theoryEarned += earned;
        } else {
          problemMax += baseW;
          problemEarned += earned;
        }

        if (item.difficulty === "强化" || item.difficulty === "压轴") {
          const hardMult = item.difficulty === "压轴" ? 2 : 1;
          hardMax += baseW * hardMult;
          hardEarned += earned * hardMult;
        }

        if (!scopeSkipped && item.topicId && tMap[item.topicId]) {
          const tb = tMap[item.topicId];
          tb.total++;
          tb.weightedMax += baseW;
          tb.weightedEarned += earned;
          if (isMastered) tb.mastered++;
          else {
            tb.unmastered++;
            if (item.category === "knowledge") tb.knowledgeUnmastered++;
            else tb.problemUnmastered++;
          }
          if (isDue) tb.due++;
          if (dwBoost > 0) {
            tb.weaknessCount++;
            tb.weaknessBoost += dwBoost;
          }
        }
        if (!scopeSkipped && item.chapterSlug && cMap[item.chapterSlug]) {
          const cb = cMap[item.chapterSlug];
          cb.total++;
          cb.weightedMax += baseW;
          cb.weightedEarned += earned;
          if (isMastered) cb.mastered++;
          else cb.unmastered++;
          if (inQueue) cb.review++;
          if (isDue) cb.due++;
          if (dwBoost > 0) {
            cb.weaknessCount++;
            cb.weaknessBoost += dwBoost;
          }
        }
      }

      st.pct = st.total > 0 ? Math.round((st.mastered / st.total) * 100) : 0;
      st.weightedPct = st.coreMax > 0 ? Math.round((st.coreEarned / st.coreMax) * 100) : 0;

      Object.keys(tMap).forEach(function (k) {
        const tb = tMap[k];
        if (tb.total > 0) {
          tb.pct = Math.round((tb.mastered / tb.total) * 100);
          tb.weightedPct = tb.weightedMax > 0 ? Math.round((tb.weightedEarned / tb.weightedMax) * 100) : 0;
          topicBuckets.push(tb);
        }
      });
      (ds.chapters || []).forEach(function (ch) {
        const cb = cMap[ch.slug];
        if (!cb) return;
        cb.pct = cb.total > 0 ? Math.round((cb.mastered / cb.total) * 100) : 0;
        cb.weightedPct = cb.weightedMax > 0 ? Math.round((cb.weightedEarned / cb.weightedMax) * 100) : 0;
        st.chapterRows.push(cb);
        if (cb.total > 0) chapBuckets.push(cb);
      });
    });

    const coreMaxExp = subjectStats.math_analysis.coreMax + subjectStats.advanced_algebra.coreMax;
    const coreEarnedExp = Math.round(subjectStats.math_analysis.coreEarned + subjectStats.advanced_algebra.coreEarned);

    // 额外累计经验（占比封顶约 10%，且绑定自身掌握量防止空刷）
    const bonusCap = Math.max(120, Math.round((coreMaxExp * 0.1) / 0.9));
    const noteRawExp = totalNotesAll * 4;
    const checkInRawExp = xpProfile.bonusExp.checkIn;
    const timelyReviewRawExp = xpProfile.bonusExp.timelyReview;
    const bonusRawExp = checkInRawExp + timelyReviewRawExp + noteRawExp;
    const antiCheeseBound = Math.round(coreEarnedExp * 0.35) + 45;
    const bonusEffectiveExp = Math.min(bonusCap, bonusRawExp, antiCheeseBound);

    // LV.100 严格对应接近 100% 全库高轮次掌握（核心 100% + 约半数额外池 ≈ 全池 95%）
    const totalPoolExp = coreMaxExp + bonusCap;
    const lv100Exp = Math.round(totalPoolExp * 0.95);
    const totalExp = coreEarnedExp + bonusEffectiveExp;

    const lvInfo = computeLevelFromExp(totalExp, lv100Exp);
    const activeTitle = resolveActiveTitle(lvInfo.level, xpProfile.selectedTitleId);
    const nextTitle = getNextTitleForLevel(lvInfo.level);
    const unlockedTitles = getUnlockedTitles(lvInfo.level);

    // 六维能力雷达（双科混合 0–100）
    const maScore = subjectStats.math_analysis.weightedPct;
    const aaScore = subjectStats.advanced_algebra.weightedPct;
    const theoryScore = theoryMax > 0 ? Math.round((theoryEarned / theoryMax) * 100) : 0;
    const problemScore = problemMax > 0 ? Math.round((problemEarned / problemMax) * 100) : 0;
    const hardScore = hardMax > 0 ? Math.round((hardEarned / hardMax) * 100) : 0;

    let retentionScore = 0;
    if (totalMasteredAll > 0 || totalReviewAll > 0) {
      const avgDepthRatio = totalMasteredAll > 0 ? srsDepthSum / totalMasteredAll : 0;
      const dueHealthRatio = 1 - Math.min(1, totalDueAll / Math.max(1, totalMasteredAll + totalReviewAll));
      const noteCoverageRatio = Math.min(1, totalNotesAll / Math.max(20, Math.round(totalMasteredAll * 0.25)));
      retentionScore = Math.round((avgDepthRatio * 0.62 + dueHealthRatio * 0.26 + noteCoverageRatio * 0.12) * 100);
    }

    const radar = [
      {
        key: "maPower",
        label: "数分战力",
        score: maScore,
        detail: "已掌握 " + subjectStats.math_analysis.mastered + " / " + subjectStats.math_analysis.total + " 条",
        jumpType: "subject_weak",
        subjectKey: "math_analysis"
      },
      {
        key: "aaPower",
        label: "高代战力",
        score: aaScore,
        detail: "已掌握 " + subjectStats.advanced_algebra.mastered + " / " + subjectStats.advanced_algebra.total + " 条",
        jumpType: "subject_weak",
        subjectKey: "advanced_algebra"
      },
      {
        key: "theoryPower",
        label: "理论根基",
        score: theoryScore,
        detail: "定理/定义/讲义加权掌握度",
        jumpType: "theory_weak"
      },
      {
        key: "problemPower",
        label: "解题实战",
        score: problemScore,
        detail: "例题/习题/总习题加权掌握度",
        jumpType: "problem_weak"
      },
      {
        key: "hardPower",
        label: "压轴攻坚",
        score: hardScore,
        detail: "强化与压轴难题攻克深度",
        jumpType: "hard_weak"
      },
      {
        key: "retentionPower",
        label: "复盘稳固",
        score: retentionScore,
        detail: totalDueAll > 0 ? "当前有 " + totalDueAll + " 条到期复盘待清理" : "多轮 SRS 留存与笔记沉淀",
        jumpType: "retention_weak"
      }
    ];

    const weakestAxis = radar.slice().sort(function (a, b) {
      return a.score - b.score;
    })[0];

    const weakTopics = topicBuckets
      .filter(function (tb) { return tb.unmastered > 0 || tb.weaknessBoost > 0; })
      .sort(function (a, b) {
        const effA = a.weightedPct - Math.min(45, (a.weaknessBoost || 0) * 12);
        const effB = b.weightedPct - Math.min(45, (b.weaknessBoost || 0) * 12);
        if (effA !== effB) return effA - effB;
        if ((b.weaknessBoost || 0) !== (a.weaknessBoost || 0)) return (b.weaknessBoost || 0) - (a.weaknessBoost || 0);
        if (a.weightedPct !== b.weightedPct) return a.weightedPct - b.weightedPct;
        return b.unmastered - a.unmastered;
      })
      .slice(0, 3);

    const weakChapters = chapBuckets
      .filter(function (cb) { return cb.unmastered > 0 || cb.weaknessBoost > 0; })
      .sort(function (a, b) {
        const effA = a.weightedPct - Math.min(45, (a.weaknessBoost || 0) * 12);
        const effB = b.weightedPct - Math.min(45, (b.weaknessBoost || 0) * 12);
        if (effA !== effB) return effA - effB;
        if ((b.weaknessBoost || 0) !== (a.weaknessBoost || 0)) return (b.weaknessBoost || 0) - (a.weaknessBoost || 0);
        if (a.weightedPct !== b.weightedPct) return a.weightedPct - b.weightedPct;
        return b.unmastered - a.unmastered;
      })
      .slice(0, 3);

    const isDualLoaded = subjectStats.math_analysis.loaded && subjectStats.advanced_algebra.loaded;

    _cachedRev = rev;
    _cachedDayKey = todayKey;
    _cachedTierScope = tierScope;
    _cachedSnapshot = {
      isDualLoaded: isDualLoaded,
      level: lvInfo.level,
      curLevelStartExp: lvInfo.curLevelStartExp,
      nextLevelExp: lvInfo.nextLevelExp,
      inLevelExp: lvInfo.inLevelExp,
      inLevelNeed: lvInfo.inLevelNeed,
      levelPct: lvInfo.levelPct,
      totalExp: totalExp,
      lv100Exp: lv100Exp,
      totalPoolExp: totalPoolExp,
      coreEarnedExp: coreEarnedExp,
      coreMaxExp: coreMaxExp,
      bonusEffectiveExp: bonusEffectiveExp,
      bonusRawExp: bonusRawExp,
      bonusCap: bonusCap,
      checkInRawExp: checkInRawExp,
      timelyReviewRawExp: timelyReviewRawExp,
      noteRawExp: noteRawExp,
      streakDays: xpProfile.streakDays,
      lastCheckInDate: xpProfile.lastCheckInDate,
      checkedInToday: xpProfile.lastCheckInDate === todayKey,
      activeTitle: activeTitle,
      nextTitle: nextTitle,
      selectedTitleId: xpProfile.selectedTitleId,
      unlockedTitles: unlockedTitles,
      allTitles: SAO_TITLES,
      totalMasteredAll: totalMasteredAll,
      totalEntriesAll: totalEntriesAll,
      totalDueAll: totalDueAll,
      totalReviewAll: totalReviewAll,
      totalNotesAll: totalNotesAll,
      globalMasteryPct: totalEntriesAll > 0 ? Math.round((totalMasteredAll / totalEntriesAll) * 100) : 0,
      subjectStats: subjectStats,
      radar: radar,
      weakestAxis: weakestAxis,
      weakTopics: weakTopics,
      weakChapters: weakChapters,
      growthLog: xpProfile.growthLog.slice(0, 40)
    };
    return _cachedSnapshot;
  }

  function appendGrowthLog(entry) {
    const profile = getXpProfile();
    const nowTs = Date.now();
    const first = profile.growthLog[0];
    if (
      first &&
      entry.entryId &&
      first.entryId === entry.entryId &&
      first.kind === entry.kind &&
      nowTs - (first.ts || 0) < 60000
    ) {
      first.ts = nowTs;
      first.deltaExp = Math.round(Number(entry.deltaExp) || 0);
      first.title = String(entry.title || "");
      first.detail = String(entry.detail || "");
      return;
    }
    profile.growthLog.unshift({
      ts: nowTs,
      entryId: entry.entryId || "",
      kind: entry.kind || "study",
      deltaExp: Math.round(Number(entry.deltaExp) || 0),
      title: String(entry.title || ""),
      detail: String(entry.detail || "")
    });
    if (profile.growthLog.length > 40) {
      profile.growthLog.length = 40;
    }
  }

  function ensureDailyCheckIn(profile, nowTs) {
    const todayKey = getTodayDateKey(nowTs);
    if (profile.lastCheckInDate === todayKey) return 0;

    const prevDayNum = parseDateKeyToDayNum(profile.lastCheckInDate);
    const todayDayNum = parseDateKeyToDayNum(todayKey);
    if (prevDayNum > 0 && todayDayNum - prevDayNum === 1) {
      profile.streakDays = Math.max(1, profile.streakDays + 1);
    } else {
      profile.streakDays = 1;
    }
    profile.lastCheckInDate = todayKey;
    const reward = 20 + Math.min(profile.streakDays, 10) * 3;
    profile.bonusExp.checkIn += reward;
    appendGrowthLog({
      kind: "checkin",
      deltaExp: reward,
      title: "每日首次攻略打卡（连续 " + profile.streakDays + " 天）",
      detail: "自动结算每日出勤激励 +" + reward + " EXP"
    });
    if (CM.tutor && typeof CM.tutor.onStreakMilestone === "function") {
      CM.tutor.onStreakMilestone(profile.streakDays);
    }
    return reward;
  }

  function syncLevelBaselineSilently() {
    const snap = computeProgressionSnapshot(true);
    if (!snap.isDualLoaded) return snap;
    const profile = getXpProfile();
    if (profile.lastKnownLevel <= 0 || snap.level < profile.lastKnownLevel) {
      profile.lastKnownLevel = snap.level;
    }
    return snap;
  }

  function recordStudyEvent(opts) {
    const o = opts || {};
    const nowTs = Date.now();
    const profile = getXpProfile();
    const beforeSnap = o.beforeSnap || computeProgressionSnapshot(true);
    const prevKnownLv = profile.lastKnownLevel > 0 ? profile.lastKnownLevel : beforeSnap.level;

    let bonusGain = 0;
    if (o.triggerCheckIn) {
      bonusGain += ensureDailyCheckIn(profile, nowTs);
    }
    if (o.timelyReviewItem) {
      const timelyBonus = Math.round(getEntryBaseWeight(o.timelyReviewItem) * 0.5);
      profile.bonusExp.timelyReview += timelyBonus;
      bonusGain += timelyBonus;
      appendGrowthLog({
        entryId: o.timelyReviewItem.id,
        kind: "review",
        deltaExp: timelyBonus,
        title: "按时完成到期复盘：" + (o.timelyReviewItem.title || o.timelyReviewItem.id),
        detail: "难度 " + (o.timelyReviewItem.difficulty || "基础") + " · 第 " + (o.nextRound || 1) + " 轮"
      });
    } else if (o.masteredItem && (o.deltaEntryExp || 0) > 0) {
      appendGrowthLog({
        entryId: o.masteredItem.id,
        kind: "mastered",
        deltaExp: o.deltaEntryExp,
        title: "攻克条目：" + (o.masteredItem.title || o.masteredItem.id),
        detail: "难度 " + (o.masteredItem.difficulty || "基础") + " · 第 " + (o.nextRound || 1) + " 轮"
      });
    } else if (o.noteItem) {
      appendGrowthLog({
        entryId: o.noteItem.id,
        kind: "note",
        deltaExp: 4,
        title: "沉淀个人笔记：" + (o.noteItem.title || o.noteItem.id),
        detail: "记录学习推导与附图"
      });
    }

    const afterSnap = computeProgressionSnapshot(true);
    const netDeltaExp = Math.max(0, afterSnap.totalExp - beforeSnap.totalExp);

    if (afterSnap.isDualLoaded) {
      if (afterSnap.level > prevKnownLv) {
        const newlyUnlocked = SAO_TITLES.filter(function (t) {
          return t.minLv > prevKnownLv && t.minLv <= afterSnap.level;
        });
        const latestUnlocked = newlyUnlocked.length ? newlyUnlocked[newlyUnlocked.length - 1] : null;
        appendGrowthLog({
          kind: "levelup",
          deltaExp: 0,
          title: "等级晋升 LV." + prevKnownLv + " → LV." + afterSnap.level,
          detail: latestUnlocked
            ? "解锁新称号「" + latestUnlocked.name + "」"
            : "当前称号「" + afterSnap.activeTitle.name + "」"
        });
        profile.lastKnownLevel = afterSnap.level;
        if (CM.ui && typeof CM.ui.showLevelUpBanner === "function") {
          CM.ui.showLevelUpBanner({
            prevLevel: prevKnownLv,
            newLevel: afterSnap.level,
            activeTitle: afterSnap.activeTitle,
            unlockedTitle: latestUnlocked
          });
        }
        if (CM.tutor && typeof CM.tutor.onLevelUp === "function") {
          CM.tutor.onLevelUp(afterSnap.level);
        }
      } else {
        profile.lastKnownLevel = afterSnap.level;
      }
    }

    if (beforeSnap && beforeSnap.totalDueAll > 0 && afterSnap.totalDueAll === 0) {
      if (CM.tutor && typeof CM.tutor.onSrsQueueCleared === "function") {
        CM.tutor.onSrsQueueCleared();
      }
    }

    return {
      beforeExp: beforeSnap.totalExp,
      afterExp: afterSnap.totalExp,
      netDeltaExp: netDeltaExp,
      bonusGain: bonusGain,
      snapshot: afterSnap
    };
  }

  function setSelectedTitle(titleId) {
    const snap = computeProgressionSnapshot(false);
    const profile = getXpProfile();
    if (titleId === "auto") {
      profile.selectedTitleId = "auto";
      return true;
    }
    const found = SAO_TITLES.find(function (t) {
      return t.id === titleId && snap.level >= t.minLv;
    });
    if (!found) return false;
    profile.selectedTitleId = found.id;
    return true;
  }

  function buildRadarSvg(radarList, sizePx) {
    const list = Array.isArray(radarList) && radarList.length === 6 ? radarList : [];
    const size = sizePx || 320;
    const cx = size / 2;
    const cy = size / 2;
    const radius = size * 0.31;
    const levels = [0.25, 0.5, 0.75, 1.0];
    const n = 6;

    function pt(idx, ratio) {
      const angle = -Math.PI / 2 + (idx * 2 * Math.PI) / n;
      return {
        x: cx + Math.cos(angle) * radius * ratio,
        y: cy + Math.sin(angle) * radius * ratio,
        angle: angle
      };
    }

    const ringsHtml = levels
      .map(function (lvRatio) {
        const pts = [];
        for (let i = 0; i < n; i++) {
          const p = pt(i, lvRatio);
          pts.push(p.x.toFixed(1) + "," + p.y.toFixed(1));
        }
        return '<polygon class="radar-grid-ring" points="' + pts.join(" ") + '"></polygon>';
      })
      .join("");

    const axesHtml = [];
    const valuePts = [];
    const dotsHtml = [];
    const labelsHtml = [];

    for (let i = 0; i < n; i++) {
      const item = list[i] || { label: "-", score: 0 };
      const outer = pt(i, 1.0);
      axesHtml.push(
        '<line class="radar-axis-line" x1="' +
          cx +
          '" y1="' +
          cy +
          '" x2="' +
          outer.x.toFixed(1) +
          '" y2="' +
          outer.y.toFixed(1) +
          '"></line>'
      );

      const valRatio = Math.max(0.05, Math.min(1, (item.score || 0) / 100));
      const vp = pt(i, valRatio);
      valuePts.push(vp.x.toFixed(1) + "," + vp.y.toFixed(1));
      dotsHtml.push(
        '<circle class="radar-value-dot" cx="' +
          vp.x.toFixed(1) +
          '" cy="' +
          vp.y.toFixed(1) +
          '" r="4"></circle>'
      );

      const lp = pt(i, 1.24);
      const cos = Math.cos(lp.angle);
      const anchor = Math.abs(cos) < 0.2 ? "middle" : cos > 0 ? "start" : "end";
      const dyOffset = Math.sin(lp.angle) > 0.65 ? 8 : Math.sin(lp.angle) < -0.65 ? -4 : 2;
      labelsHtml.push(
        '<text class="radar-axis-label" x="' +
          lp.x.toFixed(1) +
          '" y="' +
          (lp.y + dyOffset).toFixed(1) +
          '" text-anchor="' +
          anchor +
          '">' +
          CM.utils.escapeHtml(item.label) +
          " " +
          item.score +
          "%</text>"
      );
    }

    return (
      '<svg class="radar-svg" viewBox="0 0 ' +
      size +
      " " +
      size +
      '" role="img" aria-label="考研六维能力雷达图">' +
      ringsHtml +
      axesHtml.join("") +
      '<polygon class="radar-value-poly" points="' +
      valuePts.join(" ") +
      '"></polygon>' +
      dotsHtml.join("") +
      labelsHtml.join("") +
      "</svg>"
    );
  }

  Object.assign(CM.progression, {
    DIFF_WEIGHTS,
    SRS_ROUND_MULTS,
    SAO_TITLES,
    ensureXpProfileShape,
    getXpProfile,
    getEntryBaseWeight,
    getSrsRoundMultiplier,
    getEntryEarnedExp,
    computeProgressionSnapshot,
    syncLevelBaselineSilently,
    recordStudyEvent,
    setSelectedTitle,
    buildRadarSvg
  });
})();
