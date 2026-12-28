import Defs

/-- 重複のない一覧なら、1ページが何件でも、最後までめくると元の一覧と同じ -/
theorem walk_all [BEq α] [LawfulBEq α] (records : List α) (nd : records.Nodup)
    (size : Nat) (hs : 0 < size) :
    walk records size (records.length + 1) none = records := by
  sorry
