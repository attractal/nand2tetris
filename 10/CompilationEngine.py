class CompilationEngine:
    def __init__(self, tokenizer, output_file):
        """与えられた入力と出力で新しくコンパイルエンジンを生成する"""
        self.tokenizer = tokenizer
        self.out = open(output_file, "w")

        # 最初のトークンを読み込んでおく
        if self.tokenizer.has_more_tokens():
            self.tokenizer.advance()

    def _process(self):
        """現在のトークンをXMLとして出力し、次のトークンへ進むヘルパーメソッド"""
        token_type = self.tokenizer.token_type()

        if token_type == self.tokenizer.KEYWORD:
            self.write_xml("keyword", self.tokenizer.keyword())
        elif token_type == self.tokenizer.SYMBOL:
            self.write_xml("symbol", self.tokenizer.symbol())
        elif token_type == self.tokenizer.IDENTIFIER:
            self.write_xml("identifier", self.tokenizer.identifier())
        elif token_type == self.tokenizer.INT_CONST:
            self.write_xml("integerConstant", self.tokenizer.int_val())
        elif token_type == self.tokenizer.STRING_CONST:
            self.write_xml("stringConstant", self.tokenizer.string_val())

        # トークンを1つ進める
        if self.tokenizer.has_more_tokens():
            self.tokenizer.advance()

    def close(self):
        self.out.close()

    def write_xml(self, tag, value):
        """XMLタグを出力するヘルパー関数（特殊文字のエスケープ対応）"""
        if tag == "symbol":
            if value == "<":
                value = "&lt;"
            elif value == ">":
                value = "&gt;"
            elif value == "&":
                value = "&amp;"
            # ダブルクォーテーションも出力することがあれば '&quot;' に変換します
            elif value == '"':
                value = "&quot;"

        self.out.write(f"<{tag}> {value} </{tag}>\n")

    def compile_class(self):
        """'class' クラス名 '{' クラスの変数宣言* サブルーチン宣言* '}' をコンパイルする"""
        self.out.write("<class>\n")

        # 例: 'class' キーワードの処理
        self.write_xml("keyword", "class")
        self.tokenizer.advance()

        # TODO: クラス名（identifier）の処理
        if self.tokenizer.token_type() == self.tokenizer.IDENTIFIER:
            self.write_xml("identifier", self.tokenizer.identifier())
            self.tokenizer.advance()

        # TODO: '{'（symbol）の処理
        if (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == "{"
        ):
            self.write_xml("symbol", "{")
            self.tokenizer.advance()

        # TODO: 変数宣言(compile_class_var_dec)やサブルーチン(compile_subroutine)の呼び出し
        while (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() in ["static", "field"]
        ):
            self.compile_class_var_dec()
        while (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() in ["constructor", "function", "method"]
        ):
            self.compile_subroutine()

        # TODO: '}'（symbol）の処理
        if (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == "}"
        ):
            self.write_xml("symbol", "}")
            self.tokenizer.advance()

        self.out.write("</class>\n")

    def compile_statements(self):
        """一連の文をコンパイルする。'{' や '}' は含まない"""
        self.out.write("<statements>\n")

        # TODO: 次のトークンが let, if, while, do, return のいずれかである限りループ
        # 例: if 次のトークンが 'let' なら self.compile_let() を呼ぶ
        while (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() in ["let", "if", "while", "do", "return"]
        ):
            if self.tokenizer.keyword() == "let":
                self.compile_let()
            elif self.tokenizer.keyword() == "if":
                self.compile_if()
            elif self.tokenizer.keyword() == "while":
                self.compile_while()
            elif self.tokenizer.keyword() == "do":
                self.compile_do()
            elif self.tokenizer.keyword() == "return":
                self.compile_return()

        self.out.write("</statements>\n")

    # TODO: compile_let, compile_if, compile_while, compile_expression など、必要なメソッドをすべて定義する

    def compile_let(self):
        self.out.write("<letStatement>\n")

        self._process()  # 'let'
        self._process()  # varName

        # 配列のインデックス指定 '[' expression ']' がある場合
        if (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == "["
        ):
            self._process()  # '['
            self.compile_expression()
            self._process()  # ']'

        self._process()  # '='
        self.compile_expression()
        self._process()  # ';'

        self.out.write("</letStatement>\n")

    def compile_if(self):
        self.out.write("<ifStatement>\n")

        self._process()  # 'if'
        self._process()  # '('
        self.compile_expression()
        self._process()  # ')'
        self._process()  # '{'
        self.compile_statements()
        self._process()  # '}'

        # 'else' がある場合
        if (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() == "else"
        ):
            self._process()  # 'else'
            self._process()  # '{'
            self.compile_statements()
            self._process()  # '}'

        self.out.write("</ifStatement>\n")

    def compile_while(self):
        self.out.write("<whileStatement>\n")

        self._process()  # 'while'
        self._process()  # '('
        self.compile_expression()
        self._process()  # ')'
        self._process()  # '{'
        self.compile_statements()
        self._process()  # '}'

        self.out.write("</whileStatement>\n")

    def compile_do(self):
        self.out.write("<doStatement>\n")

        self._process()  # 'do'
        # サブルーチン呼び出しの処理（例: 'do' subroutineCall ';'）
        # サブルーチン呼び出しは、サブルーチン名 (例: 'mySubroutine') か、クラス名/変数名 (例: 'MyClass' または 'myObject') とサブルーチン名の組み合わせ (例: 'MyClass.mySubroutine' または 'myObject.mySubroutine') のいずれかで始まります
        if self.tokenizer.token_type() == self.tokenizer.IDENTIFIER:
            self._process()  # サブルーチン名またはクラス名/変数名
            if (
                self.tokenizer.token_type() == self.tokenizer.SYMBOL
                and self.tokenizer.symbol() == "."
            ):
                self._process()  # '.'
                self._process()  # サブルーチン名
            self._process()  # '('
            self.compile_expression_list()
            self._process()  # ')'
        self._process()  # ';'
        self.out.write("</doStatement>\n")

    def compile_return(self):
        self.out.write("<returnStatement>\n")

        self._process()  # 'return'
        # expression がある場合
        if not (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ";"
        ):
            self.compile_expression()
        self._process()  # ';'

        self.out.write("</returnStatement>\n")

    def compile_expression(self):
        """term (op term)* をコンパイルする"""
        self.out.write("<expression>\n")

        # 最初の term
        self.compile_term()

        # 演算子(op)が続く限りループ
        ops = ["+", "-", "*", "/", "&", "|", "<", ">", "="]
        while (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() in ops
        ):
            self._process()  # 演算子(op)
            self.compile_term()  # 次の term

        self.out.write("</expression>\n")

    def compile_term(self):
        """
        integerConstant | stringConstant | keywordConstant |
        varName | varName '[' expression ']' | subroutineCall |
        '(' expression ')' | unaryOp term
        をコンパイルする
        """
        self.out.write("<term>\n")

        token_type = self.tokenizer.token_type()

        # 1. 整数定数 or 文字列定数
        if token_type in [self.tokenizer.INT_CONST, self.tokenizer.STRING_CONST]:
            self._process()

        # 2. キーワード定数 (true, false, null, this)
        elif token_type == self.tokenizer.KEYWORD and self.tokenizer.keyword() in [
            "true",
            "false",
            "null",
            "this",
        ]:
            self._process()

        # 3. 単項演算子 (unaryOp term)
        elif token_type == self.tokenizer.SYMBOL and self.tokenizer.symbol() in [
            "-",
            "~",
        ]:
            self._process()  # '-' または '~'
            self.compile_term()  # 再帰呼び出し

        # 4. カッコで囲まれた式 '(' expression ')'
        elif token_type == self.tokenizer.SYMBOL and self.tokenizer.symbol() == "(":
            self._process()  # '('
            self.compile_expression()
            self._process()  # ')'

        # 5. 識別子 (変数名、配列、またはサブルーチン呼び出し)
        elif token_type == self.tokenizer.IDENTIFIER:
            # 【重要: LL(1) 先読みロジック】
            # ここでは識別子が単なる変数 'x' なのか、配列 'a[i]' なのか、関数 'foo()' なのかが分かりません。
            # そのため、まず識別子を出力（_process）して、トークンを「1つ先」に進めます。
            self._process()

            # 進んだ後の「現在のトークン」をチェックして分岐します。
            if self.tokenizer.token_type() == self.tokenizer.SYMBOL:
                sym = self.tokenizer.symbol()

                if sym == "[":
                    # 配列アクセス (varName '[' expression ']')
                    self._process()  # '['
                    self.compile_expression()
                    self._process()  # ']'

                elif sym == "(":
                    # メソッド呼び出し (subroutineName '(' expressionList ')')
                    self._process()  # '('
                    self.compile_expression_list()
                    self._process()  # ')'

                elif sym == ".":
                    # クラス・オブジェクトのメソッド呼び出し (className.subroutineName '(' expressionList ')')
                    self._process()  # '.'
                    self._process()  # subroutineName (identifier)
                    self._process()  # '('
                    self.compile_expression_list()
                    self._process()  # ')'

                # 上記のどれでもない場合（例：直後が '+' や ';' など）は、
                # 単なる変数だったということなので、何もしません。

        self.out.write("</term>\n")

    def compile_expression_list(self):
        """(expression (',' expression)* )? をコンパイルする"""
        self.out.write("<expressionList>\n")

        # 閉じカッコ ')' でない限り、式（expression）が存在する
        if not (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ")"
        ):
            self.compile_expression()

            # カンマが続く限り、複数の式を処理
            while (
                self.tokenizer.token_type() == self.tokenizer.SYMBOL
                and self.tokenizer.symbol() == ","
            ):
                self._process()  # ','
                self.compile_expression()

        self.out.write("</expressionList>\n")

    def compile_class_var_dec(self):
        self.out.write("<classVarDec>\n")

        self._process()  # 'static' か 'field'
        self._process()  # type (例: 'int', 'boolean', あるいはクラス名)
        self._process()  # varName

        # カンマが続く限り、複数の変数を宣言している
        while (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ","
        ):
            self._process()  # ','
            self._process()  # varName

        self._process()  # ';' (最後に必ずセミコロンが来る)

        self.out.write("</classVarDec>\n")

    def compile_subroutine(self):
        """('constructor' | 'function' | 'method') ('void' | type) subroutineName '(' parameterList ')' subroutineBody をコンパイルする"""
        self.out.write("<subroutineDec>\n")

        self._process()  # 'constructor' か 'function' か 'method'
        self._process()  # 'void' または 戻り値の型 (type)
        self._process()  # subroutineName
        self._process()  # '('

        self.compile_parameter_list()

        self._process()  # ')'

        # --- ここから subroutineBody の処理 ---
        self.out.write("<subroutineBody>\n")
        self._process()  # '{'

        # ローカル変数の宣言 (var) が続く限りループ
        while (
            self.tokenizer.token_type() == self.tokenizer.KEYWORD
            and self.tokenizer.keyword() == "var"
        ):
            self.compile_var_dec()

        # 文のまとまりを処理
        self.compile_statements()

        self._process()  # '}'
        self.out.write("</subroutineBody>\n")
        # --- subroutineBody ここまで ---

        self.out.write("</subroutineDec>\n")

    def compile_parameter_list(self):
        """((type varName) (',' type varName)*)? をコンパイルする"""
        self.out.write("<parameterList>\n")

        # 閉じカッコ ')' でないなら引数が存在する
        if not (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ")"
        ):
            self._process()  # type
            self._process()  # varName

            # カンマが続く限り、複数の引数を処理
            while (
                self.tokenizer.token_type() == self.tokenizer.SYMBOL
                and self.tokenizer.symbol() == ","
            ):
                self._process()  # ','
                self._process()  # type
                self._process()  # varName

        self.out.write("</parameterList>\n")

    def compile_var_dec(self):
        """'var' type varName (',' varName)* ';' をコンパイルする"""
        self.out.write("<varDec>\n")

        self._process()  # 'var'
        self._process()  # type
        self._process()  # varName

        # カンマが続く限り、同じ型の変数を複数宣言している
        while (
            self.tokenizer.token_type() == self.tokenizer.SYMBOL
            and self.tokenizer.symbol() == ","
        ):
            self._process()  # ','
            self._process()  # varName

        self._process()  # ';'

        self.out.write("</varDec>\n")
