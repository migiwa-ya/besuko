/-! staticql 0.14.0 の getPageSlice を Lean 4 で書き直した版 -/
inductive Dir where | after | before

/-- src/utils/pagenation.ts の getPageSlice -/
def getPageSlice (records : List α) (startIndex : Option Nat) (pageSize : Nat) : Dir → List α
  | .after =>
    let b := match startIndex with | none => 0 | some i => i + 1
    (records.drop b).take pageSize
  | .before =>
    let e := match startIndex with | none => records.length | some i => i
    (records.take e).drop (e - pageSize)

/-- ブックマーク（最後に見た項目）から、始まりの位置を探す。getStartIdx と同じく最初に見つかった場所 -/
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

theorem slice_eq (records : List α) (b size : Nat) :
    getPageSlice records (if b = 0 then none else some (b - 1)) size .after
      = (records.drop b).take size := by
  by_cases h : b = 0
  · simp [getPageSlice, h]
  · have : b - 1 + 1 = b := by omega
    simp [getPageSlice, h, this]

theorem beginOf_getElem [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (i : Nat) (h : i < records.length) : beginOf records (some records[i]) = i + 1 := by
  have : records.findIdx? (· == records[i]) = some i := by
    rw [List.findIdx?_eq_some_iff_getElem]
    refine ⟨h, by simp, ?_⟩
    intro j hj
    have := (List.pairwise_iff_getElem.mp nd) j i (by omega) h hj
    simpa using this
  simp [beginOf, this]

theorem walk_from [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) (fuel : Nat) :
    ∀ cursor, records.length < beginOf records cursor + fuel →
      walk records size fuel cursor = records.drop (beginOf records cursor) := by
  induction fuel with
  | zero =>
    intro c h
    simp [walk]; omega
  | succ n ih =>
    intro c h
    simp only [walk, slice_eq]
    generalize beginOf records c = b at *
    split
    · next hlt =>
      have hl : ((records.drop b).take size).getLast? = some (records[b + size - 1]'(by omega)) := by
        rw [List.getLast?_eq_getElem?]
        have e : min size (records.length - b) - 1 = size - 1 := by omega
        have e2 : b + (size - 1) = b + size - 1 := by omega
        simp [List.getElem?_take, List.getElem?_drop, e, e2]
        omega
      have hb := beginOf_getElem records nd (b + size - 1) (by omega)
      rw [hl, ih _ (by rw [hb]; omega), hb]
      have e3 : b + size - 1 + 1 = b + size := by omega
      rw [e3, ← List.drop_drop, List.take_append_drop]
    · apply List.take_of_length_le
      simp; omega

/-- 重複のない一覧なら、1ページが何件でも、最後までめくると元の一覧とぴったり同じ -/
theorem walk_all [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) :
    walk records size (records.length + 1) none = records := by
  have := walk_from records nd size hs (records.length + 1) none (by simp [beginOf])
  simpa [beginOf] using this

/-- 「重複がない」を外すと、成り立たない。反例は1ページ1件、["r1","r2","r1","r3","r4"] -/
theorem not_walk_all_of_dup :
    ¬ ∀ (records : List String) (size : Nat), 0 < size →
      walk records size (records.length + 1) none = records := by
  intro h
  exact absurd (h ["r1", "r2", "r1", "r3", "r4"] 1 (by decide)) (by decide)

#eval walk ["r1", "r2", "r1", "r3", "r4"] 1 6 none
#print axioms walk_all
#print axioms not_walk_all_of_dup
