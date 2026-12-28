def doubleWrong (n : Nat) : Nat := n + n + 1   -- 間違ったプログラム

-- 前提が絶対に成り立たないので、何でも証明できてしまう
theorem doubleWrong_ok (n : Nat) (h : n < 0) : doubleWrong n = 2 * n := by
  omega
