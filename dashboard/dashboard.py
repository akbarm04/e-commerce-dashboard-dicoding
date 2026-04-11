import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import os

st.set_page_config(page_title="E-Commerce Dashboard", page_icon="🛒", layout="wide")

base_dir = os.path.dirname(os.path.abspath(__file__))
main_data_path = os.path.join(base_dir, "main_data.csv")
products_path = os.path.join(base_dir, "../data/products_dataset.csv")
translation_path = os.path.join(base_dir, "../data/product_category_name_translation.csv")

@st.cache_data
def load_data():
    all_df = pd.read_csv(main_data_path)
    
    all_df["order_purchase_timestamp"] = pd.to_datetime(all_df["order_purchase_timestamp"])
    
    
    products_df = pd.read_csv(products_path)
    trans_df = pd.read_csv(translation_path)
    
    return all_df, products_df, trans_df

all_df, products_df, trans_df = load_data()

with st.sidebar:
    st.title("🛒 Akbar's E-Commerce")
    st.image("https://github.com/dicodingacademy/assets/raw/main/logo.png")
    
    
    min_date = all_df["order_purchase_timestamp"].min().date()
    max_date = all_df["order_purchase_timestamp"].max().date()
    
    # Filter rentang waktu 
    try:
        start_date, end_date = st.date_input(
            label='Rentang Waktu Transaksi',
            value=[min_date, max_date],
            min_value=min_date,
            max_value=max_date
        )
    except ValueError:
        st.error("⚠️ Mohon pilih rentang waktu yang lengkap (Tanggal Awal dan Tanggal Akhir) pada kalender untuk menampilkan data.")
        st.stop()

# --- FILTER DATA UTAMA BERDASARKAN SIDEBAR ---
main_df = all_df[(all_df["order_purchase_timestamp"].dt.date >= start_date) & 
                 (all_df["order_purchase_timestamp"].dt.date <= end_date)]

# --- HEADER DASHBOARD ---
st.title("E-Commerce Public Data Dashboard 📊")
st.markdown("Dashboard ini menampilkan metrik performa penjualan, demografi pelanggan, dan segmentasi RFM.")

st.markdown("---")

# --- BAGIAN 1: PERFORMA PENJUALAN ---
st.subheader("1. Kategori Produk Paling Laris dan Paling Sepi")

# Proses data produk
product_sales_df = pd.merge(main_df, products_df, on="product_id", how="left")
product_sales_eng_df = pd.merge(product_sales_df, trans_df, on="product_category_name", how="inner")
category_sales = product_sales_eng_df.groupby("product_category_name_english").size().reset_index(name="total_sold").sort_values(by="total_sold", ascending=False)

fig, ax = plt.subplots(nrows=1, ncols=2, figsize=(24, 6))
colors = ["#72BCD4", "#D3D3D3", "#D3D3D3", "#D3D3D3", "#D3D3D3"]

# Top 5
sns.barplot(x="total_sold", y="product_category_name_english", data=category_sales.head(5), palette=colors, hue="product_category_name_english", legend=False, ax=ax[0])
ax[0].set_ylabel(None)
ax[0].set_xlabel(None)
ax[0].set_title("5 Kategori Produk Paling Laris", loc="center", fontsize=15)
ax[0].tick_params(axis='y', labelsize=12)

# Bottom 5
sns.barplot(x="total_sold", y="product_category_name_english", data=category_sales.sort_values(by="total_sold", ascending=True).head(5), palette=colors, hue="product_category_name_english", legend=False, ax=ax[1])
ax[1].set_ylabel(None)
ax[1].set_xlabel(None)
ax[1].invert_xaxis()
ax[1].yaxis.set_label_position("right")
ax[1].yaxis.tick_right()
ax[1].set_title("5 Kategori Produk Paling Sedikit Terjual", loc="center", fontsize=15)
ax[1].tick_params(axis='y', labelsize=12)

st.pyplot(fig)

st.markdown("---")

# --- BAGIAN 2: GEOSPATIAL / DEMOGRAFI ---
st.subheader("2. Demografi Pelanggan Berdasarkan Negara Bagian (Geospatial)")

bystate_df = main_df.groupby("customer_state").customer_id.nunique().reset_index()
bystate_df = bystate_df.rename(columns={"customer_id": "customer_count"}).sort_values(by="customer_count", ascending=False)

fig, ax = plt.subplots(figsize=(10, 5))
colors_state = ["#72BCD4"] + ["#D3D3D3"] * 9

sns.barplot(
    x="customer_count", 
    y="customer_state",
    data=bystate_df.head(10),
    palette=colors_state,
    hue="customer_state",
    legend=False,
    ax=ax
)
ax.set_title("Jumlah Pelanggan Terbanyak Berdasarkan State", loc="center", fontsize=15)
ax.set_ylabel(None)
ax.set_xlabel("Jumlah Pelanggan")
ax.tick_params(axis='y', labelsize=12)
st.pyplot(fig)

st.markdown("---")

# --- BAGIAN 3: RFM ANALYSIS ---
st.subheader("3. Best Customer Based on RFM Parameters")

# Menghitung RFM
recent_date = main_df['order_purchase_timestamp'].max()
rfm_df = main_df.groupby('customer_unique_id').agg({
    'order_purchase_timestamp': lambda x: (recent_date - x.max()).days,
    'order_id': 'nunique',
    'price': 'sum'
}).reset_index()
rfm_df.columns = ['customer_unique_id', 'recency', 'frequency', 'monetary']

fig, ax = plt.subplots(nrows=1, ncols=3, figsize=(30, 6))
colors_rfm = ["#72BCD4"] * 5

# Recency
sns.barplot(y="recency", x="customer_unique_id", data=rfm_df.sort_values(by="recency", ascending=True).head(5), palette=colors_rfm, hue="customer_unique_id", legend=False, ax=ax[0])
ax[0].set_ylabel(None)
ax[0].set_xlabel("Customer ID", fontsize=12)
ax[0].set_title("By Recency (Hari)", loc="center", fontsize=18)
ax[0].tick_params(axis='x', labelsize=8, rotation=45)

# Frequency
sns.barplot(y="frequency", x="customer_unique_id", data=rfm_df.sort_values(by="frequency", ascending=False).head(5), palette=colors_rfm, hue="customer_unique_id", legend=False, ax=ax[1])
ax[1].set_ylabel(None)
ax[1].set_xlabel("Customer ID", fontsize=12)
ax[1].set_title("By Frequency (Transaksi)", loc="center", fontsize=18)
ax[1].tick_params(axis='x', labelsize=8, rotation=45)

# Monetary
sns.barplot(y="monetary", x="customer_unique_id", data=rfm_df.sort_values(by="monetary", ascending=False).head(5), palette=colors_rfm, hue="customer_unique_id", legend=False, ax=ax[2])
ax[2].set_ylabel(None)
ax[2].set_xlabel("Customer ID", fontsize=12)
ax[2].set_title("By Monetary (Total Belanja)", loc="center", fontsize=18)
ax[2].tick_params(axis='x', labelsize=8, rotation=45)

st.pyplot(fig)

st.caption("Copyright © Akbar Maulana 2026")