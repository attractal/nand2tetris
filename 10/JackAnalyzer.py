import sys
import os
from JackTokenizer import JackTokenizer
from CompilationEngine import CompilationEngine


def analyze_file(input_path):
    """単一の.jackファイルを処理して.xmlを出力する"""
    output_path = input_path.replace(".jack", ".xml")

    tokenizer = JackTokenizer(input_path)
    engine = CompilationEngine(tokenizer, output_path)

    # Jackのプログラムは必ず 'class' から始まる
    engine.compile_class()
    engine.close()

    print(f"Compiled: {input_path} -> {output_path}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python JackAnalyzer.py <file.jack|directory>")
        sys.exit(1)

    path = sys.argv[1]

    if os.path.isfile(path) and path.endswith(".jack"):
        analyze_file(path)
    elif os.path.isdir(path):
        for filename in os.listdir(path):
            if filename.endswith(".jack"):
                analyze_file(os.path.join(path, filename))
    else:
        print("Invalid input file or directory.")


if __name__ == "__main__":
    main()
