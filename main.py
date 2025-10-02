import os
import streamlit as st
import pyodbc
import pymysql
import psycopg2
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from faker import Faker
import google.generativeai as genai
from datetime import datetime

load_dotenv()
fk = Faker()

eng = os.getenv('DB_ENGINE', 'sqlserver').lower()
host = os.getenv('DB_HOST')
port = os.getenv('DB_PORT')
db = os.getenv('DB_NAME')
user = os.getenv('DB_USERNAME')
pwd = os.getenv('DB_PASSWORD')

PORTS = {'sqlserver': 1433, 'mysql': 3306, 'postgresql': 5432}
DIALECTS = {'sqlserver': 'SQL Server (T-SQL)', 'mysql': 'MySQL', 'postgresql': 'PostgreSQL'}
SYNTAX = {
    'sqlserver': 'Use TOP N for limiting results, use square brackets for table/column names',
    'mysql': 'Use LIMIT N for limiting results, use backticks for table/column names',
    'postgresql': 'Use LIMIT N for limiting results, use double quotes for table/column names'
}
INT_TYPES = ['int', 'bigint', 'smallint', 'tinyint', 'integer', 'serial', 'bigserial']
FLOAT_TYPES = ['decimal', 'numeric', 'float', 'real', 'money', 'double', 'double precision']
STR_TYPES = ['varchar', 'nvarchar', 'char', 'nchar', 'text', 'ntext', 'character varying', 'character']
DATE_TYPES = ['datetime', 'datetime2', 'smalldatetime', 'date', 'timestamp', 'timestamp without time zone']
BOOL_TYPES = ['bit', 'boolean', 'bool']
UUID_TYPES = ['uniqueidentifier', 'uuid']
JSON_TYPES = ['json', 'jsonb']

st.set_page_config(page_title="AWS RDS AI Assistant", page_icon="🤖", layout="wide", initial_sidebar_state="expanded")

st.markdown("""<style>
.main-header{font-size:2.5rem;font-weight:bold;color:#FF9900;margin-bottom:1rem}
.section-header{font-size:1.5rem;font-weight:bold;color:#323232;margin-top:2rem;margin-bottom:1rem;border-bottom:2px solid #FF9900;padding-bottom:0.5rem}
.info-box{background-color:#E7F3FF;padding:1rem;border-radius:0.5rem;border-left:4px solid #FF9900;margin-bottom:1rem}
.success-box{background-color:#D4EDDA;padding:1rem;border-radius:0.5rem;border-left:4px solid #28A745;margin-bottom:1rem}
.error-box{background-color:#F8D7DA;padding:1rem;border-radius:0.5rem;border-left:4px solid #DC3545;margin-bottom:1rem}
</style>""", unsafe_allow_html=True)

@st.cache_resource
def get_conn():
    try:
        if eng == 'sqlserver':
            cs = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={host},{port or PORTS[eng]};DATABASE={db};UID={user};PWD={pwd}"
            c = pyodbc.connect(cs)
            c.db_type = 'sqlserver'
            return c
        elif eng == 'mysql':
            c = pymysql.connect(host=host, port=int(port or PORTS[eng]), user=user, password=pwd, database=db, cursorclass=pymysql.cursors.DictCursor)
            c.db_type = 'mysql'
            return c
        elif eng == 'postgresql':
            c = psycopg2.connect(host=host, port=int(port or PORTS[eng]), user=user, password=pwd, database=db)
            c.db_type = 'postgresql'
            return c
        st.error(f"❌ Unsupported database engine: {eng}")
        return None
    except Exception as e:
        st.error(f"❌ Database connection failed: {e}")
        return None

@st.cache_resource
def get_eng():
    try:
        cs = {
            'sqlserver': f"mssql+pyodbc://{user}:{pwd}@{host}:{port or PORTS[eng]}/{db}?driver=ODBC+Driver+17+for+SQL+Server",
            'mysql': f"mysql+pymysql://{user}:{pwd}@{host}:{port or PORTS[eng]}/{db}",
            'postgresql': f"postgresql+psycopg2://{user}:{pwd}@{host}:{port or PORTS[eng]}/{db}"
        }.get(eng)
        return create_engine(cs) if cs else None
    except Exception as e:
        st.error(f"Error creating engine: {e}")
        return None

def get_tbls():
    e = get_eng()
    if not e:
        return []
    try:
        q = {
            'sqlserver': "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE' ORDER BY TABLE_NAME",
            'mysql': "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_TYPE='BASE TABLE' ORDER BY TABLE_NAME",
            'postgresql': "SELECT tablename as TABLE_NAME FROM pg_catalog.pg_tables WHERE schemaname='public' ORDER BY tablename"
        }.get(eng)
        with e.connect() as c:
            return [r[0] for r in c.execute(text(q))]
    except Exception as ex:
        st.error(f"Error fetching tables: {ex}")
        return []

def get_cols(tbl):
    e = get_eng()
    if not e:
        return []
    try:
        q = {
            'sqlserver': f"SELECT COLUMN_NAME,DATA_TYPE,CHARACTER_MAXIMUM_LENGTH,IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='{tbl}' ORDER BY ORDINAL_POSITION",
            'mysql': f"SELECT COLUMN_NAME,DATA_TYPE,CHARACTER_MAXIMUM_LENGTH,IS_NULLABLE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='{tbl}' AND TABLE_SCHEMA=DATABASE() ORDER BY ORDINAL_POSITION",
            'postgresql': f"SELECT column_name,data_type,character_maximum_length,is_nullable FROM information_schema.columns WHERE table_name='{tbl}' AND table_schema='public' ORDER BY ordinal_position"
        }.get(eng)
        with e.connect() as c:
            return [{'name': r[0], 'type': r[1], 'max_len': r[2], 'null': r[3]} for r in c.execute(text(q))]
    except Exception as ex:
        st.error(f"Error fetching columns: {ex}")
        return []

def get_rows(tbl, n=5):
    e = get_eng()
    if not e:
        return pd.DataFrame()
    try:
        q = f"SELECT TOP {n} * FROM [{tbl}]" if eng == 'sqlserver' else f"SELECT * FROM {tbl} LIMIT {n}"
        return pd.read_sql(q, e)
    except Exception as ex:
        st.error(f"Error fetching rows: {ex}")
        return pd.DataFrame()

def exec_q(q):
    e = get_eng()
    if not e:
        return None
    try:
        return pd.read_sql(q, e)
    except Exception as ex:
        st.error(f"Query error: {ex}")
        return None

def exec_nq(q):
    e = get_eng()
    if not e:
        return False
    try:
        with e.connect() as c:
            c.execute(text(q))
            c.commit()
        return True
    except Exception as ex:
        st.error(f"Execution error: {ex}")
        return False

def gen_val(col):
    t = col['type'].lower()
    if t in INT_TYPES:
        return fk.random_int(1, 10000)
    if t in FLOAT_TYPES:
        return round(fk.random.uniform(1.0, 10000.0), 2)
    if t in STR_TYPES:
        ml = col['max_len'] or 50
        return fk.text(max_nb_chars=min(ml, 200)) if ml > 100 else fk.sentence(nb_words=6) if ml > 50 else fk.word()[:ml]
    if t in DATE_TYPES:
        return fk.date_time_between(start_date='-1y', end_date='now')
    if t in BOOL_TYPES:
        return fk.boolean()
    if t in UUID_TYPES:
        return str(fk.uuid4())
    if t in JSON_TYPES:
        return '{"key":"value"}'
    return fk.word()

def gen_data(tbl, n):
    cols = get_cols(tbl)
    if not cols:
        return []
    skip = ['id', 'identity', 'serial', 'auto_increment']
    ins_cols = [c for c in cols if not any(k in c['name'].lower() for k in skip) or c['null'] == 'YES'] or cols
    return [{c['name']: gen_val(c) for c in ins_cols} for _ in range(n)]

def ins_data(tbl, data):
    if not data:
        return False
    e = get_eng()
    if not e:
        return False
    try:
        pd.DataFrame(data).to_sql(tbl, e, if_exists='append', index=False)
        return True
    except Exception as ex:
        st.error(f"Insert error: {ex}")
        return False

def init_ai():
    key = os.getenv('GEMINI_API_KEY')
    if not key:
        st.error("❌ Gemini API key not found")
        return None
    try:
        genai.configure(api_key=key)
        return genai.GenerativeModel('gemini-pro')
    except Exception as ex:
        st.error(f"Error initializing AI: {ex}")
        return None

def get_schema():
    tbls = get_tbls()
    s = f"Database Schema (AWS RDS {eng.upper()}):\n\n"
    for t in tbls:
        s += f"Table: {t}\n"
        for c in get_cols(t):
            s += f"  - {c['name']} ({c['type']})\n"
        s += "\n"
    return s

def ask_ai(q, inc_schema=True, inc_samples=True):
    m = init_ai()
    if not m:
        return None, None
    try:
        p = f"You are a SQL expert. Generate SQL queries for {DIALECTS.get(eng, eng)} based on natural language.\n\n"
        if inc_schema:
            p += get_schema() + "\n"
        if inc_samples:
            tbls = get_tbls()
            if tbls:
                sd = get_rows(tbls[0], 3)
                if not sd.empty:
                    p += f"\nSample data from {tbls[0]}:\n{sd.to_string()}\n\n"
        p += f"Instructions:\n- Generate valid SQL for {DIALECTS.get(eng, eng)}\n- {SYNTAX.get(eng, '')}\n- Return ONLY SQL without explanation\n- No markdown formatting\n- Safe read-only unless asked to modify\n\nUser Question: {q}\n\nSQL Query:\n"
        r = m.generate_content(p)
        sq = r.text.strip().replace('```sql', '').replace('```', '').strip()
        return sq, p
    except Exception as ex:
        st.error(f"AI error: {ex}")
        return None, None

def main():
    st.markdown('<div class="main-header">🤖 AWS RDS AI Assistant</div>', unsafe_allow_html=True)
    st.markdown(f"**Generate dummy data, explore tables, and query your {eng.upper()} database using natural language!**")
    
    if not get_conn():
        st.markdown('<div class="error-box">⚠️ Unable to connect. Check .env configuration.</div>', unsafe_allow_html=True)
        st.stop()
    
    st.markdown(f'<div class="success-box">✅ Connected to AWS RDS ({eng.upper()}) at {host}</div>', unsafe_allow_html=True)
    st.sidebar.title("⚙️ Configuration")
    st.sidebar.info(f"**Engine:** {eng.upper()}\n**Host:** {host}\n**Database:** {db}")
    
    tbls = get_tbls()
    sel = st.sidebar.selectbox("Select Table", tbls) if tbls else None
    
    if not tbls:
        st.sidebar.warning("No tables found")
    elif sel:
        st.sidebar.subheader(f"📊 {sel} Schema")
        for c in get_cols(sel):
            st.sidebar.text(f"• {c['name']} ({c['type']})")
    
    t1, t2, t3, t4 = st.tabs(["🎲 Dummy Data", "📋 Table Viewer", "🤖 AI SQL", "⚡ SQL Tester"])
    
    with t1:
        st.markdown('<div class="section-header">🎲 Generate Dummy Data</div>', unsafe_allow_html=True)
        if sel:
            st.info(f"Generating for: **{sel}**")
            nr = st.number_input("Rows to generate", 1, 10000, 10, 1)
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🎲 Generate", type="primary", use_container_width=True):
                    with st.spinner("Generating..."):
                        d = gen_data(sel, nr)
                        if d:
                            st.session_state.gen_data = d
                            st.session_state.tgt_tbl = sel
                            st.success(f"✅ Generated {len(d)} rows!")
                            st.dataframe(pd.DataFrame(d), use_container_width=True)
                        else:
                            st.error("Failed to generate data")
            with c2:
                if st.button("💾 Insert", type="secondary", use_container_width=True):
                    if 'gen_data' in st.session_state and st.session_state.tgt_tbl == sel:
                        with st.spinner("Inserting..."):
                            if ins_data(sel, st.session_state.gen_data):
                                st.success(f"✅ Inserted {len(st.session_state.gen_data)} rows!")
                                del st.session_state.gen_data, st.session_state.tgt_tbl
                            else:
                                st.error("Insert failed")
                    else:
                        st.warning("Generate data first")
        else:
            st.warning("Select a table from sidebar")
    
    with t2:
        st.markdown('<div class="section-header">📋 Table Viewer</div>', unsafe_allow_html=True)
        if sel:
            st.info(f"Viewing: **{sel}**")
            nrd = st.slider("Rows to display", 5, 1000, 50, 5)
            if st.button("🔄 Load", type="primary"):
                with st.spinner("Loading..."):
                    df = get_rows(sel, nrd)
                    if not df.empty:
                        st.success(f"✅ Loaded {len(df)} rows")
                        st.dataframe(df, use_container_width=True)
                        st.subheader("📊 Statistics")
                        st.write(df.describe())
                    else:
                        st.warning("No data found")
        else:
            st.warning("Select a table from sidebar")
    
    with t3:
        st.markdown('<div class="section-header">🤖 AI SQL Generator</div>', unsafe_allow_html=True)
        st.markdown(f"Ask questions in natural language for **{eng.upper()}**!\n\n**Examples:**\n- Show all records from customers\n- Total revenue by category\n- Top 10 customers by orders")
        uq = st.text_area("Your question:", height=100, placeholder="e.g., Top 5 products by sales...")
        c1, c2 = st.columns([1, 4])
        with c1:
            isch = st.checkbox("Include Schema", True)
            issm = st.checkbox("Include Samples", True)
        if st.button("🚀 Generate SQL", type="primary", use_container_width=True):
            if uq:
                with st.spinner("Generating..."):
                    sq, pu = ask_ai(uq, isch, issm)
                    if sq:
                        st.success("✅ SQL Generated!")
                        st.subheader("Generated SQL:")
                        st.code(sq, language="sql")
                        if st.button("▶️ Execute"):
                            with st.spinner("Executing..."):
                                rdf = exec_q(sq)
                                if rdf is not None:
                                    st.success(f"✅ Success! ({len(rdf)} rows)")
                                    st.dataframe(rdf, use_container_width=True)
                        with st.expander("🔍 View Prompt"):
                            st.text(pu)
                    else:
                        st.error("Failed to generate SQL")
            else:
                st.warning("Enter a question")
    
    with t4:
        st.markdown('<div class="section-header">⚡ SQL Tester</div>', unsafe_allow_html=True)
        st.info(f"Run custom SQL on **{eng.upper()}**")
        sq = st.text_area("SQL Query:", height=200, placeholder="SELECT * FROM table...")
        qt = st.radio("Type:", ["SELECT (Returns Data)", "INSERT/UPDATE/DELETE (Modifies Data)"], horizontal=True)
        if st.button("▶️ Execute", type="primary", use_container_width=True):
            if sq:
                with st.spinner("Executing..."):
                    if qt.startswith("SELECT"):
                        rdf = exec_q(sq)
                        if rdf is not None:
                            st.success(f"✅ Success! ({len(rdf)} rows)")
                            st.dataframe(rdf, use_container_width=True)
                            st.download_button("📥 Download CSV", rdf.to_csv(index=False), f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", "text/csv")
                    else:
                        if exec_nq(sq):
                            st.success("✅ Query executed!")
            else:
                st.warning("Enter a query")
    
    st.markdown(f"---\n<div style='text-align:center;color:#666;padding:1rem'><p>🤖 AWS RDS AI Assistant ({eng.upper()}) | Streamlit & Gemini</p></div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
