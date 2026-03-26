class SymbolTable:
    def __init__(self):
        # クラスレベルのテーブル (STATIC, FIELD を保存)
        # 構造のイメージ: { "x": {"type": "int", "kind": "FIELD", "index": 0}, ... }
        self.class_table = {}

        # サブルーチンレベルのテーブル (ARG, VAR を保存)
        self.subroutine_table = {}

        # 各kind（属性）の現在のインデックスを追跡するカウンター
        self.indices = {"STATIC": 0, "FIELD": 0, "ARG": 0, "VAR": 0}

    def start_subroutine(self):
        """
        新しいサブルーチンのコンパイルを開始する際に呼ばれる。
        サブルーチンレベルのテーブルを空にし、ARGとVARのインデックスを0にリセットする。
        """
        self.subroutine_table = {}
        self.indices["ARG"] = 0
        self.indices["VAR"] = 0

    def define(self, name: str, type: str, kind: str):
        # kindを大文字に統一しておく ('STATIC', 'FIELD', 'ARG', 'VAR')
        kind = kind.upper()

        # クラスレベルかサブルーチンレベルかで保存先の辞書を分ける
        if kind in ["STATIC", "FIELD"]:
            self.class_table[name] = {
                "type": type,
                "kind": kind,
                "index": self.indices[kind],
            }
            self.indices[kind] += 1
        elif kind in ["ARG", "VAR"]:
            self.subroutine_table[name] = {
                "type": type,
                "kind": kind,
                "index": self.indices[kind],
            }
            self.indices[kind] += 1

    def var_count(self, kind: str) -> int:
        """
        指定された属性(kind)の変数が、現在のスコープでいくつ定義されているかを返す。
        """
        return self.indices[kind]

    def _lookup(self, name: str):
        """
        内部用のヘルパーメソッド（あると便利です）。
        まずサブルーチンテーブルを探し、なければクラステーブルを探す。
        """
        if name in self.subroutine_table:
            return self.subroutine_table[name]
        elif name in self.class_table:
            return self.class_table[name]
        return None

    def kind_of(self, name: str):
        # まずサブルーチンレベルを探し、なければクラスレベルを探す
        if name in self.subroutine_table:
            return self.subroutine_table[name]["kind"]
        elif name in self.class_table:
            return self.class_table[name]["kind"]

        # どちらにも見つからなければ None を返す（今回ここが呼ばれてしまった）
        return None

    def type_of(self, name: str) -> str:
        """指定された識別子の型(type)を返す。"""
        entry = self._lookup(name)
        return entry["type"] if entry else None

    def index_of(self, name: str) -> int:
        """指定された識別子に割り当てられているインデックスを返す。"""
        entry = self._lookup(name)
        return entry["index"] if entry else None
