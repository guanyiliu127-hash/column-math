/**
 * math_render.js — SRS 状态标签与带增量缓存的 KaTeX + Markdown 渲染引擎
 */
(function () {
  "use strict";
  const CM = window.ColumnMath;

  const MAX_INLINE_CACHE = 1500;
  const MAX_MD_CACHE = 1000;
  const inlineCache = new Map();
  const markdownCache = new Map();

  function setBoundedCache(cache, key, value, maxSize) {
    if (cache.size >= maxSize) {
      const oldest = cache.keys().next().value;
      if (oldest !== undefined) cache.delete(oldest);
    }
    cache.set(key, value);
    return value;
  }

  function clearRenderCaches() {
    inlineCache.clear();
    markdownCache.clear();
  }

  function isItemInReviewQueue(id, nowTs) {
    const st = CM.state.userProgress.status[id];
    if (st === "review") return true;
    if (st === "mastered") {
      const meta = CM.state.userProgress.reviewMeta[id];
      if (meta && typeof meta.nextReviewAt === "number" && meta.nextReviewAt <= nowTs) {
        return true;
      }
    }
    return false;
  }

  function isItemDueNow(id, nowTs) {
    const st = CM.state.userProgress.status[id];
    const meta = CM.state.userProgress.reviewMeta[id];
    if (st === "review") {
      return !meta || typeof meta.nextReviewAt !== "number" || meta.nextReviewAt <= nowTs;
    }
    if (st === "mastered") {
      return Boolean(meta && typeof meta.nextReviewAt === "number" && meta.nextReviewAt <= nowTs);
    }
    return false;
  }

  function buildStatusMetaHtml(id) {
    const st = CM.state.userProgress.status[id];
    const meta = CM.state.userProgress.reviewMeta[id];
    const now = Date.now();

    if (st === "review") {
      return '<span class="status-dot-tag"><span class="s-dot review"></span>待复盘</span>';
    }
    if (st === "mastered") {
      if (meta && typeof meta.nextReviewAt === "number") {
        const diffMs = meta.nextReviewAt - now;
        const r = meta.count ? "第" + meta.count + "轮" : "";
        if (diffMs <= 0) {
          return '<span class="status-dot-tag"><span class="s-dot review"></span>到期复盘 ' + CM.utils.escapeHtml(r) + "</span>";
        }
        const daysLeft = Math.max(1, Math.ceil(diffMs / CM.cfg.DAY_MS));
        return '<span class="status-dot-tag"><span class="s-dot mastered"></span>已掌握 · ' + daysLeft + "天后复盘</span>";
      }
      return '<span class="status-dot-tag"><span class="s-dot mastered"></span>已掌握</span>';
    }
    return "";
  }

  function renderLatexSnippet(latexRaw, displayMode) {
    let tex = String(latexRaw || "").trim();
    if (!tex) return "";

    if (tex.indexOf("\\begin{aligned}") !== -1 && tex.indexOf("\\tag{") !== -1) {
      let extractedTag = "";
      tex = tex.replace(/\\tag\{([^}]*)\}/g, function (_, t) {
        extractedTag = t;
        return "";
      });
      if (extractedTag) {
        tex = tex + " \\tag{" + extractedTag + "}";
      }
    }

    if (window.katex && typeof window.katex.renderToString === "function") {
      try {
        const katexMacros = Object.assign(
          {
            "\\sh": "\\sinh",
            "\\ch": "\\cosh"
          },
          CM.cfg.KATEX_MACROS || {}
        );
        return window.katex.renderToString(tex, {
          displayMode: Boolean(displayMode),
          throwOnError: false,
          strict: false,
          trust: false,
          macros: katexMacros
        });
      } catch (err) {
        return '<code class="latex-fallback">' + CM.utils.escapeHtml(tex) + "</code>";
      }
    }
    return displayMode ? "$$" + CM.utils.escapeHtml(tex) + "$$" : "$" + CM.utils.escapeHtml(tex) + "$";
  }

  function applyHighlight(htmlFragment, highlightQuery) {
    if (!highlightQuery || !highlightQuery.trim()) return htmlFragment;
    const words = Array.from(
      new Set(
        highlightQuery
          .trim()
          .split(/\s+/)
          .filter(Boolean)
          .map(function (w) {
            return w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
          })
      )
    ).sort(function (a, b) {
      return b.length - a.length;
    });
    if (!words.length) return htmlFragment;

    let re;
    try {
      re = new RegExp("(" + words.join("|") + ")", "gi");
    } catch (e) {
      return htmlFragment;
    }

    // 仅对 HTML 标签、实体与数学占位符之外的纯文本段做高亮，防止破坏公式还原或标签属性
    const tokenRe = /(<[^>]+>|\u0000M(?:B|I)?_\d+\u0000|&(?:[a-zA-Z][a-zA-Z0-9]*|#\d+|#x[0-9a-fA-F]+);)/g;
    const parts = String(htmlFragment).split(tokenRe);
    for (let i = 0; i < parts.length; i += 2) {
      if (parts[i]) {
        parts[i] = parts[i].replace(re, '<mark class="search-hl">$1</mark>');
      }
    }
    return parts.join("");
  }

  function applyInlineMarkdown(escapedText) {
    let out = escapedText.replace(/\*\*([^*]+?)\*\*/g, "<strong>$1</strong>");
    out = out.replace(/(^|[^\*])\*([^\s*][^*]*?[^\s*]|[^\s*])\*(?!\*)/g, "$1<em>$2</em>");
    out = out.replace(/`([^`]+?)`/g, "<code>$1</code>");
    return out;
  }

  function renderInlineMathText(rawText, highlightQuery) {
    if (!rawText) return "";
    const store = [];
    let text = String(rawText);

    text = text.replace(/\$\$([\s\S]*?)\$\$/g, function (_, tex) {
      const id = store.length;
      store.push({ tex: tex, display: false });
      return "\u0000M_" + id + "\u0000";
    });
    text = text.replace(/\$([^\n$]+?)\$/g, function (_, tex) {
      const id = store.length;
      store.push({ tex: tex, display: false });
      return "\u0000M_" + id + "\u0000";
    });

    text = CM.utils.escapeHtml(text);
    text = applyInlineMarkdown(text);
    text = applyHighlight(text, highlightQuery);

    return text.replace(/\u0000M_(\d+)\u0000/g, function (_, idxStr) {
      const item = store[Number(idxStr)];
      return item ? renderLatexSnippet(item.tex, false) : "";
    });
  }

  function renderMathMarkdown(rawText, highlightQuery) {
    if (!rawText) return "";
    const store = [];
    let text = String(rawText);

    text = text.replace(/\$\$([\s\S]*?)\$\$/g, function (_, tex) {
      const id = store.length;
      store.push({ tex: tex, display: true });
      return "\u0000MB_" + id + "\u0000";
    });

    text = text.replace(/\$([^\n$]+?)\$/g, function (_, tex) {
      const id = store.length;
      store.push({ tex: tex, display: false });
      return "\u0000MI_" + id + "\u0000";
    });

    text = CM.utils.escapeHtml(text);
    text = applyInlineMarkdown(text);
    text = text.replace(/^#{1,4}\s+(.+)$/gm, '<strong class="md-heading">$1</strong>');

    const blocks = text.split(/\n{2,}/);
    const htmlBlocks = blocks.map(function (blk) {
      const trimmed = blk.trim();
      if (!trimmed) return "";
      if (/^(?:-{3,}|\*{3,})$/.test(trimmed)) {
        return '<hr class="md-hr">';
      }
      const lines = trimmed.split("\n");
      const allBullets = lines.every(function (ln) {
        return /^[-*•]\s+/.test(ln.trim());
      });
      if (allBullets && lines.length >= 1) {
        return (
          "<ul>" +
          lines
            .map(function (ln) {
              return "<li>" + ln.trim().replace(/^[-*•]\s+/, "") + "</li>";
            })
            .join("") +
          "</ul>"
        );
      }
      const allOrdered = lines.length >= 2 && lines.every(function (ln) {
        return /^\d+\.\s+/.test(ln.trim());
      });
      if (allOrdered) {
        return (
          "<ol>" +
          lines
            .map(function (ln) {
              return "<li>" + ln.trim().replace(/^\d+\.\s+/, "") + "</li>";
            })
            .join("") +
          "</ol>"
        );
      }
      return "<p>" + lines.join("<br>") + "</p>";
    });

    let html = applyHighlight(htmlBlocks.join(""), highlightQuery);

    html = html.replace(/\u0000M(B|I)_(\d+)\u0000/g, function (_, kind, idxStr) {
      const item = store[Number(idxStr)];
      if (!item) return "";
      return renderLatexSnippet(item.tex, kind === "B");
    });

    return html;
  }

  const _rawRenderInline = renderInlineMathText;
  renderInlineMathText = function (rawText, highlightQuery) {
    if (!highlightQuery && rawText && typeof rawText === "string") {
      const hit = inlineCache.get(rawText);
      if (hit !== undefined) return hit;
      return setBoundedCache(inlineCache, rawText, _rawRenderInline(rawText, ""), MAX_INLINE_CACHE);
    }
    return _rawRenderInline(rawText, highlightQuery);
  };

  const _rawRenderMd = renderMathMarkdown;
  renderMathMarkdown = function (rawText, highlightQuery) {
    if (!highlightQuery && rawText && typeof rawText === "string") {
      const hit = markdownCache.get(rawText);
      if (hit !== undefined) return hit;
      return setBoundedCache(markdownCache, rawText, _rawRenderMd(rawText, ""), MAX_MD_CACHE);
    }
    return _rawRenderMd(rawText, highlightQuery);
  };

  Object.assign(CM.render, {
    clearRenderCaches, isItemInReviewQueue, isItemDueNow, buildStatusMetaHtml,
    renderLatexSnippet, applyHighlight, renderInlineMathText, renderMathMarkdown
  });
})();
