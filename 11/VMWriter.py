class VMWriter:
    SEGMENT_MAP = {
        "CONST": "constant",
        "ARG": "argument",
        "VAR": "local",
        "STATIC": "static",
        "FIELD": "this",
        "POINTER": "pointer",
        "TEMP": "temp",
    }

    def __init__(self, output_file: str):
        """
        新しいファイルを開き、書き込みの準備をする。
        """
        self.file = open(output_file, "w")

    def write_push(self, segment: str, index: int):
        """
        push コマンドを書く。
        segment: 'CONSTANT', 'ARG', 'LOCAL', 'STATIC', 'THIS', 'THAT', 'POINTER', 'TEMP' のいずれか
        """
        segment = self.SEGMENT_MAP.get(segment, segment)
        self.file.write(f"push {segment} {index}\n")

    def write_pop(self, segment: str, index: int):
        """
        pop コマンドを書く。
        segment: 'ARG', 'LOCAL', 'STATIC', 'THIS', 'THAT', 'POINTER', 'TEMP' のいずれか
        """
        segment = self.SEGMENT_MAP.get(segment, segment)
        self.file.write(f"pop {segment} {index}\n")

    def write_arithmetic(self, command: str):
        """
        算術/論理コマンドを書く。
        command: 'ADD', 'SUB', 'NEG', 'EQ', 'GT', 'LT', 'AND', 'OR', 'NOT' のいずれか
        """
        self.file.write(f"{command.lower()}\n")

    def write_label(self, label: str):
        """label コマンドを書く。"""
        self.file.write(f"label {label}\n")

    def write_goto(self, label: str):
        """goto コマンドを書く。"""
        self.file.write(f"goto {label}\n")

    def write_if(self, label: str):
        """if-goto コマンドを書く。"""
        self.file.write(f"if-goto {label}\n")

    def write_call(self, name: str, n_args: int):
        """call コマンドを書く。"""
        self.file.write(f"call {name} {n_args}\n")

    def write_function(self, name: str, n_locals: int):
        """function コマンドを書く。"""
        self.file.write(f"function {name} {n_locals}\n")

    def write_return(self):
        """return コマンドを書く。"""
        self.file.write("return\n")

    def close(self):
        """出力ファイルを閉じる。"""
        self.file.close()
