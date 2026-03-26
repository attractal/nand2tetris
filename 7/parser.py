from vm_constants import C_ARITHMETIC, C_POP, C_PUSH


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
        cmd = self.parts[0]
        arithmetic_cmds = ["add", "sub", "neg", "eq", "gt", "lt", "and", "or", "not"]

        if cmd in arithmetic_cmds:
            return C_ARITHMETIC
        elif cmd == "push":
            return C_PUSH
        elif cmd == "pop":
            return C_POP
        return None

    def arg1(self):
        if self.command_type() == C_ARITHMETIC:
            return self.parts[0]
        return self.parts[1]

    def arg2(self):
        return int(self.parts[2])
