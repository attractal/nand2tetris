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


class Parser:
    """
    .vmファイルを読み込み、空白やコメントを削除し、
    コマンドを扱いやすい要素に分解するクラス
    """

    def __init__(self, input_file):
        with open(input_file, "r") as f:
            self.commands = []
            for line in f:
                line = line.split("//")[0].strip()
                if line:
                    self.commands.append(line)

        self.current_command_index = -1
        self.current_command = ""
        self.parts = []

    def has_more_commands(self):
        return self.current_command_index + 1 < len(self.commands)

    def advance(self):
        self.current_command_index += 1
        self.current_command = self.commands[self.current_command_index]
        self.parts = self.current_command.split()

    def command_type(self):
        """現在のコマンドの種類を返す"""
        cmd = self.parts[0]
        arithmetic_cmds = ["add", "sub", "neg", "eq", "gt", "lt", "and", "or", "not"]

        if cmd in arithmetic_cmds:
            return C_ARITHMETIC
        elif cmd == "push":
            return C_PUSH
        elif cmd == "pop":
            return C_POP
        elif cmd == "label":
            return C_LABEL
        elif cmd == "goto":
            return C_GOTO
        elif cmd == "if-goto":
            return C_IF
        elif cmd == "function":
            return C_FUNCTION
        elif cmd == "return":
            return C_RETURN
        elif cmd == "call":
            return C_CALL
        return None

    def arg1(self):
        """
        現在のコマンドの最初の引数を返す。
        C_RETURNの場合は呼ばれてはならない。
        """
        if self.command_type() == C_ARITHMETIC:
            return self.parts[0]  # 算術コマンドはコマンド自体を返す
        return self.parts[
            1
        ]  # それ以外は2番目の単語 (例: label LOOP_START なら "LOOP_START")

    def arg2(self):
        """
        現在のコマンドの2番目の引数を返す。
        C_PUSH, C_POP, C_FUNCTION, C_CALL の場合のみ呼ばれる。
        """
        return int(self.parts[2])  # 例: call Sys.init 0 なら 0
