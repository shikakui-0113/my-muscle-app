import streamlit as st
import pandas as pd
from datetime import date
import gspread
from google.oauth2.service_account import Credentials

# --- 設定エリア（ここだけ自分のIDに変えてください！） ---
SPREADSHEET_ID = '1KFToyVvWPT9SsWCXsuGmvWzxjjTZ0HBea6GFBIIeI88'
# -------------------------------------------------------

st.set_page_config(page_title="My Fitness Log", layout="wide")
st.title('💪 筋トレ & 🥗 栄養管理 (Cloud保存版)')

# --- Google Sheets 接続設定 ---
scope = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']

@st.cache_resource
def get_gspread_client():
    # StreamlitのSecretsから認証情報を取得
    credentials = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=scope
    )
    return gspread.authorize(credentials)

# --- データ読み書き関数 ---
def load_data_from_sheet(sheet_name, columns):
    client = get_gspread_client()
    sh = client.open_by_key(SPREADSHEET_ID)
    
    try:
        worksheet = sh.worksheet(sheet_name)
    except:
        # シートがない場合は作成してヘッダーを入れる
        worksheet = sh.add_worksheet(title=sheet_name, rows=100, cols=20)
        worksheet.append_row(columns)
        return pd.DataFrame(columns=columns)
    
    # 全データを取得
    data = worksheet.get_all_values()
    if not data:
        # 空っぽの場合
        return pd.DataFrame(columns=columns)
    
    # 1行目をヘッダーとして扱う
    header = data[0]
    rows = data[1:]
    
    # カラム数が合わない場合の調整（念のため）
    if len(header) != len(columns):
         # 強制的に指定カラムで作成（初期化時など）
         return pd.DataFrame(rows, columns=columns)

    return pd.DataFrame(rows, columns=header)

def add_row_to_sheet(sheet_name, row_data):
    client = get_gspread_client()
    sh = client.open_by_key(SPREADSHEET_ID)
    worksheet = sh.worksheet(sheet_name)
    worksheet.append_row(row_data)

# --- メイン処理 ---
tab1, tab2 = st.tabs(["🏋️‍♂️ 筋トレ記録", "🥦 食事・栄養管理"])

# ==========================================
# タブ1：筋トレ記録
# ==========================================
with tab1:
    st.header("トレーニングログ")
    COLUMNS_TRAIN = ['日付', '種目', '重量(kg)', '回数', 'セット数', 'ボリューム', 'メモ']
    
    # データ読み込み
    df_train = load_data_from_sheet('Training', COLUMNS_TRAIN)
    
    # 型変換（文字列として読み込まれるため、数値に直す）
    if not df_train.empty:
        df_train['重量(kg)'] = pd.to_numeric(df_train['重量(kg)'], errors='coerce')
        df_train['ボリューム'] = pd.to_numeric(df_train['ボリューム'], errors='coerce')

    # 入力フォーム
    col1, col2 = st.columns(2)
    with col1:
        t_date = st.date_input('日付', date.today(), key='t_date')
        t_menu = st.selectbox('種目', ['ベンチプレス', 'スクワット', 'デッドリフト', 'ショルダープレス', '懸垂', '腹筋'], key='t_menu')
    with col2:
        t_weight = st.number_input('重量 (kg)', min_value=0.0, step=1.0, key='t_weight')
        t_rep = st.number_input('回数 (reps)', min_value=0, step=1, key='t_rep')
        t_set = st.number_input('セット数', min_value=1, step=1, key='t_set')

    t_volume = t_weight * t_rep * t_set
    t_note = st.text_input('メモ', key='t_note')

    if st.button('筋トレを記録する'):
        # 文字列に変換して保存（日付などを扱いやすくするため）
        row = [str(t_date), t_menu, t_weight, t_rep, t_set, t_volume, t_note]
        add_row_to_sheet('Training', row)
        st.success(f'{t_menu} をスプレッドシートに保存しました！')
        st.rerun() # 画面更新

    # グラフ表示
    st.divider()
    st.subheader(f"📈 {t_menu} の重量推移")
    if not df_train.empty:
        chart_data = df_train[df_train['種目'] == t_menu]
        if not chart_data.empty:
            st.line_chart(chart_data, x='日付', y='重量(kg)')
        with st.expander("全履歴を見る"):
            st.dataframe(df_train)

# ==========================================
# タブ2：食事・栄養管理
# ==========================================
with tab2:
    st.header("栄養管理ログ")
    COLUMNS_FOOD = ['日付', '食事名', 'カロリー(kcal)', 'タンパク質(g)']
    
    df_food = load_data_from_sheet('Food', COLUMNS_FOOD)
    
    if not df_food.empty:
        df_food['カロリー(kcal)'] = pd.to_numeric(df_food['カロリー(kcal)'], errors='coerce')
        df_food['タンパク質(g)'] = pd.to_numeric(df_food['タンパク質(g)'], errors='coerce')

    f_date = st.date_input('日付', date.today(), key='f_date')
    f_name = st.text_input('食べたもの')
    col3, col4 = st.columns(2)
    with col3:
        f_cal = st.number_input('カロリー (kcal)', min_value=0, step=10, key='f_cal')
    with col4:
        f_protein = st.number_input('タンパク質 (g)', min_value=0.0, step=0.1, key='f_protein')

    if st.button('食事を記録する'):
        row = [str(f_date), f_name, f_cal, f_protein]
        add_row_to_sheet('Food', row)
        st.success('食事をスプレッドシートに保存しました！')
        st.rerun()

    st.divider()
    st.subheader("📊 日ごとの栄養摂取量")
    if not df_food.empty:
        daily_sum = df_food.groupby('日付')[['カロリー(kcal)', 'タンパク質(g)']].sum().reset_index()
        st.write("カロリー推移")
        st.bar_chart(daily_sum, x='日付', y='カロリー(kcal)')
        st.write("タンパク質推移")
        st.bar_chart(daily_sum, x='日付', y='タンパク質(g)')