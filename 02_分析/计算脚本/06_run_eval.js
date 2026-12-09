/* 202471020 冉啟璇 · 评测执行器
 * 设计集用最终引擎；压力集先跑 strict（首跑），再跑 final；
 * 盲测只跑 final，避免“用盲测调参”。
 */
const fs = require("fs");
const path = require("path");
const { answerQuestion } = require("../../03_应用/engine.js");

const ROOT = path.resolve(__dirname, "../..");
const MID = path.join(ROOT, "02_分析", "中间结果");
const norm = (s) => String(s == null ? "" : s).replace(/\s/g, "");

function runSet(file, options) {
  const items = JSON.parse(fs.readFileSync(path.join(MID, file), "utf8"));
  const rows = items.map((item) => {
    const result = answerQuestion(item.text, options);
    const hit = item.must.every((m) => norm(result.text).includes(norm(m)));
    const ok = result.refused === Boolean(item.refuse) && hit;
    return {
      id: item.id,
      type: item.type,
      text: item.text,
      expect_refuse: Boolean(item.refuse),
      refused: result.refused,
      intent: result.intent,
      version: result.version,
      must: item.must.join("|"),
      hit,
      ok,
      answer: result.text,
    };
  });
  const pass = rows.filter((r) => r.ok).length;
  return {
    file,
    mode: options && options.strict ? "strict" : "final",
    total: rows.length,
    pass,
    rate: Number((pass / rows.length * 100).toFixed(2)),
    rows,
  };
}

const design = runSet("questions_design.json", { strict: false });
const stressFirst = runSet("questions_stress.json", { strict: true });
const stressFinal = runSet("questions_stress.json", { strict: false });
const blind = runSet("questions_blind.json", { strict: false });

const bundles = {
  design,
  stress_first: stressFirst,
  stress_final: stressFinal,
  blind,
};
for (const [name, bundle] of Object.entries(bundles)) {
  fs.writeFileSync(path.join(MID, `eval_${name}.json`), JSON.stringify(bundle, null, 2), "utf8");
}
const summary = {
  design: { pass: design.pass, total: design.total, rate: design.rate },
  stress_first: { pass: stressFirst.pass, total: stressFirst.total, rate: stressFirst.rate },
  stress_final: { pass: stressFinal.pass, total: stressFinal.total, rate: stressFinal.rate },
  blind: { pass: blind.pass, total: blind.total, rate: blind.rate },
};
fs.writeFileSync(path.join(MID, "eval_summary.json"), JSON.stringify(summary, null, 2), "utf8");

const header = ["集合", "编号", "题型", "问题", "期望拒答", "实际拒答", "意图", "版本", "命中", "通过", "回答"];
const lines = [header.join(",")];
for (const [name, bundle] of Object.entries(bundles)) {
  for (const r of bundle.rows) {
    const vals = [name, r.id, r.type, r.text, r.expect_refuse, r.refused, r.intent, r.version, r.hit, r.ok, r.answer.replace(/\n/g, " ")];
    lines.push(vals.map((v) => `"${String(v).replace(/"/g, '""')}"`).join(","));
  }
}
fs.writeFileSync(path.join(MID, "评测结果明细.csv"), "\uFEFF" + lines.join("\n"), "utf8");
console.log(JSON.stringify(summary, null, 2));
