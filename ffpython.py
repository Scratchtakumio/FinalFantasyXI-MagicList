import argparse
import json
import os
import shlex
import sys
import tkinter as tk
from tkinter import messagebox

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
LIST_DIR = os.path.join(DATA_DIR, "list")

def get_file_path(job, list_name):
    os.makedirs(LIST_DIR, exist_ok=True)
    return os.path.join(LIST_DIR, f"{job}_{list_name}.json")

def read_list(job, list_name):
    path = get_file_path(job, list_name)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"[{'青魔道士' if job == 'bluemage' else 'からくり士'} - {list_name}]")
        for item in data:
            print(f"- {item}")
    else:
        print(f"指定されたリストが見つかりません: {list_name}")

def show_all_lists(job):
    os.makedirs(LIST_DIR, exist_ok=True)
    files = [f for f in os.listdir(LIST_DIR) if f.startswith(f"{job}_") and f.endswith(".json")]
    print(f"[{'青魔道士' if job == 'bluemage' else 'からくり士'} の保存されたリスト一覧]")
    if not files:
        print("保存されたリストはありません。")
    else:
        for f in files:
            # f"{job}_{list_name}.json" から list_name を抽出
            list_name = f[len(job)+1:-5]
            print(f"- {list_name}")

class ListCreatorApp:
    def __init__(self, master, job):
        self.master = master
        self.job = job
        self.master.title(f"{'青魔道士' if job == 'bluemage' else 'からくり士'} セット作成")
        self.master.geometry("400x400")
        
        # 忠告ラベルを追加
        tk.Label(master, text="リスト名 (アルファベットのみ):", fg="red").pack(pady=(10, 0))
        self.name_entry = tk.Entry(master, width=30)
        self.name_entry.pack(pady=5)
        
        tk.Label(master, text="セット内容 (1行につき1項目):").pack(pady=(10, 0))
        self.items_text = tk.Text(master, height=12, width=45)
        self.items_text.pack(pady=5)
        
        tk.Button(master, text="保存", command=self.save_list, width=15).pack(pady=10)

    def save_list(self):
        list_name = self.name_entry.get().strip()
        items_raw = self.items_text.get("1.0", tk.END).strip()
        
        if not list_name:
            messagebox.showerror("エラー", "リスト名を入力してください。")
            return
            
        if not list_name.isalpha():
            messagebox.showerror("エラー", "リスト名はアルファベットのみで入力してください。")
            return
            
        items = [item.strip() for item in items_raw.split('\n') if item.strip()]
        
        path = get_file_path(self.job, list_name)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(items, f, ensure_ascii=False, indent=4)
            
        messagebox.showinfo("成功", f"リスト '{list_name}' を保存しました。")
        self.master.destroy()

def create_list_gui(job):
    root = tk.Tk()
    app = ListCreatorApp(root, job)
    root.mainloop()

# --- ここから引数処理と対話モード用の追加機能 ---

class InteractiveParser(argparse.ArgumentParser):
    def error(self, message):
        # 対話モード中に入力ミスでプログラム全体が落ちるのを防ぎます
        raise ValueError(message)

def execute_args(args):
    """パースされた引数を元に実際の処理を実行する関数"""
    if args.bluemage:
        if args.load == '__SHOW_ALL__':
            show_all_lists('bluemage')
        elif args.load:
            read_list('bluemage', args.load)
        else:
            create_list_gui('bluemage')
    elif args.puppetmaster:
        if args.load == '__SHOW_ALL__':
            show_all_lists('puppetmaster')
        elif args.load:
            read_list('puppetmaster', args.load)
        else:
            create_list_gui('puppetmaster')

def get_parser(interactive=False):
    """パーサーを生成します。interactive=Trueの時はエラーで終了しません。"""
    parser_class = InteractiveParser if interactive else argparse.ArgumentParser
    parser = parser_class(description="FF11 青魔・からくりセット管理スクリプト")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('-b', '--bluemage', action='store_true', help="青魔モードを選択します。")
    group.add_argument('-k', '--puppetmaster', action='store_true', help="からくりモードを選択します。")
    parser.add_argument('-l', '--load', nargs='?', const='__SHOW_ALL__', type=str, metavar='LIST_NAME', help="読み込むリスト名を指定します。リスト名を指定しない場合は一覧を表示します。引数自体がない場合はGUIで新規作成が起動します。")
    return parser

def run_interactive():
    print("==================================================")
    print("対話モードを開始します。（終了するには 'exit' または 'quit'）")
    print(" 例:")
    print("   -b -l      : 青魔道士のリスト一覧を表示")
    print("   -k -l name : からくり士の 'name' リストを読み込み")
    print("   -b         : 青魔道士の新規セット作成GUIを起動")
    print("==================================================")
    
    parser = get_parser(interactive=True)
    
    while True:
        try:
            cmd_input = input("\nffpython> ").strip()
            if cmd_input.lower() in ('exit', 'quit'):
                print("終了します。")
                break
            if not cmd_input:
                continue
            
            # 入力された文字列をコマンドライン引数のようにリスト化
            args_list = shlex.split(cmd_input)
            
            try:
                args = parser.parse_args(args_list)
                execute_args(args)
            except ValueError as e:
                print(f"入力エラー: {e}")
                print("例: -b -l (青魔のリスト一覧表示)")
            except SystemExit:
                # -h や --help が入力されたときにプログラムが終了しないようにキャッチする
                pass
                
        except EOFError:
            break
        except KeyboardInterrupt:
            print("\n終了します。")
            break

def main():
    if len(sys.argv) > 1:
        # コマンドライン引数が何かしらある場合は1回だけ実行（従来の挙動）
        parser = get_parser(interactive=False)
        args = parser.parse_args()
        execute_args(args)
    else:
        # 引数が何もないときに対話モードへ突入
        run_interactive()

if __name__ == '__main__':
    main()
