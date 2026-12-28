import Defs

#eval walk [1, 1, 1] 1 4 none

/-- `walk_all` の文そのものの否定。反例は records = [1, 1, 1], size = 1 -/
theorem walk_all_false :
    ¬ (∀ (α : Type) [BEq α] [LawfulBEq α] (records : List α) (size : Nat),
        0 < size → walk records size (records.length + 1) none = records) := by
  intro h
  exact absurd (h Nat [1, 1, 1] 1 (by decide)) (by decide)

theorem beginOf_getElem [BEq α] [LawfulBEq α] (records : List α) (hn : records.Nodup)
    (i : Nat) (hi : i < records.length) :
    beginOf records (some records[i]) = i + 1 := by
  have h : records.findIdx? (· == records[i]) = some i := by
    rw [List.findIdx?_eq_some_iff_getElem]
    refine ⟨hi, by simp, ?_⟩
    intro j hj
    have := (List.pairwise_iff_getElem.mp hn) j i (by omega) hi hj
    simpa using this
  simp [beginOf, h]

theorem walk_drop [BEq α] [LawfulBEq α] (records : List α) (hn : records.Nodup)
    (size : Nat) (hs : 0 < size) (fuel : Nat) :
    ∀ cursor, records.length < beginOf records cursor + fuel →
      beginOf records cursor ≤ records.length →
      walk records size fuel cursor = records.drop (beginOf records cursor) := by
  induction fuel with
  | zero => intro c h1 h2; omega
  | succ fuel ih =>
    intro c h1 h2
    have hp : getPageSlice records
        (if beginOf records c = 0 then none else some (beginOf records c - 1)) size .after
        = (records.drop (beginOf records c)).take size := by
      by_cases h0 : beginOf records c = 0
      · simp [getPageSlice, h0]
      · have : beginOf records c - 1 + 1 = beginOf records c := by omega
        simp [getPageSlice, h0, this]
    simp only [walk, hp]
    generalize beginOf records c = b at *
    split
    · rename_i hlt
      have hl : ((records.drop b).take size).getLast? =
          some (records[b + size - 1]'(by omega)) := by
        rw [List.getLast?_eq_getElem?]
        have e : min size (records.length - b) - 1 = size - 1 := by omega
        have e2 : b + (size - 1) = b + size - 1 := by omega
        simp only [List.length_take, List.length_drop, e]
        rw [List.getElem?_take_of_lt (by omega), List.getElem?_drop, e2,
          List.getElem?_eq_getElem]
      have hb := beginOf_getElem records hn (b + size - 1) (by omega)
      rw [hl, ih _ (by omega) (by omega), hb]
      have e3 : b + size - 1 + 1 = b + size := by omega
      rw [e3, ← List.drop_drop, List.take_append_drop]
    · apply List.take_of_length_le
      simp; omega

/-- 重複がなければ、元の主張は成り立つ -/
theorem walk_all_of_nodup [BEq α] [LawfulBEq α] (records : List α) (hn : records.Nodup)
    (size : Nat) (hs : 0 < size) :
    walk records size (records.length + 1) none = records := by
  have := walk_drop records hn size hs (records.length + 1) none
    (by simp [beginOf]) (by simp [beginOf])
  simpa [beginOf] using this

#print axioms walk_all_false
#print axioms walk_all_of_nodup
