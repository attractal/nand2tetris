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
