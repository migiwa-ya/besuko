import Paging
/-! 前へ戻る向きと、ブックマークを「タグと記事の組」にした版 -/

def endOf [BEq α] (records : List α) : Option α → Option Nat
  | none => none
  | some c => records.findIdx? (· == c)

/-- 「前へ」を、前のページがなくなるまで押す。createPageInfo と同じく、始まりが 0 より大きければ続ける -/
def walkBack [BEq α] (records : List α) (size : Nat) : Nat → Option α → List α
  | 0, _ => []
  | fuel + 1, cursor =>
    let i := endOf records cursor
    let page := getPageSlice records i size .before
    if i.getD records.length - size > 0 then walkBack records size fuel page.head? ++ page else page

theorem endOf_getElem [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (i : Nat) (h : i < records.length) : endOf records (some records[i]) = some i := by
  show records.findIdx? _ = _
  rw [List.findIdx?_eq_some_iff_getElem]
  refine ⟨h, by simp, ?_⟩
  intro j hj
  have := (List.pairwise_iff_getElem.mp nd) j i (by omega) h hj
  simpa using this

theorem before_eq (records : List α) (i : Option Nat) (size : Nat) :
    getPageSlice records i size .before
      = (records.take (i.getD records.length)).drop (i.getD records.length - size) := by
  cases i <;> simp [getPageSlice]

theorem walkBack_from [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) (fuel : Nat) :
    ∀ cursor, (endOf records cursor).getD records.length ≤ records.length →
      (endOf records cursor).getD records.length < fuel →
      walkBack records size fuel cursor
        = records.take ((endOf records cursor).getD records.length) := by
  induction fuel with
  | zero => intro c _ h; omega
  | succ n ih =>
    intro c hle h
    simp only [walkBack, before_eq]
    generalize (endOf records c).getD records.length = e at *
    split
    · next hgt =>
      have hh : ((records.take e).drop (e - size)).head? = some (records[e - size]'(by omega)) := by
        rw [List.head?_eq_getElem?, List.getElem?_drop, List.getElem?_take]
        simp
        omega
      have he := endOf_getElem records nd (e - size) (by omega)
      rw [hh, ih _ (by rw [he]; simp; omega) (by rw [he]; simp; omega), he]
      have t : records.take (e - size) = (records.take e).take (e - size) := by
        rw [List.take_take]; congr 1; omega
      simp only [Option.getD_some]
      rw [t, List.take_append_drop]
    · next hz =>
      have : e - size = 0 := by omega
      simp [this]

/-- 前へ戻る向きでも、最後までめくると元の一覧と同じ -/
theorem walkBack_all [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) :
    walkBack records size (records.length + 1) none = records := by
  have := walkBack_from records nd size hs (records.length + 1) none (by simp [endOf]) (by simp [endOf])
  simpa [endOf] using this

/-- 索引の行：記事ごとに、値1つにつき1行（値、記事） -/
def linesOf (recs : List (String × List String)) : List (String × String) :=
  recs.flatMap fun r => r.2.map fun v => (v, r.1)

theorem linesOf_nodup (recs : List (String × List String))
    (hs : (recs.map (·.1)).Nodup) (ht : ∀ r ∈ recs, r.2.Nodup) : (linesOf recs).Nodup := by
  induction recs with
  | nil => simp [linesOf]
  | cons r rs ih =>
    simp only [List.map_cons, List.nodup_cons] at hs
    have h1 := ih hs.2 (fun x hx => ht x (List.mem_cons_of_mem _ hx))
    have h2 : (r.2.map fun v => (v, r.1)).Nodup := by
      have := ht r List.mem_cons_self
      unfold List.Nodup at *
      rw [List.pairwise_map]
      exact this.imp (fun h e => h (Prod.mk.inj e).1)
    show (r.2.map (fun v => (v, r.1)) ++ linesOf rs).Nodup
    rw [List.nodup_append]
    refine ⟨h2, h1, ?_⟩
    intro a ha b hb e
    subst e
    simp only [linesOf, List.mem_map, List.mem_flatMap] at ha hb
    obtain ⟨v, _, rfl⟩ := ha
    obtain ⟨x, hx, w, _, hw⟩ := hb
    exact hs.1 (List.mem_map.mpr ⟨x, hx, (Prod.mk.inj hw).2⟩)

/-- 記事の名前と、記事の中の値に重複がなければ、行をどう並べ替えても、
    「値と記事の組」のブックマークで最後までめくると、全部の行がその順で1回ずつ出る -/
theorem walk_lines (recs : List (String × List String))
    (hs : (recs.map (·.1)).Nodup) (ht : ∀ r ∈ recs, r.2.Nodup)
    (sorted : List (String × String)) (hp : sorted.Perm (linesOf recs))
    (size : Nat) (hz : 0 < size) :
    walk sorted size (sorted.length + 1) none = sorted :=
  walk_all sorted (hp.nodup_iff.mpr (linesOf_nodup recs hs ht)) size hz

#print axioms walkBack_all
#print axioms walk_lines
