/-! staticql 0.14.0 の getPageSlice を Lean 4 で書き直した版（本番の問題用） -/
inductive Dir where | after | before

/-- src/utils/pagenation.ts の getPageSlice -/
def getPageSlice (records : List α) (startIndex : Option Nat) (pageSize : Nat) : Dir → List α
  | .after =>
    let b := match startIndex with | none => 0 | some i => i + 1
    (records.drop b).take pageSize
  | .before =>
    let e := match startIndex with | none => records.length | some i => i
    (records.take e).drop (e - pageSize)

/-- しおり（最後に見た項目）から、始まりの位置を探す。getStartIdx と同じく最初に見つかった場所 -/
def beginOf [BEq α] (records : List α) : Option α → Nat
  | none => 0
  | some c => match records.findIdx? (· == c) with | none => 0 | some i => i + 1

/-- 「次へ」を、次のページがなくなるまで押す。fuel は押す回数の上限 -/
def walk [BEq α] (records : List α) (size : Nat) : Nat → Option α → List α
  | 0, _ => []
  | fuel + 1, cursor =>
    let b := beginOf records cursor
    let page := getPageSlice records (if b = 0 then none else some (b - 1)) size .after
    if b + size < records.length then page ++ walk records size fuel page.getLast? else page

