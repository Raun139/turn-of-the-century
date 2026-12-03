Millennium Age 工業・工学研究のジェネレーター

data.py の定義を書き換えて、次のコマンドで再生成する（Python 3）。
  python3 gen.py "<modフォルダ>" "<HOI4のインストール先>" "<出力先フォルダ>"

出力したファイルを mod フォルダにコピーする。ゲームはこのフォルダを読み込まない。
研究画面（interface/countrytechtreeview.gui）は tools/military_gen/gui_gen.py が作ったものを読んで
工業・工学フォルダだけを差し替える。軍事の研究画面を作り直したら、こちらも実行し直す。
