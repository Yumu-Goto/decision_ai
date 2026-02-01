# CSVチャット分析AI

このプロジェクトは、CSVデータをアップロードすると自動で売上分析を行い、チャット形式で分析結果を返すWebアプリです。  
Flask + HTML + JavaScript (AJAX) を用いて構築しています。

## 主な機能
- CSVファイルのアップロードとプレビュー
- 売上に効くKPIをElasticNetで分析
- 棒グラフで視覚的に係数を表示
- ChatGPT風のチャット画面で分析結果を確認
- 将来的にはOpenAI APIを組み込んだ質問応答機能も可能

## 技術スタック
- Python 3 / Flask
- Pandas / scikit-learn
- HTML / CSS / JavaScript
- Matplotlib

## 使用方法
1. リポジトリをクローン
2. 仮想環境を作成・有効化
3. `pip install -r requirements.txt` で依存パッケージをインストール
4. `python app.py` でローカルサーバ起動
5. ブラウザで `http://127.0.0.1:5000` にアクセス

## 注意
- CSVファイルは数値列を含む必要があります
- APIキーを使用する場合は環境変数 `OPENAI_API_KEY` に設定
- アップロード済みCSVは `.gitignore` に入れているため公開リポジトリには含まれません

---

就活用にはこのURLをポートフォリオに載せて、  
「データ分析＋Webアプリ開発の経験がある」ことをアピールできます。
