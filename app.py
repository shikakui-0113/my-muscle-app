import streamlit as st
import pandas as pd
import os
from datetime import date

# ページ設定（ブラウザのタイトルなどを設定）
st.set_page_config(page_title="My Fitness Log", layout="wide")

st.title('💪 筋トレ & 🥗 栄養管理 ダッシュボード')

# --- データの読み込み・保存関数 ---
def load_data(filename, columns):
    if os.path.exists(filename):
        return pd.read_csv(filename)
    else:
        return pd.DataFrame(columns=columns)

def save_data(df, filename):
    df.to_csv(filename, index=False)

# --- メイン処理 ---

# タブを作る（これで画面を切り替えられます）
tab1, tab2 = st.tabs(["🏋️‍♂️ 筋トレ記録", "🥦 食事・栄養管理"])

# ==========================================
# タブ1：筋トレ記録
# ==========================================
with tab1:
    st.header("トレーニングログ")
    
    # データの準備
    TRAIN_FILE = 'training_log.csv'
    df_train = load_data(TRAIN_FILE, ['日付', '種目', '重量(kg)', '回数', 'セット数', 'ボリューム', 'メモ'])

    # 入力エリア（2列に分ける）
    col1, col2 = st.columns(2)
    
    with col1:
        t_date = st.date_input('日付', date.today(), key='t_date')
        t_menu = st.selectbox('種目', ['ベンチプレス', 'スクワット', 'デッドリフト', 'ショルダープレス', '懸垂', '腹筋'], key='t_menu')
    
    with col2:
        t_weight = st.number_input('重量 (kg)', min_value=0.0, step=1.0, key='t_weight')
        t_rep = st.number_input('回数 (reps)', min_value=0, step=1, key='t_rep')
        t_set = st.number_input('セット数', min_value=1, step=1, key='t_set')

    # 自動計算：ボリューム（重量×回数×セット数）
    t_volume = t_weight * t_rep * t_set
    t_note = st.text_input('メモ', key='t_note')

    if st.button('筋トレを記録する'):
        new_record = pd.DataFrame({
            '日付': [t_date],
            '種目': [t_menu],
            '重量(kg)': [t_weight],
            '回数': [t_rep],
            'セット数': [t_set],
            'ボリューム': [t_volume],
            'メモ': [t_note]
        })
        df_train = pd.concat([df_train, new_record], ignore_index=True)
        save_data(df_train, TRAIN_FILE)
        st.success(f'{t_menu} を記録しました！ (ボリューム: {t_volume} kg)')

    # --- 分析グラフエリア ---
    st.divider() # 区切り線
    st.subheader(f"📈 {t_menu} の重量推移")
    
    if not df_train.empty:
        # 選ばれている種目だけのデータを取り出す
        chart_data = df_train[df_train['種目'] == t_menu]
        # 日付と重量でグラフを描く
        st.line_chart(chart_data, x='日付', y='重量(kg)')
        
        # 履歴テーブルを表示
        with st.expander("全履歴を見る"):
            st.dataframe(df_train)

# ==========================================
# タブ2：食事・栄養管理
# ==========================================
with tab2:
    st.header("栄養管理ログ")
    
    # データの準備
    FOOD_FILE = 'food_log.csv'
    df_food = load_data(FOOD_FILE, ['日付', '食事名', 'カロリー(kcal)', 'タンパク質(g)'])

    # 入力エリア
    f_date = st.date_input('日付', date.today(), key='f_date')
    f_name = st.text_input('食べたもの（例：鶏むね肉 100g）')
    
    col3, col4 = st.columns(2)
    with col3:
        f_cal = st.number_input('カロリー (kcal)', min_value=0, step=10, key='f_cal')
    with col4:
        f_protein = st.number_input('タンパク質 (g)', min_value=0.0, step=0.1, key='f_protein')

    if st.button('食事を記録する'):
        new_food = pd.DataFrame({
            '日付': [f_date],
            '食事名': [f_name],
            'カロリー(kcal)': [f_cal],
            'タンパク質(g)': [f_protein]
        })
        df_food = pd.concat([df_food, new_food], ignore_index=True)
        save_data(df_food, FOOD_FILE)
        st.success('食事を記録しました！')

    # --- 分析グラフエリア ---
    st.divider()
    st.subheader("📊 日ごとの栄養摂取量")
    
    if not df_food.empty:
        # 日付ごとの合計を計算する魔法のコード
        daily_sum = df_food.groupby('日付')[['カロリー(kcal)', 'タンパク質(g)']].sum().reset_index()
        
        st.write("カロリー推移")
        st.bar_chart(daily_sum, x='日付', y='カロリー(kcal)')
        
        st.write("タンパク質推移")
        st.bar_chart(daily_sum, x='日付', y='タンパク質(g)')

        with st.expander("食事履歴を見る"):
            st.dataframe(df_food)