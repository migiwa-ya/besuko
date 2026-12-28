import Defs

/-- 重複がなければ、`i` 番目の項目のしおりは `i + 1` 番目から始まる -/
theorem beginOf_getElem [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (i : Nat) (hi : i < records.length) :
    beginOf records (some records[i]) = i + 1 := by
  have h : records.findIdx? (· == records[i]) = some i := by
    rw [List.findIdx?_eq_some_iff_getElem]
    refine ⟨hi, by simp, ?_⟩
    intro j hj
    have hne := (List.pairwise_iff_getElem.mp nd) j i (by omega) hi hj
    simpa using hne
  simp only [beginOf, h]

/-- ページの中身は、`b` 番目からの `size` 件 -/
theorem page_eq (records : List α) (b size : Nat) :
    getPageSlice records (if b = 0 then none else some (b - 1)) size .after
      = (records.drop b).take size := by
  by_cases hb : b = 0
  · simp [getPageSlice, hb]
  · have : b - 1 + 1 = b := by omega
    simp [getPageSlice, hb, this]

/-- 押す回数が足りていれば、しおりの位置から後ろがすべて得られる -/
theorem walk_eq_drop [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) (fuel : Nat) (cursor : Option α)
    (hf : records.length - beginOf records cursor < fuel) :
    walk records size fuel cursor = records.drop (beginOf records cursor) := by
  induction fuel generalizing cursor with
  | zero => omega
  | succ fuel ih =>
    simp only [walk, page_eq]
    generalize beginOf records cursor = b at hf ⊢
    split
    · next hlt =>
      have hlast : ((records.drop b).take size).getLast?
          = some (records[b + size - 1]'(by omega)) := by
        have hlen : ((records.drop b).take size).length = size := by
          simp; omega
        have hidx : b + (size - 1) = b + size - 1 := by omega
        rw [List.getLast?_eq_getElem?, hlen, List.getElem?_take_of_lt (by omega),
          List.getElem?_drop, hidx, List.getElem?_eq_getElem]
      have hb : beginOf records (some (records[b + size - 1]'(by omega))) = b + size := by
        rw [beginOf_getElem records nd]; omega
      rw [hlast, ih _ (by rw [hb]; omega), hb, ← List.drop_drop, List.take_append_drop]
    · next hge =>
      apply List.take_of_length_le
      simp; omega

/-- 重複のない一覧なら、1ページが何件でも、最後までめくると元の一覧と同じ -/
theorem walk_all [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) :
    walk records size (records.length + 1) none = records := by
  rw [walk_eq_drop records nd size hs _ none (by simp [beginOf])]
  simp [beginOf]
