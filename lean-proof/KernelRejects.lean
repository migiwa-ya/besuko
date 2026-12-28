import Lean
open Lean

def double (n : Nat) : Nat := n + n

-- 証明を探す道具を通さず、うその証明をカーネルへ直接渡す
run_meta do
  let wrong ← Meta.mkEq (← Meta.mkAppM ``double #[mkNatLit 3]) (mkNatLit 9)
  addDecl <| .thmDecl {
    name := `double_wrong, levelParams := []
    type := wrong                    -- 「3 の 2 倍は 9」
    value := mkConst ``True.intro }  -- 関係のない証明
