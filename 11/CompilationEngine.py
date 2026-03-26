from JackTokenizer import JackTokenizer
from SymbolTable import SymbolTable
from VMWriter import VMWriter


class CompilationEngine:
    def __init__(self, input_file: str, output_file: str):
        self.tokenizer = JackTokenizer(input_file)
        self.symbol_table = SymbolTable()
        self.vm_writer = VMWriter(output_file)
        self.current_class_name = ""
        self.label_counter = 0

        if self.tokenizer.has_more_tokens():
            self.tokenizer.advance()
            self.compile_class()

    # TODO [11章]: _process() と write_xml() はXML出力用なので最終的には削除、
    # または「現在のトークンの値を取得して、次に進む」だけのヘルパー関数に書き換えます。

    def compile_subroutine(self):
        # 新しいサブルーチンの開始準備
        self.symbol_table.start_subroutine()

        # サブルーチンの種類 ('constructor', 'function', 'method') を保存
        subroutine_type = self.tokenizer.keyword()
        self.tokenizer.advance()

        # 戻り値の型 ('void' または型名) は読み飛ばす
        self.tokenizer.advance()

        # サブルーチン名を取得
        subroutine_name = self.tokenizer.identifier()
        self.tokenizer.advance()

        # 'method' の場合、暗黙の第1引数として 'this' を登録する
        if subroutine_type == "method":
            self.symbol_table.define("this", self.current_class_name, "ARG")

        # '(' を読み飛ばして引数リストをコンパイル
        self.tokenizer.advance()
        self.compile_parameter_list()
        # ')' を読み飛ばす
        self.tokenizer.advance()

        # '{' を読み飛ばす
        self.tokenizer.advance()

        # ローカル変数(var)の宣言が続く限りコンパイル
        while (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() == "var"
        ):
            self.compile_var_dec()

        # ローカル変数の数を取得して function コマンドを出力
        n_locals = self.symbol_table.var_count("VAR")
        self.vm_writer.write_function(
            f"{self.current_class_name}.{subroutine_name}", n_locals
        )

        # サブルーチンの種類に応じた初期化VMコードを出力
        if subroutine_type == "constructor":
            n_fields = self.symbol_table.var_count("FIELD")
            self.vm_writer.write_push("constant", n_fields)
            self.vm_writer.write_call("Memory.alloc", 1)
            self.vm_writer.write_pop("pointer", 0)

        elif subroutine_type == "method":
            self.vm_writer.write_push("argument", 0)
            self.vm_writer.write_pop("pointer", 0)

        # 本体の文(statements)をコンパイル
        self.compile_statements()

        # '}' を読み飛ばす
        self.tokenizer.advance()

    def compile_class(self):
        # TODO [11章]: <class> などのXML出力はすべて削除して、コンパイルの処理だけを書くようにします。
        # 'class'
        self.tokenizer.advance()

        # TODO [11章]: クラス名を取得して self.current_class_name に保存する
        self.current_class_name = self.tokenizer.identifier()
        self.tokenizer.advance()

        # '{'
        self.tokenizer.advance()

        while (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() in ["static", "field"]
        ):
            self.compile_class_var_dec()

        # サブルーチン宣言 (constructor, function, method) を処理
        while (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() in ["constructor", "function", "method"]
        ):
            self.compile_subroutine()

        # '}'
        self.tokenizer.advance()

    def compile_class_var_dec(self):
        # TODO [11章]: 変数の属性(kind: 'static' or 'field')を取得する
        kind = self.tokenizer.keyword()  # 'static' or 'field'
        self.tokenizer.advance()

        # TODO [11章]: 変数の型(type: 'int', 'boolean', クラス名など)を取得する
        if self.tokenizer.token_type() == self.tokenizer.KEYWORD:
            type = self.tokenizer.keyword()  # 'int', 'boolean', 'char', etc.
        else:
            type = self.tokenizer.identifier()  # クラス名
        self.tokenizer.advance()

        # TODO [11章]: 変数名(name)を取得する
        name = self.tokenizer.identifier()
        self.tokenizer.advance()

        # TODO [11章]: self.symbol_table.define(name, type, kind) を呼んでテーブルに登録！
        self.symbol_table.define(
            name, type, kind.upper()
        )  # 'static' -> 'STATIC', 'field' -> 'FIELD'

        # TODO [11章]: カンマ(,)が続く場合、同じ type と kind で複数の name をテーブルに登録する
        while (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ","
        ):
            self.tokenizer.advance()
            name = self.tokenizer.identifier()
            self.tokenizer.advance()
            self.symbol_table.define(name, type, kind.upper())

        self.tokenizer.advance()  # ';' を読み飛ばす

    def compile_parameter_list(self):
        # 閉じカッコ ')' でないなら引数が存在する
        if not (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ")"
        ):
            # 1つ目の引数の型(type)を取得
            if self.tokenizer.token_type() == self.tokenizer.KEYWORD:
                var_type = self.tokenizer.keyword()
            else:
                var_type = self.tokenizer.identifier()
            self.tokenizer.advance()

            # 1つ目の引数の名前(name)を取得して ARG として登録
            name = self.tokenizer.identifier()
            self.symbol_table.define(name, var_type, "ARG")
            self.tokenizer.advance()

            # カンマが続く限り、複数の引数を処理
            while (
                self.tokenizer.token_type() == self.tokenizer.SYMBOL
                and self.tokenizer.symbol() == ","
            ):
                self.tokenizer.advance()  # ',' を読み飛ばす

                # 型(type)を取得
                if self.tokenizer.token_type() == self.tokenizer.KEYWORD:
                    var_type = self.tokenizer.keyword()
                else:
                    var_type = self.tokenizer.identifier()
                self.tokenizer.advance()

                # 名前(name)を取得して ARG として登録
                name = self.tokenizer.identifier()
                self.symbol_table.define(name, var_type, "ARG")
                self.tokenizer.advance()

    def compile_var_dec(self):
        # 'var' を読み飛ばす
        self.tokenizer.advance()

        # 型(type)を取得
        if self.tokenizer.token_type() == self.tokenizer.KEYWORD:
            var_type = self.tokenizer.keyword()
        else:
            var_type = self.tokenizer.identifier()
        self.tokenizer.advance()

        # 1つ目の変数名(name)を取得して VAR として登録
        name = self.tokenizer.identifier()
        self.symbol_table.define(name, var_type, "VAR")
        self.tokenizer.advance()

        # カンマが続く限り、同じ型の変数を複数登録
        while (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ","
        ):
            self.tokenizer.advance()  # ',' を読み飛ばす

            name = self.tokenizer.identifier()
            self.symbol_table.define(name, var_type, "VAR")
            self.tokenizer.advance()

        # ';' を読み飛ばす
        self.tokenizer.advance()

    def compile_statements(self):
        # 次のトークンが let, if, while, do, return のいずれかである限りループ
        while (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() in ["let", "if", "while", "do", "return"]
        ):
            kw = self.tokenizer.keyword()
            if kw == "let":
                self.compile_let()
            elif kw == "if":
                self.compile_if()
            elif kw == "while":
                self.compile_while()
            elif kw == "do":
                self.compile_do()
            elif kw == "return":
                self.compile_return()

    def compile_let(self):
        # 'let' を読み飛ばす
        self.tokenizer.advance()

        # 左辺の変数名を取得
        var_name = self.tokenizer.identifier()
        self.tokenizer.advance()

        # SymbolTable から変数の属性とインデックスを取得
        kind = self.symbol_table.kind_of(var_name)
        index = self.symbol_table.index_of(var_name)

        print(f"DEBUG: 検索結果 kind = '{kind}'")

        # SymbolTableの属性(kind)を、VMのセグメント名に変換するための辞書
        segment_map = {
            "VAR": "local",
            "ARG": "argument",
            "FIELD": "this",
            "STATIC": "static",
        }
        segment = segment_map[kind]

        is_array = False

        # '[' が来たら配列への代入
        if (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == "["
        ):
            is_array = True
            self.tokenizer.advance()  # '[' を読み飛ばす

            # インデックスの式(i)をコンパイル（結果がスタックに積まれる）
            self.compile_expression()
            self.tokenizer.advance()  # ']' を読み飛ばす

            # 配列のベースアドレス(a)をスタックに積む
            self.vm_writer.write_push(segment, index)
            # ベースアドレス + インデックス = 対象のメモリアドレス
            self.vm_writer.write_arithmetic("ADD")

        # '=' を読み飛ばす
        self.tokenizer.advance()

        # 右辺の式をコンパイル（結果がスタックの一番上に積まれる）
        self.compile_expression()

        # ';' を読み飛ばす
        self.tokenizer.advance()

        # 変数への代入処理（配列か通常の変数かで分岐）
        if is_array:
            # 罠への対策: 右辺の計算結果を temp 0 に一時退避
            self.vm_writer.write_pop("temp", 0)
            # 計算しておいた左辺のアドレスを THATポインタ (pointer 1) にセット
            self.vm_writer.write_pop("pointer", 1)
            # 退避していた右辺の値をスタックに戻す
            self.vm_writer.write_push("temp", 0)
            # THATの指す先 (that 0) に値を格納
            self.vm_writer.write_pop("that", 0)
        else:
            # 通常の変数の場合は、そのまま対応するセグメントへ pop
            self.vm_writer.write_pop(segment, index)

    def compile_if(self):
        # ユニークなラベルを生成
        label_false = f"IF_FALSE_{self.label_counter}"
        label_end = f"IF_END_{self.label_counter}"
        self.label_counter += 1

        # 'if' と '(' を読み飛ばす
        self.tokenizer.advance()
        self.tokenizer.advance()

        # 条件式をコンパイル（trueなら-1、falseなら0がスタックに積まれる）
        self.compile_expression()

        # ')' を読み飛ばす
        self.tokenizer.advance()

        # 条件を反転させる (not)
        # これにより「もし条件が false なら label_false に飛ぶ」という動きになる
        self.vm_writer.write_arithmetic("NOT")
        self.vm_writer.write_if(label_false)

        # '{' を読み飛ばして、ifブロック内の処理をコンパイル
        self.tokenizer.advance()
        self.compile_statements()
        self.tokenizer.advance()  # '}' を読み飛ばす

        # ifブロックが終わったら、elseブロックを飛び越えるために end へジャンプ
        self.vm_writer.write_goto(label_end)

        # ここから else ブロック（または if 文の直後）
        self.vm_writer.write_label(label_false)

        # 'else' がある場合
        if (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() == "else"
        ):
            # 'else' と '{' を読み飛ばす
            self.tokenizer.advance()
            self.tokenizer.advance()

            # elseブロック内の処理をコンパイル
            self.compile_statements()

            # '}' を読み飛ばす
            self.tokenizer.advance()

        # if文全体の終了地点
        self.vm_writer.write_label(label_end)

    def compile_while(self):
        # ユニークなラベルを生成
        label_exp = f"WHILE_EXP_{self.label_counter}"
        label_end = f"WHILE_END_{self.label_counter}"
        self.label_counter += 1

        # 'while' と '(' を読み飛ばす
        self.tokenizer.advance()
        self.tokenizer.advance()

        # ループの開始地点（条件判定の前）のラベルを出力
        self.vm_writer.write_label(label_exp)

        # 条件式をコンパイル
        self.compile_expression()

        # ')' を読み飛ばす
        self.tokenizer.advance()

        # 条件を反転させ、falseならループ終了(label_end)へジャンプ
        self.vm_writer.write_arithmetic("NOT")
        self.vm_writer.write_if(label_end)

        # '{' を読み飛ばす
        self.tokenizer.advance()

        # ループ内の処理をコンパイル
        self.compile_statements()

        # '}' を読み飛ばす
        self.tokenizer.advance()

        # ループの先頭に戻る
        self.vm_writer.write_goto(label_exp)

        # ループの終了地点
        self.vm_writer.write_label(label_end)

    def compile_do(self):
        # 'do' を読み飛ばす
        self.tokenizer.advance()

        # 1つ目の識別子 (サブルーチン名、クラス名、または変数名)
        name1 = self.tokenizer.identifier()
        self.tokenizer.advance()

        n_args = 0
        call_name = ""

        # '.' が続く場合 (例: Math.multiply() や myObj.doSomething())
        if (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == "."
        ):
            self.tokenizer.advance()  # '.' を読み飛ばす

            # 2つ目の識別子 (メソッド名または関数名)
            name2 = self.tokenizer.identifier()
            self.tokenizer.advance()

            # name1 が変数としてSymbolTableに登録されているかチェック
            kind = self.symbol_table.kind_of(name1)

            if kind is not None:
                # 登録されている場合 -> オブジェクトのメソッド呼び出し (varName.methodName)
                # 1. オブジェクト自身(this)をスタックに積む
                segment_map = {
                    "VAR": "local",
                    "ARG": "argument",
                    "FIELD": "this",
                    "STATIC": "static",
                }
                segment = segment_map[kind]
                index = self.symbol_table.index_of(name1)
                self.vm_writer.write_push(segment, index)

                # 2. クラス名を取得し、callする関数名を組み立てる
                class_name = self.symbol_table.type_of(name1)
                call_name = f"{class_name}.{name2}"

                # 暗黙の第1引数としてオブジェクトを渡したので、引数の数を+1する
                n_args += 1
            else:
                # 登録されていない場合 -> クラスの関数呼び出し (ClassName.functionName)
                call_name = f"{name1}.{name2}"

        # '.' がない場合 (例: doSomething()) -> 同じクラス内のメソッド呼び出し
        else:
            # 現在のオブジェクト自身(pointer 0)をスタックに積む
            self.vm_writer.write_push("pointer", 0)
            call_name = f"{self.current_class_name}.{name1}"
            n_args += 1

        # '(' を読み飛ばす
        self.tokenizer.advance()

        # 引数の式リストをコンパイルし、追加の引数の数を取得
        # ※ compile_expression_list が引数の数(int)を返すように後で改修します
        n_args += self.compile_expression_list()

        # ')' を読み飛ばす
        self.tokenizer.advance()

        # サブルーチンを呼び出す
        self.vm_writer.write_call(call_name, n_args)

        # ';' を読み飛ばす
        self.tokenizer.advance()

        # do文は戻り値を使わないため、必ず temp 0 に破棄する
        self.vm_writer.write_pop("temp", 0)

    def compile_return(self):
        # 'return' を読み飛ばす
        self.tokenizer.advance()

        # 次のトークンが ';' でなければ、戻り値の式が存在する
        if not (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ";"
        ):
            # 式をコンパイル（結果がスタックに積まれる）
            self.compile_expression()
        else:
            # 戻り値がない(void)場合は、ダミーとして 0 をスタックに積む
            self.vm_writer.write_push("constant", 0)

        # ';' を読み飛ばす
        self.tokenizer.advance()

        # return コマンドを出力
        self.vm_writer.write_return()

    def compile_expression_list(self) -> int:
        n_args = 0

        # 閉じカッコ ')' でないなら引数が存在する
        if not (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ")"
        ):
            # 1つ目の式をコンパイル（結果がスタックに積まれる）
            self.compile_expression()
            n_args += 1

            # カンマが続く限り、複数の式を処理
            while (
                self.tokenizer.token_type() == self.tokenizer.SYMBOL
                and self.tokenizer.symbol() == ","
            ):
                self.tokenizer.advance()  # ',' を読み飛ばす
                self.compile_expression()
                n_args += 1

        return n_args

    def compile_expression(self):
        # 最初の term をコンパイル
        self.compile_term()

        # 演算子(op)のリストと、対応するVMコマンドのマッピング
        ops = ["+", "-", "*", "/", "&", "|", "<", ">", "="]

        # 演算子が続く限りループ
        while (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() in ops
        ):
            op = self.tokenizer.symbol()
            self.tokenizer.advance()  # 演算子を読み飛ばす

            # 次の term をコンパイル
            self.compile_term()

            # 保存しておいた演算子(op)に基づいてVMコマンドを出力
            if op == "+":
                self.vm_writer.write_arithmetic("ADD")
            elif op == "-":
                self.vm_writer.write_arithmetic("SUB")
            elif op == "*":
                # 乗算はOSの関数を呼び出す
                self.vm_writer.write_call("Math.multiply", 2)
            elif op == "/":
                # 除算はOSの関数を呼び出す
                self.vm_writer.write_call("Math.divide", 2)
            elif op == "&":
                self.vm_writer.write_arithmetic("AND")
            elif op == "|":
                self.vm_writer.write_arithmetic("OR")
            elif op == "<":
                self.vm_writer.write_arithmetic("LT")
            elif op == ">":
                self.vm_writer.write_arithmetic("GT")
            elif op == "=":
                self.vm_writer.write_arithmetic("EQ")

    def compile_term(self):
        token_type = self.tokenizer.token_type()

        # 1. 整数定数
        if token_type == self.tokenizer.INT_CONST:
            self.vm_writer.write_push("constant", self.tokenizer.int_val())
            self.tokenizer.advance()

        # 2. 文字列定数
        elif token_type == self.tokenizer.STRING_CONST:
            string_val = self.tokenizer.string_val()
            # 文字列の長さで String オブジェクトを生成
            self.vm_writer.write_push("constant", len(string_val))
            self.vm_writer.write_call("String.new", 1)
            # 1文字ずつ appendChar で追加していく
            for char in string_val:
                self.vm_writer.write_push("constant", ord(char))
                self.vm_writer.write_call("String.appendChar", 2)
            self.tokenizer.advance()

        # 3. キーワード定数 (true, false, null, this)
        elif token_type == self.tokenizer.KEYWORD:
            kw = self.tokenizer.keyword()
            if kw == "true":
                self.vm_writer.write_push("constant", 0)
                self.vm_writer.write_arithmetic(
                    "NOT"
                )  # 0 をビット反転させて -1 (true) にする
            elif kw in ["false", "null"]:
                self.vm_writer.write_push("constant", 0)
            elif kw == "this":
                self.vm_writer.write_push("pointer", 0)
            self.tokenizer.advance()

        # 4. カッコ '(' expression ')' または 単項演算子 (-, ~)
        elif token_type == self.tokenizer.SYMBOL:
            sym = self.tokenizer.symbol()
            if sym == "(":
                self.tokenizer.advance()  # '('
                self.compile_expression()
                self.tokenizer.advance()  # ')'
            elif sym in ["-", "~"]:
                self.tokenizer.advance()  # 演算子
                self.compile_term()  # termをコンパイル
                if sym == "-":
                    self.vm_writer.write_arithmetic("NEG")
                else:
                    self.vm_writer.write_arithmetic("NOT")

        # 5. 識別子 (変数、配列、またはサブルーチン呼び出し)
        elif token_type == self.tokenizer.IDENTIFIER:
            # まず識別子の名前を保存して、トークンを1つ進める（先読み）
            name = self.tokenizer.identifier()
            self.tokenizer.advance()

            # 進んだ後のトークンが '[' なら配列アクセス
            if (
                self.tokenizer.token_type() == self.tokenizer.SYMBOL
                and self.tokenizer.symbol() == "["
            ):
                self.tokenizer.advance()  # '['
                self.compile_expression()  # インデックスの式
                self.tokenizer.advance()  # ']'

                # 配列のベースアドレスをスタックに積む
                kind = self.symbol_table.kind_of(name)
                index = self.symbol_table.index_of(name)
                segment_map = {
                    "VAR": "local",
                    "ARG": "argument",
                    "FIELD": "this",
                    "STATIC": "static",
                }
                self.vm_writer.write_push(segment_map[kind], index)

                # アドレスを加算 (ベース + インデックス)
                self.vm_writer.write_arithmetic("ADD")

                # 加算したアドレスを THATポインタ にセットし、その指す先の値を取得する
                self.vm_writer.write_pop("pointer", 1)
                self.vm_writer.write_push("that", 0)

            # '(' または '.' ならサブルーチン呼び出し（compile_do とほぼ同じロジック）
            elif (
                self.tokenizer.token_type() == self.tokenizer.SYMBOL
                and self.tokenizer.symbol() in ["(", "."]
            ):
                sym = self.tokenizer.symbol()
                n_args = 0
                call_name = ""

                if sym == ".":
                    self.tokenizer.advance()  # '.'
                    method_name = self.tokenizer.identifier()
                    self.tokenizer.advance()

                    kind = self.symbol_table.kind_of(name)
                    if kind is not None:
                        # オブジェクトのメソッド呼び出し (thisをスタックに積む)
                        segment_map = {
                            "VAR": "local",
                            "ARG": "argument",
                            "FIELD": "this",
                            "STATIC": "static",
                        }
                        self.vm_writer.write_push(
                            segment_map[kind], self.symbol_table.index_of(name)
                        )
                        class_name = self.symbol_table.type_of(name)
                        call_name = f"{class_name}.{method_name}"
                        n_args += 1
                    else:
                        # クラスの関数呼び出し
                        call_name = f"{name}.{method_name}"

                    self.tokenizer.advance()  # '('
                    n_args += self.compile_expression_list()
                    self.tokenizer.advance()  # ')'

                elif sym == "(":
                    # 同じクラス内のメソッド呼び出し
                    self.vm_writer.write_push("pointer", 0)
                    call_name = f"{self.current_class_name}.{name}"
                    n_args += 1

                    self.tokenizer.advance()  # '('
                    n_args += self.compile_expression_list()
                    self.tokenizer.advance()  # ')'

                # do文と違い、式の途中なので戻り値は破棄しない (pop temp 0 をしない)
                self.vm_writer.write_call(call_name, n_args)

            # 記号が続かない場合は、ただの変数
            else:
                kind = self.symbol_table.kind_of(name)
                index = self.symbol_table.index_of(name)
                segment_map = {
                    "VAR": "local",
                    "ARG": "argument",
                    "FIELD": "this",
                    "STATIC": "static",
                }
                self.vm_writer.write_push(segment_map[kind], index)
