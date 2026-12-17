# japanese_ui.py
#
# ==============================
# ===公式UI日本語化プラグイン===
# ========CAFFEE-Editor=========
# ==============================
# 対応バージョン: CAFFEE Editor 2.12.0
#
# 仕組み:
#   - Editor.set_status() のメッセージを翻訳テーブルで日本語化する
#   - メニューのキーバインド表示ラベルを差し替える
#   - スタート画面を日本語で描画する
#   - 入力プロンプトの文言を日本語化する
# 本体の描画 (draw_ui) は上書きしないので、タブバー・検索UI・
# ミニマップ等の新機能と干渉しない。

import curses
import re
import time

# --- ステータスメッセージ翻訳テーブル ---
# {元の英語メッセージ: 日本語メッセージ}
STATUS_MESSAGES = {
    # 基本操作
    "Aborted": "中止しました",
    "Cancelled.": "キャンセルしました。",
    "Operation cancelled.": "操作をキャンセルしました。",
    "Cut line.": "行を切り取りました。",
    "Cut selection.": "選択範囲を切り取りました。",
    "Pasted from system clipboard.": "システムクリップボードから貼り付けました。",
    "Clipboard tool (wl-copy/xclip/xsel/powershell/clip) not found.":
        "クリップボード用ツール (wl-copy/xclip/xsel/powershell/clip) が見つかりません。",
    "Selected all.": "すべて選択しました。",
    "Selection cleared.": "選択を解除しました。",
    "Mark Set": "マーク設定",
    "Mark Unset": "マーク解除",
    "Nothing to undo.": "元に戻す操作はありません。",
    "Nothing to redo.": "やり直し操作はありません。",
    "Invalid line number.": "無効な行番号です。",
    "Yanked 1 line": "1行をコピーしました",
    "This is a read-only buffer.": "読み取り専用バッファです。",
    "Comment aborted.": "コメント操作を中止しました。",
    "No comments found.": "コメントが見つかりません。",
    "Invalid comment pattern: {error}": "無効なコメントパターン: {error}",
    # 保存・ファイル
    "Save cancelled.": "保存をキャンセルしました。",
    "Saveas cancelled.": "名前を付けて保存をキャンセルしました。",
    "File changed on disk.": "ファイルがディスク上で変更されました。",
    "Error saving file: {error}": "ファイル保存エラー: {error}",
    "Backup warning: {error}": "バックアップ警告: {error}",
    "Error creating file: {error}": "ファイル作成エラー: {error}",
    "No files found.": "ファイルが見つかりません。",
    "No recent files.": "最近開いたファイルはありません。",
    "Default setting.json created successfully.": "デフォルトの setting.json を作成しました。",
    "Could not open setting.json": "setting.json を開けませんでした",
    "Configuration reloaded.": "設定を再読み込みしました。",
    # ビルド・実行
    "Cannot run: No filename provided.": "実行できません: ファイル名が指定されていません。",
    "Build aborted: save failed.": "ビルド中止: 保存に失敗しました。",
    "No build command defined for {ext}": "{ext} に対応するビルドコマンドが定義されていません。",
    "Invalid build command for '{extension}'.": "'{extension}' のビルドコマンドが無効です。",
    # 検索・置換
    "Search mode enabled. Type query below.": "検索モードです。下に検索語を入力してください。",
    "Search closed.": "検索を閉じました。",
    "Search cleared.": "検索をクリアしました。",
    "No matches.": "一致するものはありません。",
    "No matches to replace.": "置換できる一致がありません。",
    "No active match to replace.": "置換対象の一致が選択されていません。",
    "Match selected. Press Enter again to replace.":
        "一致を選択しました。もう一度 Enter で置換します。",
    "Replaced. No more matches.": "置換しました。これ以上一致はありません。",
    "Replace all cancelled.": "一括置換をキャンセルしました。",
    "Replace timed out; nothing was changed.":
        "置換がタイムアウトしました。何も変更されていません。",
    "Search timed out.": "検索がタイムアウトしました。",
    "Search timed out; no matches found yet.":
        "検索がタイムアウトしました。一致はまだ見つかっていません。",
    "Search results are stale. Search again.":
        "検索結果が古くなっています。検索し直してください。",
    "No search history.": "検索履歴はありません。",
    "Regex Error: {error}": "正規表現エラー: {error}",
    "Replace Error: {error}": "置換エラー: {error}",
    # セッション
    "Session restored.": "セッションを復元しました。",
    "No session to restore": "復元できるセッションはありません",
    "No session to restore.": "復元できるセッションはありません。",
    "Session restore is off (session_restore).":
        "セッション復元は無効です (session_restore)。",
    "Previous session available. Run :restore to reopen it.":
        "前回のセッションがあります。:restore で開けます。",
    # タブ・ミニマップ・スニペット・blame
    "Tab pinned.": "タブをピン留めしました。",
    "Tab unpinned.": "タブのピン留めを解除しました。",
    "Snippet not found: {name}": "スニペットが見つかりません: {name}",
    "Blame: no file.": "blame: ファイルがありません。",
    "Blame: not a git-tracked file.": "blame: git管理下のファイルではありません。",
    "Blame: no output (untracked file?).":
        "blame: 出力がありません (未追跡ファイル?)。",
    # アップデート
    "Upgrading caffee via pip...": "pipでcaffeeを更新しています...",
    "Upgrade already in progress...": "更新はすでに実行中です...",
    "Upgrade via pip is not available in the standalone binary.":
        "スタンドアロンバイナリではpipによる更新はできません。",
    "caffee is already up to date.": "caffeeは最新です。",
    "Upgrade finished. Please restart CAFFEE.":
        "更新が終わりました。CAFFEEを再起動してください。",
    # プラグイン・設定・その他
    "Error loading file: {error}": "ファイル読み込みエラー: {error}",
    "Plugin load error ({filename}): {error}":
        "プラグイン読み込みエラー ({filename}): {error}",
    "Loaded {count} plugins.": "{count} 個のプラグインを読み込みました。",
    "Command error: {error}": "コマンドエラー: {error}",
    "Plugin Error: {error}": "プラグインエラー: {error}",
    "Macro Error: {error}": "マクロエラー: {error}",
    "Clipboard Error: {error}": "クリップボードエラー: {error}",
    "CSV preview opened.": "CSVプレビューを開きました。",
    "CSV preview updated.": "CSVプレビューを更新しました。",
    "No templates defined.": "テンプレートが定義されていません。",
    "Template selection cancelled.": "テンプレート選択をキャンセルしました。",
    "Tetris: terminal too small.": "テトリス: 端末が小さすぎます。",
    # プロンプト
    "Filename: ": "ファイル名: ",
    "Goto line: ": "行番号へ移動: ",
    "Comment symbol: ": "コメント記号: ",
    "Save changes? (y/n/Esc)": "変更を保存しますか？ (y/n/Esc)",
}

# 変数を含むメッセージ用の正規表現パターン
# (パターン, 日本語テンプレート) — グループは {1} {2} ... で参照
STATUS_PATTERNS = [
    (r"Saved (\d+) lines to (.*)\.", "{1} 行を {2} に保存しました。"),
    (r"Autosaved (.*)", "自動保存しました: {1}"),
    (r"Autosave skipped \(changed on disk\): (.*)",
     "自動保存をスキップしました (ディスク上で変更あり): {1}"),
    (r"Opened (.*)", "開きました: {1}"),
    (r"Switched to already open file: (.*)", "開いているファイルに切り替えました: {1}"),
    (r"File is read-only: (.*)", "読み取り専用ファイルです: {1}"),
    (r"Error saving file: (.*)", "ファイル保存エラー: {1}"),
    (r"Backup warning: (.*)", "バックアップ警告: {1}"),
    (r"Error creating file: (.*)", "ファイル作成エラー: {1}"),
    (r"Error loading file: (.*)", "ファイル読み込みエラー: {1}"),
    (r"Plugin load error \((.*)\): (.*)", "プラグイン読み込みエラー ({1}): {2}"),
    (r"Loaded (\d+) plugins\.", "{1} 個のプラグインを読み込みました。"),
    (r"No matches for '(.*)'", "'{1}' に一致するものはありません。"),
    (r"Found (\d+)(\+?) matches\.(.*)", "{1}{2} 件の一致が見つかりました。{3}"),
    (r"Match (\d+)/(\d+)", "一致 {1}/{2}"),
    (r"Buffer changed; matches updated\. (.*)", "バッファが変更されたため一致を更新しました。{1}"),
    (r"Replaced (\d+) occurrences\.", "{1} 件を置換しました。"),
    (r"No changes \((\d+) matches already match (.*)\)",
     "変更なし ({1} 件はすでに {2} と一致しています)"),
    (r"Too many matches \(over (\d+)\) or (.*)",
     "一致が多すぎます ({1} 件超) または {2}"),
    (r"Regex Error: (.*)", "正規表現エラー: {1}"),
    (r"Replace Error: (.*)", "置換エラー: {1}"),
    (r"Regex search (on|off)", "正規表現検索: {1}"),
    (r"Case sensitive (on|off)", "大文字小文字を区別: {1}"),
    (r"Whole word (on|off)", "単語単位: {1}"),
    (r"Minimap (on|off)\.", "ミニマップ: {1}。"),
    (r"Relative line numbers: (.*)", "相対行番号: {1}"),
    (r"Goto (\d+)", "{1} 行目へ移動"),
    (r"Deleted comments from (\d+) lines\.", "{1} 行からコメントを削除しました。"),
    (r"Pasted (\d+) lines from terminal\.", "ターミナルから {1} 行を貼り付けました。"),
    (r"Snippet not found: (.*)", "スニペットが見つかりません: {1}"),
    (r"Unknown command: (.*)", "不明なコマンド: {1}"),
    (r"Unknown setting: '(.*)'", "不明な設定: '{1}'"),
    (r"Invalid value for '(.*)'\.", "'{1}' の値が無効です。"),
    (r"Invalid value for 'session_restore'\. (.*)",
     "'session_restore' の値が無効です。{1}"),
    (r"'(.*)' cannot be set with :set\. Use Settings\.",
     "'{1}' は :set では設定できません。Settingsを使ってください。"),
    (r"Set (.*) = (.*)", "{1} = {2} に設定しました"),
    (r"Current explorer_width: (.*)", "現在の explorer_width: {1}"),
    (r"Current terminal_height: (.*)", "現在の terminal_height: {1}"),
    (r"Explorer width set to (.*)", "エクスプローラーの幅を {1} に設定しました"),
    (r"Terminal height set to (.*)", "ターミナルの高さを {1} に設定しました"),
    (r"Invalid width value\.", "幅の値が無効です。"),
    (r"Invalid height value\.", "高さの値が無効です。"),
    (r"Show Details: (.*)", "詳細表示: {1}"),
    (r"Macro file not found: (.*)", "マクロファイルが見つかりません: {1}"),
    (r"Running macro: (.*)\.\.\.", "マクロを実行中: {1}..."),
    (r"Macro finished: (.*)", "マクロが終了しました: {1}"),
    (r"Macro Error: (.*)", "マクロエラー: {1}"),
    (r"Command error: (.*)", "コマンドエラー: {1}"),
    (r"Plugin Error: (.*)", "プラグインエラー: {1}"),
    (r"Clipboard Error: (.*)", "クリップボードエラー: {1}"),
    (r"Reload Error: (.*)", "再読み込みエラー: {1}"),
    (r"Syntax for '(.*)' registered\.", "'{1}' のシンタックスを登録しました。"),
    (r"Invalid syntax rule for '(.*)'\.", "'{1}' のシンタックスルールが無効です。"),
    (r"Template for '(.*)' registered\.", "'{1}' のテンプレートを登録しました。"),
    (r"Invalid template for '(.*)'\.", "'{1}' のテンプレートが無効です。"),
    (r"Inserted '(.*)' template\.", "'{1}' テンプレートを挿入しました。"),
    (r"Build command for '(.*)' registered\.",
     "'{1}' のビルドコマンドを登録しました。"),
    (r"No build command defined for (.*)",
     "{1} に対応するビルドコマンドが定義されていません。"),
    (r"Invalid build command for '(.*)'\.", "'{1}' のビルドコマンドが無効です。"),
    (r"Applied asset '(.*)' and saved to setting\.json",
     "アセット '{1}' を適用して setting.json に保存しました"),
    (r"Error applying asset: (.*)", "アセット適用エラー: {1}"),
    (r"Thinking \((.*)\)\.\.\.", "考え中 ({1})..."),
    (r"(.*) response received\.", "{1} の応答を受け取りました。"),
    (r"(.*) API Error: (.*)", "{1} APIエラー: {2}"),
    (r"Error: (.*)_api_key not found in \.caffee_setting/ai_api\.json",
     "エラー: .caffee_setting/ai_api.json に {1}_api_key がありません"),
    (r"caffee (.*) is available\. Run :upgrade \(Ctrl\+P\) to update\.",
     "caffee {1} がリリースされています。:upgrade (Ctrl+P) で更新できます。"),
    (r"Updated to caffee (.*)\. Please restart CAFFEE\.",
     "caffee {1} に更新しました。CAFFEEを再起動してください。"),
    (r"Upgrade failed: (.*)", "更新に失敗しました: {1}"),
    # プロンプト類
    (r"Rename '(.*)' to: ", "'{1}' の名前を変更: "),
    (r"Search in (.*)/: ", "{1}/ 内を検索: "),
    (r"(.*) Prompt: ", "{1} プロンプト: "),
    (r"Create \(file or dir/\): ", "作成 (ファイルまたは dir/): "),
    # 確認ダイアログ (set_status 経由で表示される)
    (r"Replace all (\d+) matches\? \(y/n\)", "{1} 件すべて置換しますか？ (y/n)"),
    (r"Overwrite (.*)\? \(y/n\)", "{1} を上書きしますか？ (y/n)"),
    (r"Delete '(.*)'\? \(y/n\)", "'{1}' を削除しますか？ (y/n)"),
    (r"Pinned tab\. Close anyway\? \(y/n\)",
     "ピン留めされたタブです。閉じますか？ (y/n)"),
    (r"Close tab: Save changes\? \(y/n/Esc\)",
     "タブを閉じます: 変更を保存しますか？ (y/n/Esc)"),
    (r"File changed on disk\. Overwrite\? \(y/n\)",
     "ファイルがディスク上で変更されています。上書きしますか？ (y/n)"),
    (r"setting\.json already exists\. Overwrite\? \(y/n\)",
     "setting.json はすでに存在します。上書きしますか？ (y/n)"),
    (r"Reload config to apply changes now\? \(y/n\)",
     "変更を適用するため今すぐ設定を再読み込みしますか？ (y/n)"),
    (r"Enable Nerd Font icons\? \(Requires a Nerd Font installed(.*)\)",
     "Nerd Fontアイコンを有効にしますか？ (Nerd Fontのインストールが必要です{1})"),
    (r"Download and install Hack Nerd Font\? \(y/n\)",
     "Hack Nerd Fontをダウンロードしてインストールしますか？ (y/n)"),
    (r"Creation cancelled\.", "作成をキャンセルしました。"),
]

_ON_OFF = {"on": "オン", "off": "オフ"}


def translate_status_message(msg):
    """ステータスメッセージを日本語に翻訳する。未知のものはそのまま返す。"""
    if not msg:
        return msg
    if msg in STATUS_MESSAGES:
        return STATUS_MESSAGES[msg]
    for pattern, template in STATUS_PATTERNS:
        m = re.fullmatch(pattern, msg)
        if m:
            result = template
            for i, group in enumerate(m.groups(), start=1):
                result = result.replace("{%d}" % i, _ON_OFF.get(group, group or ""))
            return result
    return msg


# メニューのキーバインド表示ラベル (caffee_constants.DEFAULT_KEYBINDINGS)
KEYBINDING_LABELS = {
    "CloseTab": "タブを閉じる",
    "New/Start": "新規/開始",
    "NextTab": "次のタブ",
    "Save": "保存",
    "Cut": "切り取り",
    "Paste": "貼り付け",
    "Search": "検索",
    "Undo": "元に戻す",
    "Redo": "やり直し",
    "Copy": "コピー",
    "Build": "ビルド/実行",
    "Mark": "マーク",
    "All": "全選択",
    "Goto": "行移動",
    "DelLine": "行削除",
    "Comment": "コメント切替",
    "Explorer": "ファイルツリー",
    "Terminal": "ターミナル",
    "LineHome": "行頭へ",
    "LineEnd": "行末へ",
    "Command": "コマンド",
    "Diff": "差分",
    "Template": "テンプレート",
    "RelNum": "相対行番号",
}


def _display_width(text):
    """全角を2として表示幅を数える (caffee_text があればそれを使う)。"""
    try:
        from caffee_text import get_string_display_width
        return get_string_display_width(text)
    except Exception:
        import unicodedata
        return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1
                   for c in text)


def _truncate(text, max_width):
    try:
        from caffee_text import truncate_to_width
        return truncate_to_width(text, max_width)
    except Exception:
        while text and _display_width(text) > max_width:
            text = text[:-1]
        return text


def _version(editor):
    try:
        from caffee_constants import VERSION
        return VERSION
    except Exception:
        return editor.config.get("VERSION", "?.?.?")


# --- スタート画面 (2.12.0 の表示に合わせた日本語版) ---

def plugin_show_start_screen(self, duration_ms=None, interactive=False):
    self.stdscr.clear()
    if hasattr(self, "draw_tab_bar"):
        self.draw_tab_bar()
    logo_attr = curses.color_pair(3) | curses.A_BOLD
    version = _version(self)

    logo = [
        "                                         　    ) (",
        "                                         　   (   ) )",
        "                                         　    ) ( (",
        "                                         　  _______)",
        "   _________    ________________________　.-'-------|",
        "  / ____/   |  / ____/ ____/ ____/ ____/　| CAFFEE  |__",
        f" / /   / /| | / /_  / /_  / __/ / __/   　| v{version}  |__)",
        "/ /___/ ___ |/ __/ / __/ / /___/ /___   　|_________|",
        "\\____/_/  |_/_/   /_/   /_____/_____/   　 `-------'",
    ]
    my = self.height // 2 - 6
    mx = self.width // 2
    start_x_offset = 28

    for i, line in enumerate(logo):
        if my + i < self.height - 2:
            self.safe_addstr(my + i, max(0, mx - start_x_offset),
                             line.rstrip(), logo_attr)

    title = f"CAFFEE Editor v{version}"
    self.safe_addstr(my + len(logo) + 1, max(0, mx - _display_width(title) // 2),
                     title, logo_attr)

    if self.config.get("show_startup_time") and getattr(self, "start_time", None):
        elapsed = time.time() - self.start_time
        startup_msg = f"起動時間: {elapsed:.3f} 秒"
        self.safe_addstr(my + len(logo) + 2,
                         max(0, mx - _display_width(startup_msg) // 2),
                         startup_msg, logo_attr)

    if interactive:
        menu_y = my + len(logo) + 4
        menu_text = "[^F] ファイルツリー [^S] 設定 [^P] プラグイン"
        has_session = False
        if hasattr(self, "_has_restorable_session"):
            try:
                has_session = self._has_restorable_session()
            except Exception:
                has_session = False
        if has_session:
            menu_text += " [^R] セッションを復元"
        menu_text += " [Any Key] 新規バッファ"
        self.safe_addstr(menu_y, max(0, mx - _display_width(menu_text) // 2),
                         menu_text, curses.color_pair(3))
        if getattr(self, "status_message", ""):
            msg = translate_status_message(self.status_message)
            self.safe_addstr(menu_y + 1, max(0, mx - _display_width(msg) // 2),
                             msg, curses.color_pair(3) | curses.A_BOLD)
        recent = []
        try:
            from caffee_features import load_recent_files
            recent = load_recent_files(self._recent_path)[:5]
        except Exception:
            recent = []
        if recent:
            self.safe_addstr(menu_y + 2, max(0, mx - 30), "最近開いたファイル:",
                             curses.color_pair(3) | curses.A_BOLD)
            for i, path in enumerate(recent):
                label = f"[{i + 1}] {path}"
                self.safe_addstr(menu_y + 3 + i, max(0, mx - 30),
                                 _truncate(label, 60), curses.color_pair(3))
    elif not duration_ms:
        message = "任意のキーを押して開始..."
        self.safe_addstr(my + len(logo) + 3,
                         max(0, mx - _display_width(message) // 2),
                         message, curses.A_DIM | curses.color_pair(3))

    self.stdscr.refresh()

    if duration_ms:
        curses.napms(duration_ms)
    elif not interactive:
        self.stdscr.getch()


def init(editor):
    """CAFFEEエディタのUIを日本語化する (CAFFEE Editor 2.12.0 対応)。"""
    # メニューのキーバインドラベルを差し替える。
    # draw_ui は caffee_constants.DEFAULT_KEYBINDINGS の label を読むので、
    # ここを書き換えるだけでメニューが日本語になる (描画の上書き不要)。
    try:
        from caffee_constants import DEFAULT_KEYBINDINGS
        for info in DEFAULT_KEYBINDINGS.values():
            label = info.get("label")
            if label in KEYBINDING_LABELS:
                info["label"] = KEYBINDING_LABELS[label]
    except Exception:
        pass

    # ステータスメッセージの翻訳
    if not getattr(editor, "_japanese_ui_installed", False):
        original_set_status = editor.set_status

        def plugin_set_status(msg, timeout=3):
            original_set_status(translate_status_message(msg), timeout)

        editor.set_status = plugin_set_status

        # 入力プロンプトの翻訳 (コマンド補完等の機能はそのまま)
        if hasattr(editor, "_prompt_for_input"):
            original_prompt = editor._prompt_for_input

            def plugin_prompt(prompt_msg, default_text="", completer=None):
                return original_prompt(translate_status_message(prompt_msg),
                                       default_text=default_text,
                                       completer=completer)

            editor._prompt_for_input = plugin_prompt

        editor.show_start_screen = plugin_show_start_screen.__get__(editor)
        editor._japanese_ui_installed = True

    editor.set_status("日本語UIプラグインをロードしました。", timeout=2)
