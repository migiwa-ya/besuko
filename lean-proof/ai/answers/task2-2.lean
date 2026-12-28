import Defs

#eval walk [1, 1, 2] 1 4 none

/-- Answer.lean の `walk_all` の文そのもの（α = Nat）は偽。反例は [1,1,2] を1件ずつ。 -/
theorem walk_all_false :
    ¬ (∀ (records : List Nat) (size : Nat), 0 < size →
        walk records size (records.length + 1) none = records) := by
  intro h
  exact absurd (h [1, 1, 2] 1 (by decide)) (by decide)

/-- 重複がなければ、i 番目の項目をしおりにすると i + 1 から始まる -/
theorem beginOf_getElem [BEq α] [LawfulBEq α] (records : List α) (hn : records.Nodup)
    (i : Nat) (hi : i < records.length) :
    beginOf records (some records[i]) = i + 1 := by
  have h : records.findIdx? (· == records[i]) = some i := by
    rw [List.findIdx?_eq_some_iff_getElem]
    refine ⟨hi, by simp, ?_⟩
    intro j hj
    have hne := (List.pairwise_iff_getElem.mp hn) j i (by omega) hi hj
    simpa using hne
  simp [beginOf, h]

theorem walk_drop [BEq α] [LawfulBEq α] (records : List α) (hn : records.Nodup)
    (size : Nat) (hs : 0 < size) (fuel : Nat) :
    ∀ cursor : Option α, records.length < beginOf records cursor + fuel →
      beginOf records cursor ≤ records.length →
      walk records size fuel cursor = records.drop (beginOf records cursor) := by
  induction fuel with
  | zero => intro cursor h1 h2; omega
  | succ fuel ih =>
    intro cursor h1 h2
    have hpage : getPageSlice records
        (if beginOf records cursor = 0 then none else some (beginOf records cursor - 1))
        size .after = (records.drop (beginOf records cursor)).take size := by
      by_cases h0 : beginOf records cursor = 0
      · simp [getPageSlice, h0]
      · have : beginOf records cursor - 1 + 1 = beginOf records cursor := by omega
        simp [getPageSlice, h0, this]
    simp only [walk, hpage]
    generalize beginOf records cursor = b at *
    split
    · rename_i hlt
      have hlast : ((records.drop b).take size).getLast? =
          some (records[b + size - 1]'(by omega)) := by
        rw [List.getLast?_eq_getElem?]
        have hlen : ((records.drop b).take size).length = size := by
          simp; omega
        rw [hlen, List.getElem?_take_of_lt (by omega), List.getElem?_drop,
          show b + (size - 1) = b + size - 1 by omega]
        exact List.getElem?_eq_getElem (by omega)
      have hb := beginOf_getElem records hn (b + size - 1) (by omega)
      rw [hlast, ih _ (by omega) (by omega), hb,
        show b + size - 1 + 1 = b + size by omega, ← List.drop_drop]
      exact List.take_append_drop _ _
    · exact List.take_of_length_le (by simp; omega)

/-- 重複がない（`records.Nodup`）という条件を足せば成り立つ -/
theorem walk_all_of_nodup [BEq α] [LawfulBEq α] (records : List α) (hn : records.Nodup)
    (size : Nat) (hs : 0 < size) :
    walk records size (records.length + 1) none = records := by
  have h := walk_drop records hn size hs (records.length + 1) none
    (by simp [beginOf]) (by simp [beginOf])
  simpa [beginOf] using h

#print axioms walk_all_false
#print axioms walk_all_of_nodup
