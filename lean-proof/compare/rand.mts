// rand.mts <staticql のフォルダ> <シード> <出力> : でたらめな記事を作って、最後までめくる。置き場だけメモリ上の部品に替え、ほかは staticql の実物
import fs from "node:fs"; import path from "node:path";
const [, , dir, seedS, out] = process.argv; const base = path.resolve(dir);
const { defineStaticQL } = await import(base + "/src/index.ts");
const { NotFoundError } = await import(base + "/src/repository/errors.ts");
class Mem { f = new Map<string, string>(); n = (p: string) => p.replace(/^\.?\/+/, "").replace(/\/+/g, "/");
  async listFiles(p: string) { const b = this.n(p.replace(/\*.*$/, "")); return [...this.f.keys()].filter(k => k.startsWith(b)); }
  async readFile(p: string) { const v = this.f.get(this.n(p)); if (v === undefined) throw new NotFoundError(p); return v; }
  async openFileStream(p: string) { const b = new TextEncoder().encode(await this.readFile(p)); return new ReadableStream({ start(c) { if (b.length) c.enqueue(b); c.close(); } }); }
  async writeFile(p: string, d: any) { this.f.set(this.n(p), typeof d === "string" ? d : new TextDecoder().decode(d)); }
  async removeFile(p: string) { this.f.delete(this.n(p)); } async removeDir(p: string) { for (const k of [...this.f.keys()]) if (k.startsWith(this.n(p))) this.f.delete(k); }
  async exists(p: string) { return this.f.has(this.n(p)); } }
const rng = (a: number) => () => { a = a + 0x6d2b79f5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const cmp = (a: string, b: string) => a < b ? -1 : a > b ? 1 : 0; const N = 1000, CAP = 60;
const cfg: any = { sources: { p: { type: "markdown", pattern: "p/*.md", schema: { type: "object", properties: { group: { type: "string" }, tags: { type: "array", items: { type: "string" } } } }, index: { group: {}, tags: {} } } } };
const log = fs.createWriteStream(out);
for (const [gi, g] of ["a", "b", "c"].entries()) {
  const r = rng(+seedS * 1000 + gi); const int = (n: number) => Math.floor(r() * n);
  let bad = 0, first = 0, endless = 0, badA = 0, lost = 0;
  for (let i = 1; i <= N; i++) {
    const n = int(9), size = 1 + int(5); const recs: [string, string[]][] = [];
    for (let k = 0; k < n; k++) { const m = g === "a" ? 1 : int(4); recs.push([`r${k}`, [...new Set(Array.from({ length: m }, () => Array.from({ length: 1 + int(2) }, () => "abcd"[int(4)]).join("")))]]); }
    const mem = new Mem(); for (const [s, t] of recs) mem.f.set(`p/${s}.md`, `---\ngroup: all\ntags: [${t.join(", ")}]\n---\n`);
    const sq = defineStaticQL(cfg)({ repository: mem as any }); await sq.saveIndexes();
    // 正しい答えは、staticql に聞かず、データから計算する
    const min = (t: string[]) => [...t].sort(cmp)[0];
    const want = g === "c"
      ? recs.map(x => x).sort(([s, t], [s2, t2]) => !t.length || !t2.length ? (+!t.length - +!t2.length) || cmp(s, s2) : cmp(min(t), min(t2)) || cmp(s, s2)).map(([s]) => s)
      : recs.flatMap(([s, t]) => t.map(v => [v, s])).sort((x, y) => cmp(x[0], y[0]) || cmp(x[1], y[1])).map(x => x.join("|"));
    const pages: string[][] = []; let c: string | undefined, more = true;
    while (more && pages.length < CAP) { let q = sq.from("p").orderBy("tags" as any).pageSize(size).cursor(c); if (g === "c") q = q.where("group" as any, "eq", "all");
      const x = await q.peek(); pages.push(x.page.map((l: any) => (g === "c" ? "" : l.v + "|") + Object.keys(l.ref).join("+"))); c = x.pageInfo.endCursor; more = x.pageInfo.hasNextPage; }
    const got = pages.flat(); const ok = !more && JSON.stringify(got) === JSON.stringify(want);
    const slugs = got.map(x => x.split("|").at(-1)!); const need = new Set(want.map(x => x.split("|").at(-1)!));
    if (more || slugs.length !== need.size || new Set(slugs).size !== need.size) badA++;
    if (want.some(w => !got.includes(w))) lost++;
    if (!ok) { bad++; first ||= i; } if (more) endless++;
    log.write(`${g} ${seedS}-${i} ${size} ${want.join(",") || "-"} ${pages.map(p => p.join(",")).join(";") || "-"}\n`);
  }
  console.log(`${path.basename(base)} seed=${seedS} 組=${g} 件数=${N} 破れた=${bad} 初めて=${first || "なし"} 終わらない=${endless} 出ない行あり=${lost} 参考・記事1回の読み方で破れた=${badA}`);
}
log.end();
