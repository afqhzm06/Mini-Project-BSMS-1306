import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

# Set page configuration for a wide, dashboard-style layout
st.set_page_config(page_title="Product Sales Analysis Dashboard", layout="wide")

# =========================================================================
# STEP 1: AUTOMATED DATA CLEANING
# =========================================================================
@st.cache_data # Caches the data cleaning so it doesn't re-run every time you click a button
def load_and_clean_data(file_path):
    df = pd.read_csv(file_path)
    
    # Remove identical duplicate rows
    df = df.drop_duplicates()
    
    # Clean column headers: Remove underscores and replace with spaces
    df.columns = df.columns.str.replace('_', ' ')
    
    # Strip accidental blank spaces from text columns
    text_columns = df.select_dtypes(include=['object']).columns
    for col in text_columns:
        df[col] = df[col].astype(str).str.strip()
        
    return df

# Load the dataset
try:
    df = load_and_clean_data("product_sales_dataset.csv")
except FileNotFoundError:
    st.error("Error: 'product_sales_dataset.csv' not found. Please place this script in the same directory as your dataset.")
    st.stop()


# =========================================================================
# STEP 2: DASHBOARD HEADER & OVERVIEW
# =========================================================================
st.title("📊 Product Sales & Inventory Dashboard")
st.markdown("This interactive application presents an analysis of cleaned sales dataset structured across three core academic objectives.")
# =========================================================================
# NEW FEATURE: VIEW FULL DATASET
# =========================================================================
# This creates a clean, collapsible dropdown to view the entire raw data matrix
with st.expander("🔍 Click here to view the Full Cleaned Dataset"):
    st.write(f"Displaying all {len(df)} rows and {df.shape[1]} columns:")
    
    # st.dataframe makes it interactive: your lecturer can click headers to sort, 
    # search using Ctrl+F, or resize columns!
    st.dataframe(df, use_container_width=True)

# Sidebar Information for the Lecturer
st.sidebar.header("📁 Project Data Summary")
st.sidebar.success("✅ Dataset Cleaned Successfully!")
st.sidebar.write(f"**Total Records:** {len(df)} rows")
st.sidebar.write(f"**Data Dimensions:** {df.shape[1]} clean columns")

# Visual Setup for Charts
sns.set_theme(style="whitegrid")
plt.rcParams.update({'font.size': 10, 'axes.labelsize': 11, 'axes.titlesize': 12})


# =========================================================================
# STEP 3: INTERACTIVE TABS FOR OBJECTIVES
# =========================================================================
# Splitting objectives into clean, clickable tabs for your lecturer
tab1, tab2, tab3 = st.tabs([
    "📈 Objective 1: Inventory Composition", 
    "💰 Objective 2: Price Distributions", 
    "💵 Objective 3: Revenue Contribution"
])

# -------------------------------------------------------------------------
# TAB 1: OBJECTIVE 1 (Donut Chart)
# -------------------------------------------------------------------------
with tab1:
    st.header("Objective 1: Portfolio Structure & Inventory Composition Analysis")
    st.markdown("Investigating the categorical distribution of product stock lines across the company portfolio.")
    
    if 'Category' in df.columns:
        category_counts = df['Category'].value_counts()
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.write("### Category Share Breakdown")
            st.dataframe(category_counts.rename("Total Items"))
            
        with col2:
            fig, ax = plt.subplots(figsize=(6, 4))
            wedges, texts, autotexts = ax.pie(
                category_counts, 
                labels=category_counts.index, 
                autopct='%1.1f%%', 
                startangle=140, 
                colors=sns.color_palette("pastel"),
                wedgeprops=dict(width=0.4, edgecolor='w')
            )
            plt.setp(autotexts, size=8, weight="bold")
            ax.set_title("Product Inventory Distribution Share by Category", pad=10, weight='bold')
            st.pyplot(fig)
    else:
        st.warning("The column 'Category' was not found in the dataset.")

# -------------------------------------------------------------------------
# TAB 2: OBJECTIVE 2 (Box Plot)
# -------------------------------------------------------------------------
with tab2:
    st.header("Objective 2: Cross-Category Price Distribution and Outlier Detection")
    st.markdown("Analyzing core pricing ranges, tier dynamics, and value spreads across distinct retail categories.")
    
    price_col = 'Price USD' if 'Price USD' in df.columns else ('Price' if 'Price' in df.columns else None)
    
    if 'Category' in df.columns and price_col:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        sns.boxplot(x='Category', y=price_col, data=df, palette="Set2", ax=ax)
        ax.set_title("Pricing Ranges and Structural Distribution Strategies", pad=10, weight='bold')
        ax.set_xlabel("Product Category")
        ax.set_ylabel(f"Unit Price ({price_col})")
        plt.xticks(rotation=15)
        st.pyplot(fig)
    else:
        st.warning("Required price or category columns are missing.")

# -------------------------------------------------------------------------
# TAB 3: OBJECTIVE 3 (Horizontal Bar Chart)
# -------------------------------------------------------------------------
with tab3:
    st.header("Objective 3: Financial Performance & Total Revenue Contribution")
    st.markdown("Evaluating cumulative gross revenue shares driven by each active product ecosystem.")
    
    sales_col = 'Total Sales USD' if 'Total Sales USD' in df.columns else ('Total Sales' if 'Total Sales' in df.columns else None)
    
    if 'Category' in df.columns and sales_col:
        df[sales_col] = pd.to_numeric(df[sales_col], errors='coerce')
        category_sales = df.groupby('Category')[sales_col].sum().sort_values(ascending=False).reset_index()
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.write("### Total Revenue Ledger")
            # Display formatted dollar amounts in the data preview table
            formatted_sales = category_sales.copy()
            formatted_sales[sales_col] = formatted_sales[sales_col].map('${:,.2f}'.format)
            st.dataframe(formatted_sales)
            
        with col2:
            fig, ax = plt.subplots(figsize=(8, 4.5))
            sns.barplot(x=sales_col, y='Category', data=category_sales, palette="Blues_r", ax=ax)
            
            # Label exact totals cleanly inside the app layout
            for index, value in enumerate(category_sales[sales_col]):
                ax.text(value, index, f" ${value:,.0f}", va='center', ha='left', fontsize=8, weight='bold')
                
            ax.set_title("Total Revenue Contribution by Product Category", pad=10, weight='bold')
            ax.set_xlabel("Total Sales Revenue (USD)")
            ax.set_ylabel("Product Category")
            ax.set_xlim(0, category_sales[sales_col].max() * 1.15)
            st.pyplot(fig)
    else:
        st.warning("Required sales or category columns are missing.")