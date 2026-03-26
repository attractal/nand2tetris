import re


class JackTokenizer:
    # トークンの種類（定数）
    KEYWORD = "KEYWORD"
    SYMBOL = "SYMBOL"
    IDENTIFIER = "IDENTIFIER"
    INT_CONST = "INT_CONST"
    STRING_CONST = "STRING_CONST"

    def __init__(self, input_file):
        """入力ファイルを開き、トークン化の準備を行う"""
        with open(input_file, "r") as f:
            self.code = f.read()

        # コメント（//, /* */）と余分な空白を取り除く前処理を行う
        self.code = re.sub(r"//.*", "", self.code)
        self.code = re.sub(r"/\*.*?\*/", "", self.code, flags=re.DOTALL)
        self.code = self.code.strip()

        self.tokens = []
        # self.codeを解析してself.tokensにトークンのリストを作成する
        # ここにトークン化のロジックを実装する
        # 正規表現パターン（順番が重要です。文字列やコメントを先にマッチさせます）
        token_pattern = (
            r"(?P<comment>//.*|/\*.*?\*/)|"  # コメント（新規追加）
            r'(?P<string_const>"[^"\n]*")|'  # 文字列（改行を除外）
            r"(?P<keyword>\b(?:class|constructor|function|method|field|static|var|int|char|boolean|void|true|false|null|this|let|do|if|else|while|return)\b)|"
            r"(?P<symbol>[{}()\[\].,;+\-*/&|<>=~])|"  # スペースを除去
            r"(?P<identifier>[a-zA-Z_][a-zA-Z0-9_]*)|"
            r"(?P<int_const>\d+)"
        )

        # DOTALLフラグをつけることで、複数行コメント /* ... */ の中の改行もマッチするようになります
        for match in re.finditer(token_pattern, self.code, flags=re.DOTALL):
            for group_name, value in match.groupdict().items():
                if value is not None:
                    # コメントとしてマッチした場合はトークンリストに追加せずスキップ
                    if group_name == "comment":
                        break

                    token_type = getattr(self, group_name.upper())
                    self.tokens.append((token_type, value))
                    break

        self.current_token_index = -1

    def has_more_tokens(self) -> bool:
        """まだトークンが残っているか？"""
        return self.current_token_index + 1 < len(self.tokens)

    def advance(self):
        """次のトークンを読み込み、それを現在のトークンとする"""
        self.current_token_index += 1

    def token_type(self) -> str:
        """現在のトークンの種類を返す"""
        # TODO: 現在の self.tokens[self.current_token_index] の種類を判定して返す
        if 0 <= self.current_token_index < len(self.tokens):
            return self.tokens[self.current_token_index][0]
        pass

    # TODO: token_type に応じて、keyword(), symbol(), identifier(), int_val(), string_val() などのメソッドを実装する
    def keyword(self) -> str:
        """現在のトークンがキーワードの場合、そのキーワードを返す"""
        if self.token_type() == self.KEYWORD:
            return self.tokens[self.current_token_index][1]
        pass

    def symbol(self) -> str:
        """現在のトークンがシンボルの場合、そのシンボルを返す"""
        if self.token_type() == self.SYMBOL:
            return self.tokens[self.current_token_index][1]
        pass

    def identifier(self) -> str:
        """現在のトークンが識別子の場合、その識別子を返す"""
        if self.token_type() == self.IDENTIFIER:
            return self.tokens[self.current_token_index][1]
        pass

    def int_val(self) -> int:
        """現在のトークンが整数定数の場合、その整数値を返す"""
        if self.token_type() == self.INT_CONST:
            return int(self.tokens[self.current_token_index][1])
        pass

    def string_val(self) -> str:
        """現在のトークンが文字列定数の場合、その文字列を返す（ダブルクォートは除く）"""
        if self.token_type() == self.STRING_CONST:
            return self.tokens[self.current_token_index][1][
                1:-1
            ]  # ダブルクォートを除く
        pass
