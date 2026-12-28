import Double

def main : IO Unit := do
  IO.println "こんにちは"
  IO.println s!"3の2倍は {double 3}"
  IO.FS.writeFile "out.txt" "ファイルにも書ける"
