import sys
import os
from CompilationEngine import CompilationEngine


def compile_file(input_path: str):
    """単一の .jack ファイルを .vm ファイルにコンパイルする"""
    output_path = input_path.replace(".jack", ".vm")
    print(f"Compiling {input_path} -> {output_path}")

    # CompilationEngineを呼び出す（__init__内でコンパイルが走る想定）
    engine = CompilationEngine(input_path, output_path)


def main():
    # コマンドライン引数のチェック
    if len(sys.argv) != 2:
        print("Usage: python JackCompiler.py <file.jack|directory>")
        sys.exit(1)

    path = sys.argv[1]

    # 1. 指定されたのが単一のファイルの場合
    if os.path.isfile(path) and path.endswith(".jack"):
        compile_file(path)

    # 2. 指定されたのがディレクトリの場合
    elif os.path.isdir(path):
        for filename in os.listdir(path):
            if filename.endswith(".jack"):
                jack_file_path = os.path.join(path, filename)
                compile_file(jack_file_path)

    else:
        print(
            "Error: 指定されたパスが .jack ファイルまたはディレクトリではありません。"
        )


if __name__ == "__main__":
    main()
