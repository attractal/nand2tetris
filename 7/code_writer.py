from vm_constants import C_POP, C_PUSH


class CodeWriter:
    """
    Parserから受け取った情報を元に、
    Hackアセンブリコードを生成し、.asmファイルに書き出すクラス
    """

    def __init__(self, output_file):
        self.file = open(output_file, "w")
        self.file_name = ""
        self.jump_count = 0

    def set_file_name(self, file_name):
        self.file_name = file_name

    # --- 8章追加分: 初期化（ブートストラップコード） ---
    def write_init(self):
        """
        VMの初期化コードを記述する。
        ファイルの先頭に配置され、SPを256に設定し、Sys.initを呼び出す。
        """
        self.file.write("// Bootstrap code\n")
        asm = [
            "@256",
            "D=A",
            "@SP",
            "M=D",
        ]
        self.file.write("\n".join(asm) + "\n")
        # Sys.initを引数0で呼び出す（このメソッドは後で実装するwrite_callを利用）
        self.write_call("Sys.init", 0)

    # --- 8章追加分: プログラムフロー制御 ---
    def write_label(self, label):
        """
        label コマンドのアセンブリコードを出力
        仕様に従い、ラベル名は「関数名$ラベル名」とする
        """
        full_label = (
            f"{self.current_function}${label}" if self.current_function else label
        )
        self.file.write(f"// label {label}\n")
        self.file.write(f"({full_label})\n")

    def write_goto(self, label):
        """
        goto コマンドのアセンブリコードを出力
        """
        full_label = (
            f"{self.current_function}${label}" if self.current_function else label
        )
        self.file.write(f"// goto {label}\n")
        asm = [f"@{full_label}", "0;JMP"]
        self.file.write("\n".join(asm) + "\n")

    def write_if(self, label):
        """
        if-goto コマンドのアセンブリコードを出力
        スタックの最上位をポップし、それが0でなければ（Trueなら）ジャンプする
        """
        full_label = (
            f"{self.current_function}${label}" if self.current_function else label
        )
        self.file.write(f"// if-goto {label}\n")
        asm = [
            "@SP",
            "AM=M-1",  # スタックポインタを下げて、最上位のアドレスへ
            "D=M",  # 値をDレジスタにポップ
            f"@{full_label}",
            "D;JNE",  # D != 0 (つまりTrue) ならジャンプ
        ]
        self.file.write("\n".join(asm) + "\n")

    def write_function(self, function_name, num_locals):
        """
        function コマンドのアセンブリコードを出力
        """
        self.file.write(f"// function {function_name} {num_locals}\n")

        # 現在の関数名を更新（labelやgotoのスコープ用）
        self.current_function = function_name

        # 関数のエントリポイント（ラベル）
        self.file.write(f"({function_name})\n")

        # num_locals の数だけ 0 をスタックにプッシュして初期化
        for _ in range(num_locals):
            asm = ["@0", "D=A", "@SP", "A=M", "M=D", "@SP", "M=M+1"]
            self.file.write("\n".join(asm) + "\n")

    def write_call(self, function_name, num_args):
        """
        call コマンドのアセンブリコードを出力
        """
        self.file.write(f"// call {function_name} {num_args}\n")

        # 一意なリターンアドレスのラベルを生成
        ret_label = f"{self.current_function}$ret.{self.call_count}"
        self.call_count += 1

        # 1. return-address をプッシュ
        asm = [
            f"@{ret_label}",
            "D=A",
            "@SP",
            "A=M",
            "M=D",
            "@SP",
            "M=M+1",
        ]

        # 2. LCL, ARG, THIS, THAT をプッシュ
        for reg in ["LCL", "ARG", "THIS", "THAT"]:
            asm.extend([f"@{reg}", "D=M", "@SP", "A=M", "M=D", "@SP", "M=M+1"])

        # 3. ARG を移動 (ARG = SP - num_args - 5)
        asm.extend(
            ["@SP", "D=M", f"@{num_args}", "D=D-A", "@5", "D=D-A", "@ARG", "M=D"]
        )

        # 4. LCL を移動 (LCL = SP)
        asm.extend(["@SP", "D=M", "@LCL", "M=D"])

        # 5. 関数へジャンプ (goto function_name)
        asm.extend([f"@{function_name}", "0;JMP"])

        # 6. リターンアドレスのラベルを配置
        asm.append(f"({ret_label})")

        self.file.write("\n".join(asm) + "\n")

    def write_return(self):
        """
        return コマンドのアセンブリコードを出力
        """
        self.file.write("// return\n")
        asm = []

        # FRAME = LCL (R13をFRAMEとして使用)
        asm.extend(["@LCL", "D=M", "@R13", "M=D"])

        # RET = *(FRAME - 5) (R14をRETとして使用)
        asm.extend(["@5", "A=D-A", "D=M", "@R14", "M=D"])

        # *ARG = pop() (戻り値を呼び出し元のARG[0]に配置)
        asm.extend(["@SP", "AM=M-1", "D=M", "@ARG", "A=M", "M=D"])

        # SP = ARG + 1 (スタックポインタを復元)
        asm.extend(["@ARG", "D=M+1", "@SP", "M=D"])

        # THAT, THIS, ARG, LCL を順番に復元
        # FRAME(R13) の値から 1, 2, 3, 4 引いたアドレスの値を読み取る
        offsets = [("THAT", 1), ("THIS", 2), ("ARG", 3), ("LCL", 4)]
        for reg, offset in offsets:
            asm.extend(
                [
                    "@R13",
                    "D=M",  # D = FRAME
                    f"@{offset}",
                    "A=D-A",  # A = FRAME - offset
                    "D=M",  # D = *(FRAME - offset)
                    f"@{reg}",
                    "M=D",  # reg = D
                ]
            )

        # goto RET (退避しておいたリターンアドレスへジャンプ)
        asm.extend(["@R14", "A=M", "0;JMP"])

        self.file.write("\n".join(asm) + "\n")

    def write_arithmetic(self, command):
        """算術・論理コマンドのアセンブリコードを出力"""
        self.file.write(f"// {command}\n")

        if command == "add":
            asm = [
                "@SP",
                "AM=M-1",
                "D=M",
                "@SP",
                "A=M-1",
                "M=M+D",
            ]
            self.file.write("\n".join(asm) + "\n")

        elif command == "eq":
            label_true = f"EQ_TRUE_{self.jump_count}"
            label_end = f"EQ_END_{self.jump_count}"
            self.jump_count += 1

            asm = [
                "@SP",
                "AM=M-1",
                "D=M",
                "@SP",
                "A=M-1",
                "D=M-D",
                f"@{label_true}",
                "D;JEQ",
                "@SP",
                "A=M-1",
                "M=0",
                f"@{label_end}",
                "0;JMP",
                f"({label_true})",
                "@SP",
                "A=M-1",
                "M=-1",
                f"({label_end})",
            ]
            self.file.write("\n".join(asm) + "\n")

        elif command == "sub":
            asm = [
                "@SP",
                "AM=M-1",
                "D=M",
                "@SP",
                "A=M-1",
                "M=M-D",
            ]
            self.file.write("\n".join(asm) + "\n")

        elif command == "neg":
            asm = [
                "@SP",
                "A=M-1",
                "M=-M",
            ]
            self.file.write("\n".join(asm) + "\n")

        elif command == "gt":
            label_true = f"GT_TRUE_{self.jump_count}"
            label_end = f"GT_END_{self.jump_count}"
            self.jump_count += 1

            asm = [
                "@SP",
                "AM=M-1",
                "D=M",
                "@SP",
                "A=M-1",
                "D=M-D",
                f"@{label_true}",
                "D;JGT",
                "@SP",
                "A=M-1",
                "M=0",
                f"@{label_end}",
                "0;JMP",
                f"({label_true})",
                "@SP",
                "A=M-1",
                "M=-1",
                f"({label_end})",
            ]
            self.file.write("\n".join(asm) + "\n")

        elif command == "lt":
            label_true = f"LT_TRUE_{self.jump_count}"
            label_end = f"LT_END_{self.jump_count}"
            self.jump_count += 1

            asm = [
                "@SP",
                "AM=M-1",
                "D=M",
                "@SP",
                "A=M-1",
                "D=M-D",
                f"@{label_true}",
                "D;JLT",
                "@SP",
                "A=M-1",
                "M=0",
                f"@{label_end}",
                "0;JMP",
                f"({label_true})",
                "@SP",
                "A=M-1",
                "M=-1",
                f"({label_end})",
            ]
            self.file.write("\n".join(asm) + "\n")

        elif command == "and":
            asm = [
                "@SP",
                "AM=M-1",
                "D=M",
                "@SP",
                "A=M-1",
                "M=M&D",
            ]
            self.file.write("\n".join(asm) + "\n")

        elif command == "or":
            asm = [
                "@SP",
                "AM=M-1",
                "D=M",
                "@SP",
                "A=M-1",
                "M=M|D",
            ]
            self.file.write("\n".join(asm) + "\n")

        elif command == "not":
            asm = [
                "@SP",
                "A=M-1",
                "M=!M",
            ]
            self.file.write("\n".join(asm) + "\n")

    def write_push_pop(self, command, segment, index):
        """C_PUSH または C_POP コマンドのアセンブリコードを出力"""
        self.file.write(f"// {command} {segment} {index}\n")

        if command == C_PUSH:
            if segment == "constant":
                asm = [f"@{index}", "D=A", "@SP", "A=M", "M=D", "@SP", "M=M+1"]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "local":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@LCL",
                    "A=M+D",
                    "D=M",
                    "@SP",
                    "A=M",
                    "M=D",
                    "@SP",
                    "M=M+1",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "argument":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@ARG",
                    "A=M+D",
                    "D=M",
                    "@SP",
                    "A=M",
                    "M=D",
                    "@SP",
                    "M=M+1",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "this":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@THIS",
                    "A=M+D",
                    "D=M",
                    "@SP",
                    "A=M",
                    "M=D",
                    "@SP",
                    "M=M+1",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "that":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@THAT",
                    "A=M+D",
                    "D=M",
                    "@SP",
                    "A=M",
                    "M=D",
                    "@SP",
                    "M=M+1",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "temp":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@5",
                    "A=D+A",
                    "D=M",
                    "@SP",
                    "A=M",
                    "M=D",
                    "@SP",
                    "M=M+1",
                ]

            elif segment == "pointer":
                target = "THIS" if index == 0 else "THAT"
                asm = [f"@{target}", "D=M", "@SP", "A=M", "M=D", "@SP", "M=M+1"]

            elif segment == "static":
                static_symbol = f"{self.file_name}.{index}"
                asm = [
                    f"@{static_symbol}",
                    "D=M",
                    "@SP",
                    "A=M",
                    "M=D",
                    "@SP",
                    "M=M+1",
                ]
                self.file.write("\n".join(asm) + "\n")

        elif command == C_POP:
            if segment == "local":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@LCL",
                    "D=M+D",
                    "@R13",
                    "M=D",
                    "@SP",
                    "AM=M-1",
                    "D=M",
                    "@R13",
                    "A=M",
                    "M=D",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "argument":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@ARG",
                    "D=M+D",
                    "@R13",
                    "M=D",
                    "@SP",
                    "AM=M-1",
                    "D=M",
                    "@R13",
                    "A=M",
                    "M=D",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "this":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@THIS",
                    "D=M+D",
                    "@R13",
                    "M=D",
                    "@SP",
                    "AM=M-1",
                    "D=M",
                    "@R13",
                    "A=M",
                    "M=D",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "that":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@THAT",
                    "D=M+D",
                    "@R13",
                    "M=D",
                    "@SP",
                    "AM=M-1",
                    "D=M",
                    "@R13",
                    "A=M",
                    "M=D",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "temp":
                asm = [
                    f"@{index}",
                    "D=A",
                    "@5",
                    "D=D+A",
                    "@R13",
                    "M=D",
                    "@SP",
                    "AM=M-1",
                    "D=M",
                    "@R13",
                    "A=M",
                    "M=D",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "pointer":
                target = "THIS" if index == 0 else "THAT"
                asm = [
                    "@SP",
                    "AM=M-1",
                    "D=M",
                    f"@{target}",
                    "M=D",
                ]
                self.file.write("\n".join(asm) + "\n")

            elif segment == "static":
                static_symbol = f"{self.file_name}.{index}"
                asm = [
                    "@SP",
                    "AM=M-1",
                    "D=M",
                    f"@{static_symbol}",
                    "M=D",
                ]
                self.file.write("\n".join(asm) + "\n")

    def close(self):
        self.file.close()
