// Reads JSON [{id, tex, display}] from stdin, prints JSON [{id, error}] for
// formulas KaTeX cannot render (catches syntax errors like a stray `}}`).
const katex = require("katex");
let input = "";
process.stdin.on("data", d => input += d);
process.stdin.on("end", () => {
  const items = JSON.parse(input);
  const fails = [];
  for (const it of items) {
    try {
      katex.renderToString(it.tex, { throwOnError: true, displayMode: !!it.display });
    } catch (e) {
      fails.push({ id: it.id, error: String(e.message || e).split("\n")[0].slice(0, 200) });
    }
  }
  process.stdout.write(JSON.stringify(fails));
});
