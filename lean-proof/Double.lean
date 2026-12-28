def double (n : Nat) : Nat := n + n

-- テスト：選んだ1つを確かめる
#eval double 3

-- 証明：全部の自然数で成り立つ
theorem double_eq (n : Nat) : double n = 2 * n := by
  unfold double
  omega
