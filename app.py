import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from scipy import stats

# Set page config for a premium feel
st.set_page_config(
    page_title="DraftIQ | QB Performance vs Draft Pick",
    page_icon="🏈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Advanced CSS for a truly premium, custom feel
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

    :root {
        --bg-dark: #020617;
        --bg-card: rgba(30, 41, 59, 0.4);
        --accent-cyan: #22d3ee;
        --accent-blue: #3b82f6;
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
        --glass-border: rgba(255, 255, 255, 0.1);
    }

    .stApp {
        background: radial-gradient(circle at top right, #1e1b4b, #020617);
        color: var(--text-primary);
        font-family: 'Inter', sans-serif !important;
    }

    /* Hide Streamlit components for a cleaner look */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    
    .main .block-container {
        padding-top: 1rem;
        max-width: 1200px;
    }

    /* Custom Title Section */
    .hero-container {
        padding: 3rem 0;
        text-align: left;
    }
    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(to right, #ffffff, #94a3b8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 1.25rem;
        color: var(--text-secondary);
        max-width: 700px;
    }

    /* Metric Styling */
    div[data-testid="stMetric"] {
        background: var(--bg-card);
        padding: 1.5rem !important;
        border-radius: 16px;
        border: 1px solid var(--glass-border);
        backdrop-filter: blur(8px);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    div[data-testid="stMetricValue"] > div {
        color: var(--accent-cyan) !important;
        font-weight: 700 !important;
        font-size: 2.2rem !important;
    }
    
    div[data-testid="stMetricLabel"] > div > p {
        color: var(--text-secondary) !important;
        font-size: 0.9rem !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 600;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #020617 !important;
        border-right: 1px solid var(--glass-border);
    }
    [data-testid="stSidebarNav"] {
        background-color: transparent !important;
    }
    .sidebar .sidebar-content {
        background-color: #020617 !important;
    }

    /* Tables */
    .stTable, table {
        color: var(--text-primary) !important;
        background: var(--bg-card);
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid var(--glass-border);
    }
    
    thead th {
        background-color: rgba(255, 255, 255, 0.05) !important;
        color: var(--accent-cyan) !important;
        text-transform: uppercase;
        font-size: 0.75rem;
        letter-spacing: 0.05em;
    }
    
    tbody tr:hover {
        background-color: rgba(255, 255, 255, 0.02);
    }

    /* Subheader Styling */
    h2, h3 {
        color: var(--accent-cyan) !important;
        font-weight: 700 !important;
        margin-top: 2rem !important;
    }

    /* Plotly Overrides */
    .user-select-none {
        border-radius: 16px;
    }

    /* Divider */
    hr {
        border-color: var(--glass-border);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    try:
        df = pd.read_csv('qb_draft_data.csv')
        # Ensure numeric types
        df['Pick'] = pd.to_numeric(df['Pick'], errors='coerce')
        df['wAV'] = pd.to_numeric(df['wAV'], errors='coerce')
        df = df.dropna(subset=['Pick', 'wAV'])
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

def main():
    # Hero Section
    st.markdown('<div class="hero-container">', unsafe_allow_html=True)
    st.markdown('<h1 class="hero-title">DraftIQ</h1>', unsafe_allow_html=True)
    st.markdown('<p class="hero-subtitle">Visualizing the correlation between NFL Draft Position and Career Performance (Weighted Approximate Value) for Quarterbacks.</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    df = load_data()

    if df.empty:
        st.warning("No data found. Please run the scraper first.")
        return

    # Sidebar
    with st.sidebar:
        st.title("Settings")
        st.markdown("---")
        
        # Year Range
        min_year = int(df['Draft_Year'].min())
        max_year = int(df['Draft_Year'].max())
        year_range = st.slider("Draft Year Range", min_year, max_year, (2000, 2024))
        
        # Pick Range
        pick_range = st.slider("Draft Pick Range", 1, 260, (1, 260))

        # Filters
        st.markdown("### Visualization Filters")
        show_zero_wav = st.checkbox("Include 0 wAV players", value=True)
        show_trendline = st.toggle("Show Regression Line", value=True)

    # Filter data
    mask = (df['Draft_Year'] >= year_range[0]) & (df['Draft_Year'] <= year_range[1]) & \
           (df['Pick'] >= pick_range[0]) & (df['Pick'] <= pick_range[1])
    
    if not show_zero_wav:
        mask = mask & (df['wAV'] > 0)
        
    filtered_df = df[mask].copy()

    if filtered_df.empty:
        st.info("No players match the selected criteria.")
        return

    # Analytics Overview
    col1, col2, col3 = st.columns(3)
    
    # Calculate Stats
    correlation, p_value = stats.pearsonr(filtered_df['Pick'], filtered_df['wAV'])
    avg_wav = filtered_df['wAV'].mean()
    
    with col1:
        st.metric("Prospects", f"{len(filtered_df)}")
    with col2:
        st.metric("Avg Peak (wAV)", f"{avg_wav:.1f}")
    with col3:
        st.metric("Pearson Correlation", f"{correlation:.3f}")
        # Hint for correlation strength
        corr_desc = "Strong Negative" if correlation < -0.7 else "Moderate Negative" if correlation < -0.4 else "Weak"
        st.caption(f"Confidence: {corr_desc}")

    st.markdown("---")

    # Main Chart
    st.subheader("Correlation Analysis")
    
    fig = px.scatter(
        filtered_df,
        x="Pick",
        y="wAV",
        color="Draft_Year",
        hover_name="Player",
        hover_data=["Draft_Year", "Pick", "wAV"],
        trendline="ols" if show_trendline else None,
        trendline_color_override="#22d3ee",
        labels={"Pick": "Draft Pick #", "wAV": "Career Weighted AV", "Draft_Year": "Year"},
        color_continuous_scale="Viridis",
        template="plotly_dark"
    )

    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_family="Inter",
        xaxis=dict(
            showgrid=True, 
            gridcolor='rgba(255,255,255,0.05)',
            zeroline=False,
            title_font=dict(size=14, color="#94a3b8")
        ),
        yaxis=dict(
            showgrid=True, 
            gridcolor='rgba(255,255,255,0.05)',
            zeroline=False,
            title_font=dict(size=14, color="#94a3b8")
        ),
        margin=dict(l=0, r=0, t=20, b=0),
        height=600,
        coloraxis_colorbar=dict(
            title="Draft Year",
            thicknessmode="pixels", thickness=15,
            lenmode="pixels", len=300,
            yanchor="top", y=1,
            ticks="outside"
        )
    )
    
    fig.update_traces(marker=dict(size=10, opacity=0.8, line=dict(width=1, color='rgba(255,255,255,0.2)')))
    
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    # Deep Insights
    st.markdown("### Strategic Insights")
    
    # Top Performers
    top_performers = filtered_df.sort_values(by="wAV", ascending=False).head(10)
    
    # Outliers / Steals
    # Define "Steals" as Pick > 100 and wAV > Average of First Rounders
    first_round_avg = df[df['Pick'] <= 32]['wAV'].mean()
    steals = filtered_df[(filtered_df['Pick'] > 64) & (filtered_df['wAV'] > first_round_avg)].sort_values(by="wAV", ascending=False)
    
    c1, c2 = st.columns([1, 1], gap="large")
    
    with c1:
        st.markdown("#### 🏆 All-Time Leaders")
        st.markdown("Top performing quarterbacks regardless of draft position.")
        st.dataframe(
            top_performers[['Player', 'Draft_Year', 'Pick', 'wAV']],
            use_container_width=True,
            hide_index=True
        )
        
    with c2:
        st.markdown("#### 💎 Draft Value Wins")
        st.markdown(f"Players drafted after Round 2 with wAV above 1st Round Avg ({first_round_avg:.1f}).")
        st.dataframe(
            steals[['Player', 'Draft_Year', 'Pick', 'wAV']],
            use_container_width=True,
            hide_index=True
        )

    st.markdown("""
    <div style="padding: 2rem; background: var(--bg-card); border-radius: 12px; border: 1px solid var(--glass-border); margin-top: 3rem;">
        <h4 style="margin-top: 0;">Data Methodology</h4>
        <p style="color: var(--text-secondary); line-height: 1.6;">
            <strong>Approximate Value (AV):</strong> A metric by Pro Football Reference that attempts to attach a single number to every player-season since 1960. 
            <strong>Weighted AV (wAV):</strong> A career metric that weights a player's best seasons most heavily (100% of the best, 95% of the next, etc.). 
            This visualization helps identify players who significantly outperformed their draft pedigree.
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()

