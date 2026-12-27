/**
 * graph_engine.js — 混合 HTML + SVG 知识逻辑图谱渲染引擎与缩放平移交互
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;

  const graphState = {
    chains: null,
    activeChainId: null,
    atomicCenterId: null,
    atomicChain: null,
    selectedNodeId: null,
    zoom: 1,
    panX: 0,
    panY: 0,
    stageW: 1200,
    stageH: 560,
    isPanning: false,
    justDragged: false,
    dragStartX: 0,
    dragStartY: 0,
    originPanX: 0,
    originPanY: 0
  };

  function isEntrySpoilerLocked(item) {
    if (!item || item.category !== "problem") return false;
    if (CM.state.appMode !== "practice") return false;
    if (CM.state.expandAllOnPage || CM.state.expandedIds.has(item.id)) return false;
    if (CM.state.unlockedGraphSpoilers && CM.state.unlockedGraphSpoilers.has(item.id)) return false;
    return true;
  }

  function cleanNodeLabel(item) {
    if (!item) return "";
    const raw = (CM.state.appMode === "framework" && item.frameworkTitle)
      ? item.frameworkTitle
      : (CM.state.appMode === "practice" && item.category === "problem" && item.semantic_title ? item.semantic_title : (item.title || item.id));
    return raw.length > 38 ? raw.slice(0, 37) + "…" : raw;
  }

  function buildAtomicEgoChain(centerId) {
    const center = centerId ? CM.state.entryIndex.get(centerId) : null;
    if (!center) return null;

    const nodes = [];
    const edges = [];
    const added = new Set();

    function pushAtomicNode(entry, col, row, roleTag, extra) {
      if (!entry || added.has(entry.id)) return;
      added.add(entry.id);
      nodes.push(Object.assign({
        id: entry.id,
        entryId: entry.id,
        label: cleanNodeLabel(entry),
        sub: (roleTag ? roleTag + " · " : "") + (entry.type || ""),
        badgeText: entry.id,
        col: col,
        row: row,
        isAtomicNode: true
      }, extra || {}));
    }

    if (center.category === "knowledge") {
      const uses1 = (center.uses_ids || [])
        .map(function (id) { return CM.state.entryIndex.get(id); })
        .filter(Boolean)
        .slice(0, 4);

      const uses2 = [];
      uses1.forEach(function (u1) {
        (u1.uses_ids || []).forEach(function (u2Id) {
          if (u2Id !== center.id && !uses1.some(function (x) { return x.id === u2Id; })) {
            const e2 = CM.state.entryIndex.get(u2Id);
            if (e2 && !uses2.some(function (x) { return x.id === u2Id; }) && uses2.length < 3) {
              uses2.push(e2);
            }
          }
        });
      });

      uses2.forEach(function (e2, idx) {
        pushAtomicNode(e2, 0, idx, "二级基石");
      });
      uses1.forEach(function (e1, idx) {
        pushAtomicNode(e1, 1, idx, "直接前置");
      });

      pushAtomicNode(center, 2, 0, "当前核心", { isCenter: true });
      const equivs = (center.equiv_ids || [])
        .map(function (id) { return CM.state.entryIndex.get(id); })
        .filter(Boolean)
        .slice(0, 2);
      equivs.forEach(function (eq, idx) {
        pushAtomicNode(eq, 2, idx + 1, "逻辑等价", { isEquivNode: true });
      });

      // 连线 col 0 -> col 1 -> col 2
      uses1.forEach(function (e1) {
        edges.push({ from: e1.id, to: center.id, type: "dep", label: "前置依赖" });
        (e1.uses_ids || []).forEach(function (u2Id) {
          if (added.has(u2Id)) {
            edges.push({ from: u2Id, to: e1.id, type: "dep", label: "支撑" });
          }
        });
      });
      equivs.forEach(function (eq) {
        edges.push({ from: center.id, to: eq.id, type: "equiv", label: "⇔ 等价" });
      });

      // col 3: 证伪反例 + 本反例证伪目标 + 下游推演 + 代表精刷题
      let rRow = 0;
      if (Array.isArray(center.refutes)) {
        center.refutes.slice(0, 3).forEach(function (rf) {
          const tgt = CM.state.entryIndex.get(rf.target_id);
          if (tgt && !added.has(tgt.id)) {
            pushAtomicNode(tgt, 3, rRow++, "被证伪定理", { isRefuteTarget: true, refuteCondition: rf.condition });
            edges.push({ from: center.id, to: tgt.id, type: "refute", label: "✕ 证伪边界" });
          }
        });
      }
      const refuters = (CM.state.refutersByKnowledgeId && CM.state.refutersByKnowledgeId.get(center.id)) || [];
      refuters.slice(0, 2).forEach(function (rfObj) {
        if (!added.has(rfObj.entry.id) && rRow < 4) {
          pushAtomicNode(rfObj.entry, 3, rRow++, "边界反例", { isRefuter: true, refuteCondition: rfObj.condition });
          edges.push({ from: rfObj.entry.id, to: center.id, type: "refute", label: "✕ 反例警示" });
        }
      });

      const dependents = (CM.state.dependentsByKnowledgeId && CM.state.dependentsByKnowledgeId.get(center.id)) || [];
      dependents.slice(0, Math.max(1, 3 - rRow)).forEach(function (dep) {
        if (!added.has(dep.id) && rRow < 4) {
          pushAtomicNode(dep, 3, rRow++, "下游推演");
          edges.push({ from: center.id, to: dep.id, type: "dep", label: "导出" });
        }
      });

      const probs = (CM.state.problemsByKnowledgeId && CM.state.problemsByKnowledgeId.get(center.id)) || [];
      probs.slice(0, Math.max(1, 4 - rRow)).forEach(function (pr) {
        if (!added.has(pr.id) && rRow < 4) {
          pushAtomicNode(pr, 3, rRow++, "代表母题");
          edges.push({ from: center.id, to: pr.id, type: "dep", label: "实战应用" });
        }
      });
    } else {
      // Problem 作为中心节点
      const locked = isEntrySpoilerLocked(center);
      pushAtomicNode(center, 2, 0, "当前题目", { isCenter: true });
      const motherId = center.canonical_id || center.duplicate_of;
      const mother = motherId ? CM.state.entryIndex.get(motherId) : null;
      if (mother && mother.id !== center.id) {
        pushAtomicNode(mother, 2, 1, "代表母题");
        edges.push({ from: mother.id, to: center.id, type: "equiv", label: "同源母题" });
      }

      if (!locked) {
        const relKnows = (center.related_knowledge_ids || [])
          .map(function (kid) { return CM.state.entryIndex.get(kid); })
          .filter(Boolean)
          .slice(0, 4);
        const kFoundations = [];
        relKnows.forEach(function (kn, idx) {
          pushAtomicNode(kn, 1, idx, "破题定理");
          edges.push({ from: kn.id, to: center.id, type: "dep", label: "核心依据" });
          const refList = (CM.state.refutersByKnowledgeId && CM.state.refutersByKnowledgeId.get(kn.id)) || [];
          if (refList.length && kFoundations.length < 3 && !added.has(refList[0].entry.id)) {
            kFoundations.push({ entry: refList[0].entry, targetId: kn.id, isRefute: true, cond: refList[0].condition });
          } else {
            (kn.uses_ids || []).forEach(function (uid) {
              const ue = CM.state.entryIndex.get(uid);
              if (ue && !added.has(uid) && !kFoundations.some(function (x) { return x.entry.id === uid; }) && kFoundations.length < 3) {
                kFoundations.push({ entry: ue, targetId: kn.id, isRefute: false, cond: "" });
              }
            });
          }
        });
        kFoundations.forEach(function (fd, idx) {
          pushAtomicNode(fd.entry, 0, idx, fd.isRefute ? "易错反例" : "底层定义", fd.isRefute ? { isRefuter: true, refuteCondition: fd.cond } : null);
          edges.push({
            from: fd.entry.id,
            to: fd.targetId,
            type: fd.isRefute ? "refute" : "dep",
            label: fd.isRefute ? "✕ 漏条件警示" : "前置定义"
          });
        });
      }

      const variants = (CM.state.variantsByCoreId && CM.state.variantsByCoreId.get(center.id)) || [];
      const relatedProbs = (center.related_ids || [])
        .map(function (rid) { return CM.state.entryIndex.get(rid); })
        .filter(Boolean);
      const rightList = variants.concat(relatedProbs).slice(0, 4);
      rightList.forEach(function (rp, idx) {
        if (!added.has(rp.id)) {
          pushAtomicNode(rp, 3, idx, variants.indexOf(rp) !== -1 ? "同法变式" : "跨章关联");
          edges.push({ from: center.id, to: rp.id, type: "dep", label: variants.indexOf(rp) !== -1 ? "变式迁移" : "方法串联" });
        }
      });
    }

    // 若左侧空列，自动向左紧凑平移列号，使画布居中饱满
    const usedCols = Array.from(new Set(nodes.map(function (n) { return n.col; }))).sort(function (a, b) { return a - b; });
    const colRemap = {};
    usedCols.forEach(function (c, i) { colRemap[c] = i; });
    nodes.forEach(function (n) { n.col = colRemap[n.col]; });

    return {
      id: "__atomic__",
      isAtomic: true,
      centerEntryId: center.id,
      subject: center.subject || CM.state.activeSubject,
      title: "单条目原子因果图 · " + center.id,
      subtitle: cleanNodeLabel(center),
      summary: isEntrySpoilerLocked(center)
        ? "当前处于刷题防剧透保护态：已隐藏本题依赖的破题定理（可在右侧详情栏展开解答或解锁定理线索后查看完整因果树）。"
        : "Math 2.0 原子级有向无环子图：展示当前条目的 1–2 跳前置定义/引理（uses）、逻辑等价定理（⇔）、证伪反例（✕）与下游应用。点击任意节点可在右侧查看原文或设为新中心继续漫游。",
      nodes: nodes,
      edges: edges
    };
  }

  function applyGraphTransform() {
    const stage = document.querySelector("#graphSvgWrap .graph-stage");
    if (stage) {
      const px = Math.round(graphState.panX);
      const py = Math.round(graphState.panY);
      if (Math.abs(graphState.zoom - 1) < 0.005) {
        stage.style.transform = "translate3d(" + px + "px, " + py + "px, 0)";
      } else {
        stage.style.transform = "translate3d(" + px + "px, " + py + "px, 0) scale(" + graphState.zoom + ")";
      }
    }
    const pctEl = document.getElementById("graphZoomPct");
    if (pctEl) pctEl.textContent = Math.round(graphState.zoom * 100) + "%";
  }

  function setGraphZoom(nextZoom) {
    const wrap = document.getElementById("graphSvgWrap");
    const prevZoom = graphState.zoom;
    const clamped = Math.max(0.6, Math.min(2.2, Math.round(nextZoom * 100) / 100));
    if (wrap && prevZoom > 0) {
      const rect = wrap.getBoundingClientRect();
      const cx = rect.width / 2;
      const cy = rect.height / 2;
      const ratio = clamped / prevZoom;
      graphState.panX = cx - (cx - graphState.panX) * ratio;
      graphState.panY = cy - (cy - graphState.panY) * ratio;
    }
    graphState.zoom = clamped;
    applyGraphTransform();
  }

  function fitGraphToWrap(stageW, stageH) {
    const wrap = document.getElementById("graphSvgWrap");
    if (!wrap) return;
    const rect = wrap.getBoundingClientRect();
    const w = stageW || graphState.stageW || 920;
    const h = stageH || graphState.stageH || 500;
    if (rect.width < 40 || rect.height < 40) {
      graphState.zoom = 1;
      graphState.panX = 0;
      graphState.panY = 0;
      applyGraphTransform();
      return;
    }
    const pad = 16;
    const rawFit = Math.min((rect.width - pad) / w, (rect.height - pad) / h, 1.0);
    // 接近 1:1 时直接锁死 100% 原生像素渲染，彻底杜绝位图缩放模糊
    const scale = rawFit >= 0.9 ? 1 : Math.max(0.7, Math.round(rawFit * 100) / 100);
    graphState.zoom = scale;
    graphState.panX = Math.round((rect.width - w * scale) / 2);
    graphState.panY = Math.round((rect.height - h * scale) / 2);
    applyGraphTransform();
  }

  function resetGraphViewport() {
    fitGraphToWrap(graphState.stageW, graphState.stageH);
  }

  function shortChainTabLabel(chain) {
    const map = {
      ma_completeness: "实数完备性七大等价",
      ma_limit_continuity: "极限与连续四定理",
      ma_diff_mvt: "中值定理与 Taylor",
      ma_riemann_int: "Riemann 可积与微积分",
      ma_uniform_conv: "一致收敛四大同构",
      ma_multivar_stokes: "多元微分与 Stokes",
      aa_foundation: "多项式 · 行列式 · 秩",
      aa_watershed: "空间 → 标准形 → 欧氏/辛"
    };
    return map[chain.id] || chain.title;
  }

  async function ensureGraphLoaded() {
    if (graphState.chains) return graphState.chains;
    if (!window.__FUSED_GRAPH_DATA__) {
      await CM.filter.loadScriptOnce("data_graph.js");
    }
    graphState.chains = Array.isArray(window.__FUSED_GRAPH_DATA__) ? window.__FUSED_GRAPH_DATA__ : [];
    return graphState.chains;
  }

  async function openGraphModal(opts) {
    const options = opts || {};
    const modal = document.getElementById("graphModal");
    if (!modal) return;
    modal.classList.add("open");

    try {
      const chains = await ensureGraphLoaded();
      if (!chains.length) return;
      if (options.atomicEntryId && CM.state.entryIndex.has(options.atomicEntryId)) {
        graphState.atomicCenterId = options.atomicEntryId;
        selectGraphChain("__atomic__");
        return;
      }
      if (!graphState.atomicCenterId) {
        const seedId = CM.state.layer4EntryId || CM.state.focusedEntryId;
        if (seedId && CM.state.entryIndex.has(seedId)) {
          graphState.atomicCenterId = seedId;
        }
      }
      const matchForSubj = chains.find(function (c) {
        return c.subject === CM.state.activeSubject;
      });
      const targetId =
        graphState.activeChainId &&
        graphState.activeChainId !== "__atomic__" &&
        chains.some(function (c) {
          return c.id === graphState.activeChainId && c.subject === CM.state.activeSubject;
        })
          ? graphState.activeChainId
          : (matchForSubj || chains[0]).id;
      selectGraphChain(targetId);
    } catch (err) {
      document.getElementById("graphSvgWrap").innerHTML =
        '<div class="empty-state"><p>图谱数据加载失败：' +
        CM.utils.escapeHtml(err && err.message ? err.message : String(err)) +
        "</p></div>";
    }
  }

  function getActiveChainObject() {
    if (graphState.activeChainId === "__atomic__") {
      return graphState.atomicChain;
    }
    return (graphState.chains || []).find(function (c) {
      return c.id === graphState.activeChainId;
    }) || null;
  }

  function selectGraphChain(chainId) {
    const chains = graphState.chains || [];
    let chain = null;
    if (chainId === "__atomic__") {
      const targetCenter =
        graphState.atomicCenterId ||
        CM.state.layer4EntryId ||
        CM.state.focusedEntryId ||
        (CM.state.datasets[CM.state.activeSubject] &&
          CM.state.datasets[CM.state.activeSubject].entries[0] &&
          CM.state.datasets[CM.state.activeSubject].entries[0].id);
      graphState.atomicCenterId = targetCenter;
      graphState.atomicChain = buildAtomicEgoChain(targetCenter);
      chain = graphState.atomicChain;
    } else {
      chain = chains.find(function (c) {
        return c.id === chainId;
      });
    }
    if (!chain) return;

    graphState.activeChainId = chain.id;
    graphState.selectedNodeId = chain.isAtomic
      ? chain.centerEntryId
      : (chain.nodes.length ? chain.nodes[0].id : null);
    graphState.zoom = 1;
    graphState.panX = 0;
    graphState.panY = 0;

    // 分学科两行清晰平铺 + 原子溯源切换按钮
    const tabsEl = document.getElementById("graphChainTabs");
    if (tabsEl) {
      const maChains = chains.filter(function (c) {
        return c.subject === "math_analysis";
      });
      const aaChains = chains.filter(function (c) {
        return c.subject === "advanced_algebra";
      });
      const renderRow = function (label, list, extraHtml) {
        return (
          '<div class="graph-chain-row">' +
          '<span class="graph-chain-group-label">' +
          label +
          "</span>" +
          list
            .map(function (c) {
              const act = c.id === chain.id ? " active" : "";
              return (
                '<button type="button" class="graph-chain-tab' +
                act +
                '" data-graph-chain="' +
                CM.utils.escapeHtml(c.id) +
                '" title="' +
                CM.utils.escapeHtml(c.title) +
                '">' +
                CM.utils.escapeHtml(shortChainTabLabel(c)) +
                "</button>"
              );
            })
            .join("") +
          (extraHtml || "") +
          "</div>"
        );
      };
      const seedCenter = graphState.atomicCenterId || CM.state.layer4EntryId || CM.state.focusedEntryId;
      const atomicTabLabel = seedCenter ? ("原子因果子图 · " + seedCenter) : "单条目原子因果子图";
      const atomicBtnHtml =
        '<button type="button" class="graph-chain-tab is-atomic-tab' +
        (chain.isAtomic ? " active" : "") +
        '" data-graph-chain="__atomic__" title="切换到 Math 2.0 条目级原子依赖与反例证伪视图">' +
        CM.utils.escapeHtml(atomicTabLabel) +
        "</button>";
      tabsEl.innerHTML =
        renderRow("数学分析", maChains) +
        renderRow("高等代数", aaChains, atomicBtnHtml);
    }

    const subEl = document.getElementById("graphSubtitle");
    if (subEl) subEl.textContent = chain.title + (chain.subtitle ? " · " + chain.subtitle : "");
    const sumEl = document.getElementById("graphChainSummary");
    if (sumEl) sumEl.textContent = chain.summary;

    renderGraphSvg(chain);
    renderGraphDetail(chain);
  }

  function updateGraphSelectionVisuals(chain) {
    const wrap = document.getElementById("graphSvgWrap");
    if (!wrap || !chain) return;
    const selId = graphState.selectedNodeId;
    const neighborIds = new Set();
    if (selId) {
      neighborIds.add(selId);
      chain.edges.forEach(function (e) {
        if (e.from === selId) neighborIds.add(e.to);
        if (e.to === selId) neighborIds.add(e.from);
      });
    }

    wrap.querySelectorAll("[data-graph-node]").forEach(function (el) {
      const nid = el.getAttribute("data-graph-node");
      el.classList.toggle("is-selected", nid === selId);
      el.classList.toggle("is-neighbor", Boolean(selId && nid !== selId && neighborIds.has(nid)));
      el.classList.toggle("is-dim", Boolean(selId && !neighborIds.has(nid)));
    });

    wrap.querySelectorAll(".graph-edge").forEach(function (pathEl) {
      const f = pathEl.getAttribute("data-from");
      const t = pathEl.getAttribute("data-to");
      const isEquiv = pathEl.getAttribute("data-equiv") === "1";
      const isRefute = pathEl.getAttribute("data-refute") === "1";
      const isConnected = Boolean(selId && (f === selId || t === selId));
      pathEl.classList.toggle("is-highlight", isConnected);
      pathEl.classList.toggle("is-dim", Boolean(selId && !isConnected));
      if (isRefute) {
        pathEl.setAttribute("marker-end", "url(#arrow-rose)");
      } else {
        pathEl.setAttribute("marker-end", isConnected ? "url(#arrow-amber)" : "url(#arrow-muted)");
      }
      if (isEquiv) {
        pathEl.setAttribute("marker-start", isConnected ? "url(#arrow-amber-start)" : "url(#arrow-muted-start)");
      }
    });

    wrap.querySelectorAll(".graph-edge-pill").forEach(function (lblEl) {
      const f = lblEl.getAttribute("data-from");
      const t = lblEl.getAttribute("data-to");
      const isConnected = Boolean(selId && (f === selId || t === selId));
      lblEl.classList.toggle("is-highlight", isConnected);
      lblEl.classList.toggle("is-dim", Boolean(selId && !isConnected));
    });
  }

  function selectGraphNode(nodeId) {
    const chain = getActiveChainObject();
    if (!chain) return;
    graphState.selectedNodeId = nodeId;
    updateGraphSelectionVisuals(chain);
    renderGraphDetail(chain);
    CM.utils.playSaoSfx("select");
  }

  function cubicBezierPoint(p0, p1, p2, p3, t) {
    const mt = 1 - t;
    const x =
      mt * mt * mt * p0.x +
      3 * mt * mt * t * p1.x +
      3 * mt * t * t * p2.x +
      t * t * t * p3.x;
    const y =
      mt * mt * mt * p0.y +
      3 * mt * mt * t * p1.y +
      3 * mt * t * t * p2.y +
      t * t * t * p3.y;
    return { x: x, y: y };
  }

  function renderGraphSvg(chain) {
    const wrap = document.getElementById("graphSvgWrap");
    if (!wrap) return;

    const wrapRect = wrap.getBoundingClientRect();
    const availW = wrapRect.width > 300 ? wrapRect.width : 960;
    const availH = wrapRect.height > 260 ? wrapRect.height : 560;

    const nodeLookup = {};
    chain.nodes.forEach(function (n) {
      nodeLookup[n.id] = n;
    });
    const hasLeftArc = chain.edges.some(function (e) {
      const a = nodeLookup[e.from];
      const b = nodeLookup[e.to];
      return a && b && a.col === 0 && b.col === 0 && Math.abs(b.row - a.row) >= 2;
    });

    const hasIntermediateNode = function (c1, c2, targetRow) {
      return chain.nodes.some(function (n) {
        return n.col > c1 && n.col < c2 && n.row === targetRow;
      });
    };
    const hasTopBypass = chain.edges.some(function (e) {
      const a = nodeLookup[e.from];
      const b = nodeLookup[e.to];
      return a && b && a.row === 0 && b.row === 0 && b.col - a.col >= 2 && hasIntermediateNode(a.col, b.col, 0);
    });

    const padX = hasLeftArc ? 58 : 16;
    const padY = hasTopBypass ? 54 : 26;
    const rightPad = 14;
    const targetSpan = Math.max(760, Math.min(1120, availW - 8));
    const innerSpan = targetSpan - padX - rightPad;
    const colGap = Math.round(Math.max(68, Math.min(104, innerSpan * 0.098)));
    const nodeW = Math.round(Math.max(128, Math.min(204, (innerSpan - colGap * 3) / 4)));
    const colStep = nodeW + colGap;
    const maxRowIdx = chain.nodes.reduce(function (acc, n) {
      return Math.max(acc, chain.isAtomic ? n.row : Math.min(n.row, 2));
    }, 1);
    const rowStep = chain.isAtomic
      ? Math.round(Math.max(118, Math.min(148, (availH - padY - 90) / Math.max(2, maxRowIdx))))
      : Math.round(Math.max(140, Math.min(182, (availH - padY - 120) / 2)));

    // 1. 先渲染真实 HTML SAO 节点卡片（原生 1:1 像素，自动折行、零截断）
    const nodesHtml = chain.nodes
      .map(function (n) {
        const effRow = chain.isAtomic ? n.row : Math.min(n.row, 2);
        const x = padX + Math.min(n.col, 3) * colStep;
        const y = padY + effRow * rowStep;
        const extraCls =
          (n.isCenter ? " is-atomic-center" : "") +
          (n.isRefuter || n.isRefuteTarget ? " is-refute-node" : "");
        const cntLabel = n.isAtomicNode
          ? CM.utils.escapeHtml(n.badgeText || n.id)
          : (n.totalMatched || 0) + " 条";
        return (
          '<button type="button" class="graph-node-card' +
          extraCls +
          '" data-graph-node="' +
          CM.utils.escapeHtml(n.id) +
          '" style="left:' +
          x +
          "px;top:" +
          y +
          "px;width:" +
          nodeW +
          'px;">' +
          '<div class="graph-node-card-top">' +
          '<span class="graph-node-card-sub">' +
          CM.utils.escapeHtml(n.sub || "CORE") +
          "</span>" +
          '<span class="graph-node-card-cnt">' +
          cntLabel +
          "</span>" +
          "</div>" +
          '<div class="graph-node-card-title">' +
          CM.render.renderInlineMathText(n.label, "") +
          "</div>" +
          "</button>"
        );
      })
      .join("");

    wrap.innerHTML =
      '<div class="graph-stage" id="graphStage">' +
      '<svg class="graph-svg" xmlns="http://www.w3.org/2000/svg"></svg>' +
      '<div class="graph-nodes-layer">' +
      nodesHtml +
      "</div>" +
      '<div class="graph-edges-overlay"></div>' +
      "</div>";

    const stage = document.getElementById("graphStage");
    const svg = stage ? stage.querySelector(".graph-svg") : null;
    const overlay = stage ? stage.querySelector(".graph-edges-overlay") : null;
    if (!stage || !svg || !overlay) return;

    // 2. 测量每个卡片实际宽高，建立精确端口坐标
    const boxMap = {};
    let maxRight = 0;
    let maxBottom = 0;
    chain.nodes.forEach(function (n) {
      const el = stage.querySelector('[data-graph-node="' + CSS.escape(n.id) + '"]');
      if (!el) return;
      const x = el.offsetLeft;
      const y = el.offsetTop;
      const w = el.offsetWidth || nodeW;
      const h = el.offsetHeight || 86;
      boxMap[n.id] = {
        id: n.id,
        col: Math.min(n.col, 3),
        row: chain.isAtomic ? n.row : Math.min(n.row, 2),
        x: x,
        y: y,
        w: w,
        h: h,
        cx: x + w / 2,
        cy: y + h / 2
      };
      if (x + w > maxRight) maxRight = x + w;
      if (y + h > maxBottom) maxBottom = y + h;
    });

    const hasBackEdge = chain.edges.some(function (e) {
      const b1 = boxMap[e.from];
      const b2 = boxMap[e.to];
      return b1 && b2 && b2.col < b1.col;
    });

    const stageW = Math.max(720, Math.round(maxRight + 16));
    const stageH = Math.max(400, Math.round(maxBottom + (hasBackEdge ? 76 : 28)));
    graphState.stageW = stageW;
    graphState.stageH = stageH;

    stage.style.width = stageW + "px";
    stage.style.height = stageH + "px";
    svg.setAttribute("viewBox", "0 0 " + stageW + " " + stageH);
    svg.setAttribute("width", String(stageW));
    svg.setAttribute("height", String(stageH));

    // 3. 路由三次 Bézier 连线 + 避让算法放置边标签
    const edgePaths = [];
    const placedLabels = [];
    const labelHtmls = [];

    chain.edges.forEach(function (e, idx) {
      const b1 = boxMap[e.from];
      const b2 = boxMap[e.to];
      if (!b1 || !b2) return;

      let p0;
      let p1;
      let p2;
      let p3;

      if (b2.col < b1.col) {
        // 回边：从起点底边出发，绕过所有底层节点抵达终点底边
        p0 = { x: b1.cx, y: b1.y + b1.h + 2 };
        p3 = { x: b2.cx, y: b2.y + b2.h + 7 };
        const arcY = maxBottom + 54;
        p1 = { x: p0.x, y: arcY };
        p2 = { x: p3.x, y: arcY };
      } else if (b2.col === b1.col) {
        // 同列连线
        if (Math.abs(b2.row - b1.row) >= 2) {
          // 跨行同列（例如 Stolz (0,2) -> Heine (0,0)）：走左侧外弧绕过中间行
          const arcX = Math.max(26, b1.x - 38);
          p0 = { x: b1.x - 2, y: b1.cy };
          p3 = { x: b2.x - 7, y: b2.cy };
          p1 = { x: arcX, y: p0.y };
          p2 = { x: arcX, y: p3.y };
        } else if (b2.row > b1.row) {
          // 向下
          p0 = { x: b1.cx, y: b1.y + b1.h + 2 };
          p3 = { x: b2.cx, y: b2.y - 7 };
          const midY = (p0.y + p3.y) / 2;
          p1 = { x: p0.x, y: midY };
          p2 = { x: p3.x, y: midY };
        } else {
          // 向上
          p0 = { x: b1.cx, y: b1.y - 2 };
          p3 = { x: b2.cx, y: b2.y + b2.h + 7 };
          const midY = (p0.y + p3.y) / 2;
          p1 = { x: p0.x, y: midY };
          p2 = { x: p3.x, y: midY };
        }
      } else {
        // 正向列间连线
        p0 = { x: b1.x + b1.w + 2, y: b1.cy };
        p3 = { x: b2.x - 7, y: b2.cy };
        const span = b2.col - b1.col;
        const dx = p3.x - p0.x;
        if (span >= 2 && b1.row === b2.row && hasIntermediateNode(b1.col, b2.col, b1.row)) {
          const bypass = b1.row === 0 ? -98 : 98;
          p1 = { x: p0.x + dx * 0.3, y: p0.y + bypass };
          p2 = { x: p3.x - dx * 0.3, y: p3.y + bypass };
        } else {
          p1 = { x: p0.x + dx * 0.46, y: p0.y };
          p2 = { x: p3.x - dx * 0.46, y: p3.y };
        }
      }

      const pathD =
        "M " +
        p0.x.toFixed(1) +
        " " +
        p0.y.toFixed(1) +
        " C " +
        p1.x.toFixed(1) +
        " " +
        p1.y.toFixed(1) +
        ", " +
        p2.x.toFixed(1) +
        " " +
        p2.y.toFixed(1) +
        ", " +
        p3.x.toFixed(1) +
        " " +
        p3.y.toFixed(1);

      const isEquiv = e.type === "equiv";
      const isRefute = e.type === "refute";
      edgePaths.push(
        '<path class="graph-edge' +
          (isEquiv ? " is-equiv" : "") +
          (isRefute ? " is-refute" : "") +
          '" data-from="' +
          CM.utils.escapeHtml(e.from) +
          '" data-to="' +
          CM.utils.escapeHtml(e.to) +
          '" data-equiv="' +
          (isEquiv ? "1" : "0") +
          '" data-refute="' +
          (isRefute ? "1" : "0") +
          '" d="' +
          pathD +
          '" />'
      );

      if (e.label) {
        // 寻找曲线上无碰撞的标签点
        const tCandidates = [0.5, 0.38, 0.62, 0.3, 0.7];
        let bestPt = cubicBezierPoint(p0, p1, p2, p3, 0.5);
        for (let ti = 0; ti < tCandidates.length; ti++) {
          const cand = cubicBezierPoint(p0, p1, p2, p3, tCandidates[ti]);
          const hitsExisting = placedLabels.some(function (pl) {
            return Math.abs(pl.x - cand.x) < 92 && Math.abs(pl.y - cand.y) < 24;
          });
          const hitsNode = Object.keys(boxMap).some(function (k) {
            const bx = boxMap[k];
            return Math.abs(cand.x - bx.cx) < bx.w / 2 + Math.min(44, colGap * 0.5) && Math.abs(cand.y - bx.cy) < bx.h / 2 + 15;
          });
          if (!hitsExisting && !hitsNode) {
            bestPt = cand;
            break;
          }
        }
        // 同行相邻列水平边，标签水平精确置于两卡间距正中
        if (b2.col === b1.col + 1 && b2.row === b1.row) {
          bestPt = { x: (b1.x + b1.w + b2.x) / 2, y: bestPt.y };
        }
        // 轻微兜底垂直错位，避免多条交叉边中点叠字
        if (
          placedLabels.some(function (pl) {
            return Math.abs(pl.x - bestPt.x) < 76 && Math.abs(pl.y - bestPt.y) < 22;
          })
        ) {
          bestPt = { x: bestPt.x, y: bestPt.y + (idx % 2 === 0 ? -20 : 20) };
        }
        placedLabels.push(bestPt);

        const pillMaxW = Math.max(54, colGap - 14);
        labelHtmls.push(
          '<div class="graph-edge-pill' +
            (isRefute ? " is-refute-pill" : "") +
            '" data-from="' +
            CM.utils.escapeHtml(e.from) +
            '" data-to="' +
            CM.utils.escapeHtml(e.to) +
            '" style="left:' +
            Math.round(bestPt.x) +
            "px;top:" +
            Math.round(bestPt.y) +
            "px;max-width:" +
            pillMaxW +
            'px;">' +
            CM.utils.escapeHtml(e.label) +
            "</div>"
        );
      }
    });

    svg.innerHTML =
      "<defs>" +
      '<marker id="arrow-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">' +
      '<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--sao-border-strong)" />' +
      "</marker>" +
      '<marker id="arrow-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">' +
      '<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--sao-amber)" />' +
      "</marker>" +
      '<marker id="arrow-muted-start" viewBox="0 0 10 10" refX="2" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">' +
      '<path d="M 10 1 L 0 5 L 10 9 z" fill="var(--sao-border-strong)" />' +
      "</marker>" +
      '<marker id="arrow-amber-start" viewBox="0 0 10 10" refX="2" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">' +
      '<path d="M 10 1 L 0 5 L 10 9 z" fill="var(--sao-amber)" />' +
      "</marker>" +
      '<marker id="arrow-rose" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">' +
      '<path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626" />' +
      "</marker>" +
      "</defs>" +
      edgePaths.join("");

    overlay.innerHTML = labelHtmls.join("");

    updateGraphSelectionVisuals(chain);
    fitGraphToWrap(stageW, stageH);
    requestAnimationFrame(function () {
      fitGraphToWrap(stageW, stageH);
    });
  }

  function renderGraphDetail(chain) {
    const pane = document.getElementById("graphDetailPane");
    if (!pane) return;
    const node = chain.nodes.find(function (n) {
      return n.id === graphState.selectedNodeId;
    });
    if (!node) {
      pane.innerHTML = '<div class="empty-state"><p>点击左侧任意节点查看关联定理</p></div>';
      return;
    }

    if (chain.isAtomic && node.entryId) {
      const entry = CM.state.entryIndex.get(node.entryId);
      if (!entry) {
        pane.innerHTML = '<div class="empty-state"><p>未找到该节点详情</p></div>';
        return;
      }
      const refuteHtml = node.refuteCondition
        ? '<div class="atomic-refute-callout">' +
          '<div class="atomic-refute-kicker">✕ 反例边界与缺失前提</div>' +
          '<div>' + CM.render.renderInlineMathText(node.refuteCondition, "") + "</div>" +
          "</div>"
        : "";
      const roamBtnHtml =
        entry.id !== chain.centerEntryId
          ? '<button type="button" class="sao-cmd-btn is-active" data-atomic-roam="' +
            CM.utils.escapeHtml(entry.id) +
            '">设为溯源中心（漫游此节点）</button>'
          : '<span class="atomic-center-tag">● 当前溯源中心</span>';
      pane.innerHTML =
        '<div class="graph-node-head">' +
        '<div class="atomic-detail-eyebrow">' +
        CM.utils.escapeHtml(entry.id + " · " + (entry.type || "") + " · " + (entry.chapterTitle || "")) +
        "</div>" +
        "<h4>" +
        CM.render.renderInlineMathText(entry.frameworkTitle || entry.title || entry.id, "") +
        "</h4>" +
        '<div class="atomic-detail-actions">' +
        roamBtnHtml +
        '<button type="button" class="sao-cmd-btn" data-jump-entry="' +
        CM.utils.escapeHtml(entry.id) +
        '" data-jump-subj="' +
        CM.utils.escapeHtml(entry.subject || chain.subject) +
        '">直达书桌详览 →</button>' +
        "</div>" +
        "</div>" +
        refuteHtml +
        '<div class="atomic-detail-prose math-prose">' +
        CM.render.renderMathMarkdown(entry.primary || "", "") +
        "</div>";
      return;
    }

    const buildGroup = function (label, items) {
      if (!items || items.length === 0) return "";
      return (
        '<div class="graph-ref-group">' +
        '<div class="graph-ref-group-title">' +
        CM.utils.escapeHtml(label) +
        " (" +
        items.length +
        ")</div>" +
        items
          .map(function (it) {
            return (
              '<button type="button" class="graph-ref-item" data-jump-entry="' +
              CM.utils.escapeHtml(it.id) +
              '" data-jump-subj="' +
              CM.utils.escapeHtml(chain.subject) +
              '">' +
              '<div class="graph-ref-title">' +
              CM.render.renderInlineMathText(it.title, "") +
              "</div>" +
              '<div class="graph-ref-meta">' +
              CM.utils.escapeHtml(it.source + " · " + it.type + " · " + it.chapter) +
              "</div>" +
              "</button>"
            );
          })
          .join("") +
        "</div>"
      );
    };

    const buildProblemGroup = function (label, items) {
      if (!items || items.length === 0) return "";
      return (
        '<div class="graph-ref-group">' +
        '<div class="graph-ref-group-title">' +
        CM.utils.escapeHtml(label) +
        " (" +
        items.length +
        ")</div>" +
        items
          .map(function (it) {
            const tierLabel = it.tier === "core" ? "精刷" : (it.tier === "challenge" ? "进阶" : "备查");
            const metaParts = [tierLabel];
            if (it.difficulty) metaParts.push(it.difficulty);
            if (it.section) metaParts.push("§" + it.section);
            if (it.source) metaParts.push(it.source);
            return (
              '<button type="button" class="graph-ref-item graph-prob-item" data-jump-entry="' +
              CM.utils.escapeHtml(it.id) +
              '" data-jump-subj="' +
              CM.utils.escapeHtml(chain.subject) +
              '">' +
              '<div class="graph-ref-title">' +
              '<span class="graph-prob-badge">' +
              CM.utils.escapeHtml(tierLabel) +
              "</span>" +
              CM.render.renderInlineMathText(it.title, "") +
              "</div>" +
              '<div class="graph-ref-meta">' +
              CM.utils.escapeHtml(metaParts.join(" · ")) +
              "</div>" +
              "</button>"
            );
          })
          .join("") +
        "</div>"
      );
    };

    pane.innerHTML =
      '<div class="graph-node-head">' +
      "<h4>" +
      CM.render.renderInlineMathText(node.label, "") +
      "</h4>" +
      "<p>" +
      CM.utils.escapeHtml(node.sub) +
      " · 融合库共关联 " +
      node.totalMatched +
      " 条知识" +
      (node.problems && node.problems.length ? " · " + node.problems.length + " 道代表精刷题" : "") +
      "（点击直达）</p>" +
      "</div>" +
      buildProblemGroup("代表精刷题", node.problems) +
      buildGroup("主线核心定理", node.core) +
      buildGroup("原书拓展与多书深化", node.supp) +
      buildGroup("李扬强化结论", node.liyang);
  }

  async function jumpToEntryFromGraph(entryId, subjectKey) {
    document.getElementById("graphModal").classList.remove("open");
    if (CM.ui && typeof CM.ui.savePreFocusScopeIfNeeded === "function") {
      CM.ui.savePreFocusScopeIfNeeded();
    }
    if (subjectKey && subjectKey !== CM.state.activeSubject) {
      await CM.actions.switchSubject(subjectKey);
    }
    CM.state.statusFilter = "all";
    CM.state.selectedTopic = "all";
    CM.state.selectedStage = "all";
    CM.state.selectedSource = "all";
    CM.state.selectedType = "all";
    CM.state.selectedDiff = "all";
    CM.state.selectedVol = "all";
    CM.state.selectedChap = "all";
    CM.state.selectedSec = "all";
    CM.state.selectedTag = "all";
    CM.state.searchQuery = "";
    CM.state.focusedEntryId = entryId;
    CM.state.currentPage = 1;
    CM.state.expandedIds.add(entryId);

    const searchInput = document.getElementById("searchInput");
    if (searchInput) searchInput.value = "";

    CM.ui.syncNavModeButtons();
    CM.ui.renderSidebarFilters();
    CM.ui.renderSubfilterBar();
    CM.ui.setLayerDepth("desk");
    CM.ui.openLayer4Inspector(entryId, "inspector");
    const scrollEl = document.getElementById("contentScroll");
    if (scrollEl) scrollEl.scrollTop = 0;
    CM.utils.showToast("已定位至该条目（Layer 04 已同步展开详情）");
  }

  function bindGraphEvents() {
    const chainTabs = document.getElementById("graphChainTabs");
    if (chainTabs) {
      chainTabs.addEventListener("click", function (e) {
        const btn = e.target.closest("[data-graph-chain]");
        if (!btn) return;
        selectGraphChain(btn.getAttribute("data-graph-chain"));
      });
    }

    const graphWrap = document.getElementById("graphSvgWrap");
    if (graphWrap) {
      graphWrap.addEventListener("click", function (e) {
        if (graphState.justDragged) {
          graphState.justDragged = false;
          return;
        }
        const nodeEl = e.target.closest("[data-graph-node]");
        if (!nodeEl) return;
        selectGraphNode(nodeEl.getAttribute("data-graph-node"));
      });

      graphWrap.addEventListener(
        "wheel",
        function (e) {
          e.preventDefault();
          const delta = e.deltaY < 0 ? 0.14 : -0.14;
          setGraphZoom(graphState.zoom + delta);
        },
        { passive: false }
      );

      graphWrap.addEventListener("pointerdown", function (e) {
        if (e.button !== 0) return;
        graphState.isPanning = true;
        graphState.justDragged = false;
        graphState.dragStartX = e.clientX;
        graphState.dragStartY = e.clientY;
        graphState.originPanX = graphState.panX;
        graphState.originPanY = graphState.panY;
        graphWrap.classList.add("is-panning");
      });

      window.addEventListener("pointermove", function (e) {
        if (!graphState.isPanning) return;
        const dx = e.clientX - graphState.dragStartX;
        const dy = e.clientY - graphState.dragStartY;
        if (Math.hypot(dx, dy) > 5) graphState.justDragged = true;
        graphState.panX = graphState.originPanX + dx;
        graphState.panY = graphState.originPanY + dy;
        applyGraphTransform();
      });

      window.addEventListener("pointerup", function () {
        if (!graphState.isPanning) return;
        graphState.isPanning = false;
        graphWrap.classList.remove("is-panning");
      });
    }

    const zoomInBtn = document.getElementById("graphZoomInBtn");
    const zoomOutBtn = document.getElementById("graphZoomOutBtn");
    const zoomResetBtn = document.getElementById("graphZoomResetBtn");
    if (zoomInBtn) zoomInBtn.addEventListener("click", function () { setGraphZoom(graphState.zoom + 0.2); });
    if (zoomOutBtn) zoomOutBtn.addEventListener("click", function () { setGraphZoom(graphState.zoom - 0.2); });
    if (zoomResetBtn) zoomResetBtn.addEventListener("click", function () { resetGraphViewport(); });

    const detailPane = document.getElementById("graphDetailPane");
    if (detailPane) {
      detailPane.addEventListener("click", function (e) {
        const roamBtn = e.target.closest("[data-atomic-roam]");
        if (roamBtn) {
          const nextId = roamBtn.getAttribute("data-atomic-roam");
          if (nextId && CM.state.entryIndex.has(nextId)) {
            CM.utils.playSaoSfx("select");
            graphState.atomicCenterId = nextId;
            selectGraphChain("__atomic__");
          }
          return;
        }
        const refBtn = e.target.closest("[data-jump-entry]");
        if (!refBtn) return;
        const eid = refBtn.getAttribute("data-jump-entry");
        const subj = refBtn.getAttribute("data-jump-subj");
        jumpToEntryFromGraph(eid, subj);
      });
    }
  }

  Object.assign(CM.graph, {
    graphState, isEntrySpoilerLocked, buildAtomicEgoChain, getActiveChainObject,
    applyGraphTransform, setGraphZoom, fitGraphToWrap, resetGraphViewport,
    shortChainTabLabel, ensureGraphLoaded, openGraphModal, selectGraphChain,
    updateGraphSelectionVisuals, selectGraphNode, cubicBezierPoint,
    renderGraphSvg, renderGraphDetail, jumpToEntryFromGraph, bindGraphEvents
  });
})();
