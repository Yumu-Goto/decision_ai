from flask import Flask, request, render_template, jsonify
import pandas as pd
from sklearn.linear_model import ElasticNet
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import os
import re
import openai

# APIキーは環境変数に入れておく
openai.api_key = os.environ.get("OPENAI_API_KEY")

# 日本語フォント設定
jp_font_path = os.path.join("fonts", "msgothic.ttc")
if os.path.exists(jp_font_path):
    jp_font_prop = font_manager.FontProperties(fname=jp_font_path)
    plt.rcParams['font.family'] = jp_font_prop.get_name()
else:
    plt.rcParams['font.family'] = 'sans-serif'
    print("⚠ フォント msgothic.ttc が fonts/ フォルダにありません")

app = Flask(__name__)

def clean_columns(df):
    df = df.copy()
    df.columns = [re.sub(r"[\n\s　]+", "_", str(c)).strip("_") for c in df.columns]
    return df

def auto_select_target(df):
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    target_candidates = [c for c in numeric_cols if "売上" in c or "売上高" in c]
    if target_candidates:
        return target_candidates[0]
    return numeric_cols[-1] if numeric_cols else None

def generate_ai_advice(messages):
    try:
        # 新しい書き方
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=messages,
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"⚠ AIとの通信でエラー: {e}"

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    table = None
    graph_path = None
    advice = None
    columns = []
    has_missing = False
    ai_messages = []

    if request.method == "POST":
        if "file" in request.files:
            file = request.files["file"]
            for enc in ["utf-8", "cp932", "utf-8-sig"]:
                try:
                    df = pd.read_csv(file, encoding=enc)
                    break
                except:
                    continue

            df_numeric = df.select_dtypes(include="number").copy()
            has_missing = df_numeric.isnull().any().any()
            if has_missing:
                df_numeric = df_numeric.fillna(df_numeric.mean(numeric_only=True))

            df_numeric.to_csv("uploaded.csv", index=False)
            columns = df_numeric.columns.tolist()
            table = df_numeric.head().to_html()

            target = auto_select_target(df_numeric)
            if not target:
                advice = "数値列がありません。CSVを確認してください。"
                return render_template("index.html", table=table, advice=advice)

            X = df_numeric.drop(columns=[target])
            y = df_numeric[target]

            model = Pipeline([
                ("scaler", StandardScaler()),
                ("enet", ElasticNet(alpha=0.1, l1_ratio=0.7))
            ])
            model.fit(X, y)
            score = model.score(X, y)
            coefs = model.named_steps["enet"].coef_

            coef_dict = dict(zip(X.columns, coefs))
            important = {k: round(v, 3) for k,v in coef_dict.items() if abs(v) > 0.01}

            result = {
                "r2": round(score,3),
                "target": target,
                "kpi_equation": important
            }

            if important:
                plt.figure(figsize=(8,5))
                plt.bar(important.keys(), important.values(), color='skyblue')
                plt.ylabel("係数")
                plt.title(f"{target} に効くKPI")
                os.makedirs("static", exist_ok=True)
                graph_path = "static/kpi_graph.png"
                plt.savefig(graph_path)
                plt.close()

            # ChatGPT API用メッセージ
            ai_messages.append({"role": "system", "content": "あなたはデータ分析アシスタントです。"})
            summary = "・".join([f"{k} : {v}" for k,v in important.items()])
            ai_messages.append({"role": "user", "content": f"分析結果です！ {summary}"})
            advice = generate_ai_advice(ai_messages)

    return render_template(
        "index.html",
        result=result,
        table=table,
        columns=columns,
        has_missing=has_missing,
        graph_path=graph_path,
        advice=advice
    )

@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    question = data.get("question")
    history = data.get("history", [])

    messages = [{"role":"system","content":"あなたはデータ分析アシスタントです。"}] + history
    messages.append({"role":"user","content": question})

    answer = generate_ai_advice(messages)

    new_history = history + [{"role":"user","content": question},{"role":"assistant","content": answer}]
    return jsonify({"answer": answer, "history": new_history})

if __name__ == "__main__":
    app.run(debug=True)
