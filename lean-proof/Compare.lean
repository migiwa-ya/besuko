import Paging
/-- walk と同じめくり方で、ページごとに分けて返す。終わったかも返す -/
def walkPages [BEq α] (records : List α) (size : Nat) : Nat → Option α → List (List α) × Bool
  | 0, _ => ([], false)
  | fuel + 1, cursor =>
    let b := beginOf records cursor
    let page := getPageSlice records (if b = 0 then none else some (b - 1)) size .after
    if b + size < records.length then let r := walkPages records size fuel page.getLast?; (page :: r.1, r.2) else ([page], true)

theorem walkPages_flatten [BEq α] (records : List α) (size fuel : Nat) :
    ∀ c, (walkPages records size fuel c).1.flatten = walk records size fuel c := by
  induction fuel with
  | zero => intro c; rfl
  | succ n ih => intro c; simp only [walkPages, walk]; split <;> simp [ih]

/-- 入力：組 番号 件数 一覧。kind=slug は記事だけ、pair は値と記事の組を、ブックマークにする -/
def main (args : List String) : IO Unit := do
  for l in (← IO.FS.lines args[0]!) do
    match (l.splitOn " ") with
    | [g, id, size, want, real] =>
      let items := if want == "-" then [] else want.splitOn ","
      let short := fun (x : String) => if args[1]! == "pair" then x else (x.splitOn "|").getLast!
      let (ps, _) := walkPages (items.map short) size.toNat! 60 none
      let mine := String.intercalate ";" (ps.map (String.intercalate ","))
      let rs := (real.splitOn ";").map fun p => String.intercalate "," ((p.splitOn ",").map short)
      let theirs := if real == "-" then "" else String.intercalate ";" rs
      IO.println s!"{g} {if mine == theirs then "same" else "diff"} {id} {size} {want} | {mine} | {theirs}"
    | _ => throw (IO.userError l)
