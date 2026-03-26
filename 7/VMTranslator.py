import os
import sys

from code_writer import CodeWriter
from parser import Parser
from vm_constants import (
    C_ARITHMETIC,
    C_POP,
    C_PUSH,
    C_LABEL,
    C_GOTO,
    C_IF,
    C_FUNCTION,
    C_RETURN,
    C_CALL,
)


def main():
    if len(sys.argv) != 2:
        print("Usage: python VMTranslator.py <file.vm or directory>")
        sys.exit(1)

    path = sys.argv[1]
    vm_files = []
    out_path = ""

    # 入力がディレクトリか単一ファイルか判定
    if os.path.isdir(path):
        out_path = os.path.join(path, os.path.basename(os.path.normpath(path)) + ".asm")
        vm_files = [
            os.path.join(path, f) for f in os.listdir(path) if f.endswith(".vm")
        ]
    else:
        out_path = path.replace(".vm", ".asm")
        vm_files = [path]

    code_writer = CodeWriter(out_path)

    # 入力がディレクトリの場合は、OSの起動とみなしてブートストラップコードを出力
    if os.path.isdir(path):
        code_writer.write_init()

    for vm_file in vm_files:
        # ファイル名（拡張子なし）を取得（static変数のシンボル生成などに使用）
        file_name = os.path.basename(vm_file).replace(".vm", "")
        code_writer.set_file_name(file_name)

        parser = Parser(vm_file)

        while parser.has_more_commands():
            parser.advance()
            cmd_type = parser.command_type()

            if cmd_type == C_ARITHMETIC:
                code_writer.write_arithmetic(parser.arg1())
            elif cmd_type in (C_PUSH, C_POP):
                code_writer.write_push_pop(cmd_type, parser.arg1(), parser.arg2())
            elif cmd_type == C_LABEL:
                code_writer.write_label(parser.arg1())
            elif cmd_type == C_GOTO:
                code_writer.write_goto(parser.arg1())
            elif cmd_type == C_IF:
                code_writer.write_if(parser.arg1())
            elif cmd_type == C_FUNCTION:
                code_writer.write_function(parser.arg1(), parser.arg2())
            elif cmd_type == C_RETURN:
                code_writer.write_return()
            elif cmd_type == C_CALL:
                code_writer.write_call(parser.arg1(), parser.arg2())

    code_writer.close()
    print(f"Translation completed: {out_path}")


if __name__ == "__main__":
    main()
