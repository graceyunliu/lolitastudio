// Studio UX check. Paste into the Studio page (Claude in Chrome javascript tool) or run with Playwright.
// Limits mirror rules/ux-budget.yaml. Known limits (independent check, Dec 6): measures the first screen of each tab only, not windows or
// drawers; Chinese is counted per two characters; repeated placeholders count every time. Returns {tab: {pass, words_above_fold, primary, banned:[...], fails:[...]}}.
(async () => {
  const LIM = { words: 150, primary: 1 };
  const BANNED = [/\bL\d{3}\b/g, /\bAGE-\d+\b/g, /\bSIG-\d+\b/g, /\.(yaml|json|jsonl|md)\b/g, /\b(pipeline|projects|kb)\//g,
                  /\b(seat|gate|capability|provenance|knowledge pack)s?\b/gi];
  const vis = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none"; };
  function measure() {
    let above = 0; const hits = []; const H = innerHeight;
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const p = n.parentElement;
      if (!p || !vis(p) || ["SCRIPT", "STYLE"].includes(p.tagName) || p.closest("#pop")) continue;
      if (p.closest("details:not([open])") && !p.closest("summary")) continue;
      if (p.getBoundingClientRect().top >= H) continue;
      if (p.closest("[data-content], .rmsg, textarea")) continue;   // the project's own words (shot lists, script, chat) are content, not Studio talking
      above += (n.textContent.match(/[A-Za-z]+|[一-鿿]{1,2}/g) || []).length;
      if (!p.closest(".rmsg")) for (const re of BANNED) (n.textContent.match(re) || []).forEach(x => hits.push(x)); }   // chat bubbles: governed by team/house-rules.md, not this check
    const primary = [...document.querySelectorAll(".btn.primary")].filter(b => vis(b) && !b.closest("details:not([open])") && b.getBoundingClientRect().top < H).length;   // first screen only; a closed section hides its buttons   // first screen only, like the word count
    const fails = [];
    if (above > LIM.words) fails.push(`${above} words on the first screen (max ${LIM.words})`);
    if (primary > LIM.primary) fails.push(`${primary} primary buttons (max ${LIM.primary})`);
    if (hits.length) fails.push(`internal words on screen: ${[...new Set(hits)].join(", ")}`);
    return { pass: !fails.length, words_above_fold: above, primary, fails };
  }
  const out = {};
  for (const el of [...document.querySelectorAll("[data-tab]")].filter(vis)) {
    el.click(); await new Promise(r => setTimeout(r, 1500)); out[el.dataset.tab] = measure(); }
  return out;
})();
