import Defs

/-- 重複がなければ、i 番目の項目をしおりにすると、次の始まりは i + 1 -/
theorem beginOf_getElem [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (i : Nat) (hi : i < records.length) :
    beginOf records (some records[i]) = i + 1 := by
  have h : records.findIdx? (· == records[i]) = some i := by
    rw [List.findIdx?_eq_some_iff_getElem]
    refine ⟨hi, by simp, ?_⟩
    intro j hj
    have hne := (List.pairwise_iff_getElem.mp nd) j i (by omega) hi hj
    simpa using hne
  simp [beginOf, h]

/-- しおりの位置から先を最後までめくると、残り全部になる -/
theorem walk_drop [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) (fuel : Nat) :
    ∀ cursor : Option α, records.length - beginOf records cursor < fuel →
      walk records size fuel cursor = records.drop (beginOf records cursor) := by
  induction fuel with
  | zero => intro _ h; omega
  | succ fuel ih =>
    intro cursor h
    have hpage : getPageSlice records
        (if beginOf records cursor = 0 then none else some (beginOf records cursor - 1))
        size .after = (records.drop (beginOf records cursor)).take size := by
      by_cases h0 : beginOf records cursor = 0
      · simp [getPageSlice, h0]
      · have h1 : beginOf records cursor - 1 + 1 = beginOf records cursor := by omega
        simp [getPageSlice, h0, h1]
    simp only [walk, hpage]
    generalize beginOf records cursor = b at h ⊢
    split
    · rename_i hlt
      have hlast : ((records.drop b).take size).getLast? =
          some (records[b + size - 1]'(by omega)) := by
        rw [List.getLast?_eq_getElem?, List.length_take, List.length_drop,
          Nat.min_eq_left (by omega), List.getElem?_take_of_lt (by omega),
          List.getElem?_drop, ← Nat.add_sub_assoc hs, List.getElem?_eq_getElem]
      have hb := beginOf_getElem records nd (b + size - 1) (by omega)
      have hb' : b + size - 1 + 1 = b + size := by omega
      rw [hlast, ih _ (by rw [hb]; omega), hb, hb', ← List.drop_drop,
        List.take_append_drop]
    · exact List.take_of_length_le (by rw [List.length_drop]; omega)

/-- 重複のない一覧なら、1ページが何件でも、最後までめくると元の一覧と同じ -/
theorem walk_all [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) :
    walk records size (records.length + 1) none = records := by
  have h := walk_drop records nd size hs (records.length + 1) none (by omega)
  simpa [beginOf] using h
