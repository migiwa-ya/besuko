import fs from "node:fs"; import path from "node:path"; import os from "node:os";
// example.mts <staticql のフォルダ> … : 動画の最初の一覧（1番の記事にタグが2つ）を、1ページ1件でめくる
for (const d of process.argv.slice(2)) {
  const base = path.resolve(d);
  const { defineStaticQL } = await import(`${base}/src/index.ts`); const { FsRepository } = await import(`${base}/src/repository/FsRepository.ts`);
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "sq-")); fs.mkdirSync(path.join(root, "p"));
  for (const [s, t] of [["1", "料理, 旅"], ["2", "新聞"], ["3", "映画"], ["4", "本"]]) fs.writeFileSync(path.join(root, "p", `k${s}.md`), `---\ntags: [${t}]\n---\n`);
  const sq: any = defineStaticQL({ sources: { p: { type: "markdown", pattern: "p/*.md", schema: { type: "object", properties: { tags: { type: "array", items: { type: "string" } } } }, index: { tags: {} } } } } as any)({ repository: new FsRepository(root) }); await sq.saveIndexes();
  let c: any, more = true; const o: string[] = [];
  while (more && o.length < 8) { const x = await sq.from("p").orderBy("tags").pageSize(1).cursor(c).peek(); o.push(x.page.map((l: any) => Object.keys(l.ref)[0].slice(1) + "・" + l.v).join()); c = x.pageInfo.endCursor; more = x.pageInfo.hasNextPage; }
  console.log(d, o.join(" → "), more ? "（続く）" : "（終わり）");
}
