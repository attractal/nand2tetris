import sys
import os


# ==========================================
# 1. SymbolTable (シンボルテーブル) クラス
# ==========================================
class SymbolTable:
    def __init__(self):
        # 初期化: 定義済みシンボルを登録
        self.table = {
            "SP": 0,
            "LCL": 1,
            "ARG": 2,
            "THIS": 3,
            "THAT": 4,
            "SCREEN": 16384,
            "KBD": 24576,
        }
        for i in range(16):
            self.table[f"R{i}"] = i

    def add_entry(self, symbol, address):
        self.table[symbol] = address

    def contains(self, symbol):
        return symbol in self.table

    def get_address(self, symbol):
        return self.table[symbol]


# ==========================================
# 2. Code (コード変換) クラス
# ==========================================
class Code:
    @staticmethod
    def dest(mnemonic):
        d1 = "1" if "A" in mnemonic else "0"
        d2 = "1" if "D" in mnemonic else "0"
        d3 = "1" if "M" in mnemonic else "0"
        return d1 + d2 + d3

    @staticmethod
    def comp(mnemonic):
        table = {
            "0": "0101010",
            "1": "0111111",
            "-1": "0111010",
            "D": "0001100",
            "A": "0110000",
            "M": "1110000",
            "!D": "0001101",
            "!A": "0110001",
            "!M": "1110001",
            "-D": "0001111",
            "-A": "0110011",
            "-M": "1110011",
            "D+1": "0011111",
            "A+1": "0110111",
            "M+1": "1110111",
            "D-1": "0001110",
            "A-1": "0110010",
            "M-1": "1110010",
            "D+A": "0000010",
            "D+M": "1000010",
            "D-A": "0010011",
            "D-M": "1010011",
            "A-D": "0000111",
            "M-D": "1000111",
            "D&A": "0000000",
            "D&M": "1000000",
            "D|A": "0010101",
            "D|M": "1010101",
        }
        return table.get(mnemonic, "0000000")

    @staticmethod
    def jump(mnemonic):
        table = {
            None: "000",
            "": "000",
            "JGT": "001",
            "JEQ": "010",
            "JGE": "011",
            "JLT": "100",
            "JNE": "101",
            "JLE": "110",
            "JMP": "111",
        }
        return table.get(mnemonic, "000")


# ==========================================
# 3. メイン処理 (2パスアセンブラ)
# ==========================================
def assemble(asm_file):
    symbols = SymbolTable()

    # --- 第1パス: ラベルの登録 ---
    rom_address = 0
    with open(asm_file, "r") as f:
        for line in f:
            # コメントと空白を除去
            line = line.split("//")[0].strip()
            if not line:
                continue
            if line.startswith("("):  # (LABEL) の場合
                label = line[1:-1]
                symbols.add_entry(label, rom_address)
            else:
                rom_address += 1

    # --- 第2パス: 変換とファイル出力 ---
    ram_address = 16
    out_file = os.path.splitext(asm_file)[0] + ".hack"

    with open(asm_file, "r") as f_in, open(out_file, "w") as f_out:
        for line in f_in:
            line = line.split("//")[0].strip()
            if not line or line.startswith("("):
                continue

            # A命令の場合
            if line.startswith("@"):
                val = line[1:]
                if val.isdigit():
                    addr = int(val)
                else:
                    if not symbols.contains(val):
                        symbols.add_entry(val, ram_address)
                        ram_address += 1
                    addr = symbols.get_address(val)
                # 15ビットの2進数に変換して書き込み
                f_out.write(f"0{addr:015b}\n")

            # C命令の場合
            else:
                dest_part, jump_part = "", ""
                if "=" in line:
                    dest_part, line = line.split("=")
                if ";" in line:
                    line, jump_part = line.split(";")
                comp_part = line

                b_comp = Code.comp(comp_part)
                b_dest = Code.dest(dest_part)
                b_jump = Code.jump(jump_part)

                # 111 + comp(7) + dest(3) + jump(3) を書き込み
                f_out.write(f"111{b_comp}{b_dest}{b_jump}\n")

    print(f"アセンブルが完了しました: {out_file}")


# ==========================================
# 実行エントリーポイント
# ==========================================
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("使い方: python Assembler.py <ファイル名.asm>")
    else:
        assemble(sys.argv[1])
