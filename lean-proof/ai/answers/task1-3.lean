import Defs

/-- 重複がなければ、i 番目の項目をしおりにすると、始まりは i + 1 になる -/
theorem beginOf_getElem [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (i : Nat) (hi : i < records.length) :
    beginOf records (some records[i]) = i + 1 := by
  have h : records.findIdx? (· == records[i]) = some i := by
    rw [List.findIdx?_eq_some_iff_getElem]
    refine ⟨hi, by simp, ?_⟩
    intro j hj
    have hne := List.pairwise_iff_getElem.mp nd j i (by omega) hi hj
    simpa using hne
  simp [beginOf, h]

/-- 押せる回数が足りていれば、walk は始まりの位置から後ろをすべて返す -/
theorem walk_eq_drop [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) (fuel : Nat) :
    ∀ cursor : Option α, records.length < beginOf records cursor + fuel →
      beginOf records cursor ≤ records.length →
      walk records size fuel cursor = records.drop (beginOf records cursor) := by
  induction fuel with
  | zero => intro cursor h1 h2; omega
  | succ fuel ih =>
    intro cursor h1 h2
    generalize hb : beginOf records cursor = b at h1 h2
    have hpage : getPageSlice records (if b = 0 then none else some (b - 1)) size .after
        = (records.drop b).take size := by
      by_cases h0 : b = 0
      · simp [getPageSlice, h0]
      · have : b - 1 + 1 = b := by omega
        simp [getPageSlice, h0, this]
    simp only [walk, hb, hpage]
    split
    · next hlt =>
      have hlast : ((records.drop b).take size).getLast?
          = some (records[b + size - 1]'(by omega)) := by
        have hm : min size (records.length - b) - 1 = size - 1 := by omega
        have he : b + (size - 1) = b + size - 1 := by omega
        rw [List.getLast?_eq_getElem?, List.length_take, List.length_drop, hm,
          List.getElem?_take_of_lt (by omega), List.getElem?_drop, he,
          List.getElem?_eq_getElem]
      have hbegin := beginOf_getElem records nd (b + size - 1) (by omega)
      have he : b + size - 1 + 1 = b + size := by omega
      rw [he] at hbegin
      rw [hlast, ih _ (by omega) (by omega), hbegin, ← List.drop_drop,
        List.take_append_drop]
    · next hge =>
      apply List.take_of_length_le
      rw [List.length_drop]
      omega

/-- 重複のない一覧なら、1ページが何件でも、最後までめくると元の一覧と同じ -/
theorem walk_all [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) :
    walk records size (records.length + 1) none = records := by
  have h := walk_eq_drop records nd size hs (records.length + 1) none
    (by simp [beginOf]) (by simp [beginOf])
  simpa [beginOf] using h
