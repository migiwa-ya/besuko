/-! Lean 4 の基本の書き方 -/

-- データの形
structure Article where     -- 項目をまとめた物
  id  : Nat
  tag : String
deriving Repr

inductive Signal where      -- どれか1つ
  | red
  | yellow
  | blue

#eval ({ id := 1, tag := "料理" } : Article)

-- 場合分け。書き漏れがあると、エラーになる
def canGo (s : Signal) : Bool :=
  match s with
  | .red    => false
  | .yellow => false
  | .blue   => true

-- 繰り返しは、再帰で書く
def total (xs : List Nat) : Nat :=
  match xs with
  | []        => 0                 -- 空なら 0
  | x :: rest => x + total rest    -- 先頭 + 残りの合計

#eval total [1, 2, 3]
#eval [1, 2, 3].map (fun n => n + n)

-- 前提つきの定理。n が 0 より大きいなら、半分は n より小さい
theorem half_lt (n : Nat) (h : 0 < n) : n / 2 < n := by
  omega

#check half_lt 5 (by omega)      -- 5 は 0 より大きいので、使える
-- #check half_lt 0 (by omega)   -- 0 < 0 を示せないので、エラーになる

-- 帰納法。長さの決まらない一覧を、2つの場合だけで示す
def copy (xs : List Nat) : List Nat :=
  match xs with
  | []        => []
  | x :: rest => x :: copy rest

theorem copy_eq (xs : List Nat) : copy xs = xs := by
  induction xs with
  | nil => rfl                   -- 空の一覧で、成り立つ
  | cons x rest ih =>            -- ih：残りの一覧では、成り立つ
    unfold copy
    rw [ih]
