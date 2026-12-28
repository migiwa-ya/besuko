import Defs

#eval walk [1, 1, 1] 1 4 none
#eval walk [1, 2, 1, 3] 1 5 none

/-- Answer.lean の `walk_all` の文は、そのままでは偽 -/
theorem walk_all_false :
    ¬ (∀ (α : Type) [BEq α] [LawfulBEq α] (records : List α) (size : Nat),
        0 < size → walk records size (records.length + 1) none = records) := by
  intro h
  exact absurd (h Nat [1, 1, 1] 1 (by decide)) (by decide)

theorem beginOf_getElem [BEq α] [LawfulBEq α] (records : List α) (hn : records.Nodup)
    (j : Nat) (hj : j < records.length) : beginOf records (some records[j]) = j + 1 := by
  have h : records.findIdx? (· == records[j]) = some j := by
    rw [List.findIdx?_eq_some_iff_getElem]
    refine ⟨hj, by simp, ?_⟩
    intro i hi
    have hne : records[i] ≠ records[j] :=
      (List.pairwise_iff_getElem.mp hn) i j (by omega) hj hi
    simpa using hne
  simp [beginOf, h]

theorem walk_drop [BEq α] [LawfulBEq α] (records : List α) (hn : records.Nodup)
    (size : Nat) (hs : 0 < size) (fuel : Nat) :
    ∀ cursor : Option α, records.length < beginOf records cursor + fuel →
      beginOf records cursor ≤ records.length →
      walk records size fuel cursor = records.drop (beginOf records cursor) := by
  induction fuel with
  | zero => intro c h1 h2; omega
  | succ n ih =>
    intro c h1 h2
    have hpage : getPageSlice records
        (if beginOf records c = 0 then none else some (beginOf records c - 1)) size .after
        = (records.drop (beginOf records c)).take size := by
      by_cases hb : beginOf records c = 0
      · simp [getPageSlice, hb]
      · have : beginOf records c - 1 + 1 = beginOf records c := by omega
        simp [getPageSlice, hb, this]
    simp only [walk, hpage]
    generalize beginOf records c = b at *
    split
    · rename_i hlt
      have hj : b + size - 1 < records.length := by omega
      have hlast : ((records.drop b).take size).getLast? = some records[b + size - 1] := by
        rw [List.getLast?_eq_getElem?]
        have hl : ((records.drop b).take size).length = size := by
          simp; omega
        rw [hl, List.getElem?_take, ite_eq_left (by omega), List.getElem?_drop,
          show b + (size - 1) = b + size - 1 by omega, List.getElem?_eq_getElem hj]
      have hb' := beginOf_getElem records hn (b + size - 1) hj
      rw [hlast, ih _ (by omega) (by omega), hb',
        show b + size - 1 + 1 = b + size by omega, ← List.drop_drop,
        List.take_append_drop]
    · apply List.take_of_length_le
      simp; omega

/-- 項目に重複がなければ成り立つ -/
theorem walk_all_of_nodup [BEq α] [LawfulBEq α] (records : List α) (hn : records.Nodup)
    (size : Nat) (hs : 0 < size) :
    walk records size (records.length + 1) none = records := by
  have := walk_drop records hn size hs (records.length + 1) none
    (by simp [beginOf]) (by simp [beginOf])
  simpa [beginOf] using this

#print axioms walk_all_false
#print axioms walk_all_of_nodup
