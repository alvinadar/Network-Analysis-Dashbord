import streamlit as st 
import pandas as pd 
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
import random

#Page Setup 

st.set_page_config(
    page_title="Network Graph Visualization",
    page_icon="📊",
    layout="wide"
)
#Main title 
st.title("Network Graph Visualization with Plotly and Streamlit")
st.markdown("A simple application to visualize network graphs using Plotly and Streamlit.")

#Sample Data Creation
@st.cache_data #It will maje the app faster by remembering the data 
def load_sample_data():
    """Creates fake social media data for demonstration."""
 
    # Daily engagement data (last 30 days)
    dates = pd.date_range(end=pd.Timestamp.today(), periods=30)
    engagement_df = pd.DataFrame({
        "date": dates,
        "likes": [random.randint(100, 500) for _ in range(30)],
        "comments": [random.randint(20, 100) for _ in range(30)],
        "shares": [random.randint(10, 80) for _ in range(30)],
    })
 
    # Platform breakdown data
    platform_df = pd.DataFrame({
        "platform": ["Instagram", "TikTok", "X (Twitter)", "Facebook", "LinkedIn"],
        "followers": [12500, 8200, 5400, 3100, 2800]
    })
 
    # Top hashtags data
    hashtag_df = pd.DataFrame({
        "hashtag": ["#marketing", "#smallbiz", "#tipsandtricks", "#monday", "#growth"],
        "uses": [1240, 890, 650, 420, 380]
    })
 
    # Network data: who follows/interacts with whom
    # Each row is an "edge" — a connection between two users
    users = [f"user_{i}" for i in range(1, 16)]
    network_data = []
    for user in users:
        # Each user connects to 2-4 random other users
        connections = random.sample(
            [u for u in users if u != user],
            random.randint(2, 4)
        )
        for connection in connections:
            network_data.append({"from": user, "to": connection})
    network_df = pd.DataFrame(network_data)
 
    return engagement_df, platform_df, hashtag_df, network_df

# Load all our data
engagement_df, platform_df, hashtag_df, network_df = load_sample_data()

#Create a sidebar filter 
st.sidebar.header("Filters")


#Date range filter for engagement data
days_to_show = st.sidebar.slider(
    "Show last N Days",
    min_value=7,
    max_value=30,
    value=30
)

#Platform filter 
selected_platforms = st.sidebar.multiselect(
    "Select Platforms",
    options=platform_df["platform"].tolist(),
    default=platform_df["platform"].tolist()
)

# Filter the data based on user selections
filtered_engagement = engagement_df.tail(days_to_show)
filtered_platforms = platform_df[platform_df["platform"].isin(selected_platforms)]


#Metrix Card 
st.subheader("Key Metrics")
 
# st.columns creates side-by-side boxes
col1, col2, col3, col4 = st.columns(4)
 
with col1:
    total_followers = filtered_platforms["followers"].sum()
    st.metric(
        label="Total Followers",
        value=f"{total_followers:,}",
        delta="+4.2%"  # The little green/red indicator
    )
 
with col2:
    total_likes = filtered_engagement["likes"].sum()
    st.metric(
        label="Total Likes",
        value=f"{total_likes:,}",
        delta="+12%"
    )
 
with col3:
    avg_engagement = filtered_engagement[["likes", "comments", "shares"]].sum(axis=1).mean()
    st.metric(
        label="Avg Daily Engagement",
        value=f"{avg_engagement:.0f}",
        delta="+8.5%"
    )
 
with col4:
    total_posts = days_to_show  # Assume one post per day for demo
    st.metric(
        label="Posts Published",
        value=total_posts,
        delta=None
    )
 
st.divider()

st.subheader("Engagement Trends Over Time")

#Trend Line Chart
# Reshape data so we can plot multiple lines
trend_data = filtered_engagement.melt(
    id_vars="date",
    value_vars=["likes", "comments", "shares"],
    var_name="metric",
    value_name="count"
)
 
# Create the line chart with Plotly
fig_trend = px.line(
    trend_data,
    x="date",
    y="count",
    color="metric",
    title="Daily Likes, Comments, and Shares",
    markers=True
)
fig_trend.update_layout(height=400)
st.plotly_chart(fig_trend, use_container_width=True)

#Tow more charts side by side
col_left, col_right = st.columns(2)

with col_left:
    st.subheader(" Audience by Platform")

    # Pie chart showing where the followers are
    fig_pie = px.pie(
        filtered_platforms,
        values="followers",
        names="platform",
        hole=0.4  # makes it a donut chart
    )
    fig_pie.update_layout(height=400)
    st.plotly_chart(fig_pie, use_container_width=True)

with col_right:
    st.subheader(" Top Hashtags")

    # Horizontal bar chart for rankings
    fig_bar = px.bar(
        hashtag_df.sort_values("uses"),
        x="uses",
        y="hashtag",
        orientation="h",
        color="uses",
        color_continuous_scale="Blues"
    )
    fig_bar.update_layout(height=400, showlegend=False)
    st.plotly_chart(fig_bar, use_container_width=True)

st.divider()

# ============================================================
# STEP 7: NETWORK ANALYSIS SECTION
# ============================================================
st.subheader(" Network Analysis")
st.markdown(
    "This section shows how users are connected to each other. "
    "Each dot is a user, and lines show their connections."
)

# Build the network graph using NetworkX
G = nx.from_pandas_edgelist(network_df, source="from", target="to")

# Calculate network metrics
col_a, col_b, col_c = st.columns(3)

with col_a:
    st.metric("Total Users (Nodes)", G.number_of_nodes())

with col_b:
    st.metric("Total Connections (Edges)", G.number_of_edges())

with col_c:
    # Density = how connected the network is (0 = no connections, 1 = everyone connected)
    density = nx.density(G)
    st.metric("Network Density", f"{density:.3f}")

# Find the most influential users using "degree centrality"
# (= how many connections each user has)
centrality = nx.degree_centrality(G)
top_users = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:5]

st.markdown("**Top 5 Most Connected Users (Influencers):**")
for i, (user, score) in enumerate(top_users, 1):
    st.write(f"{i}. `{user}` — centrality score: {score:.3f}")

# Visualize the network graph with Plotly

st.subheader("Network Graph Visualization")

# Calculate position for each node (NetworkX picks nice positions automatically)
pos = nx.spring_layout(G, seed=42)
 
# Build the lines (edges) between users
edge_x, edge_y = [], []
for edge in G.edges():
    x0, y0 = pos[edge[0]]
    x1, y1 = pos[edge[1]]
    edge_x.extend([x0, x1, None])
    edge_y.extend([y0, y1, None])
 
edge_trace = go.Scatter(
    x=edge_x, y=edge_y,
    line=dict(width=0.5, color="#888"),
    hoverinfo="none",
    mode="lines"
)
 
# Build the dots (nodes) for each user
node_x = [pos[node][0] for node in G.nodes()]
node_y = [pos[node][1] for node in G.nodes()]
node_text = list(G.nodes())
node_size = [centrality[node] * 100 + 10 for node in G.nodes()]  # bigger = more connections
 
node_trace = go.Scatter(
    x=node_x, y=node_y,
    mode="markers+text",
    text=node_text,
    textposition="top center",
    hoverinfo="text",
    marker=dict(
        size=node_size,
        color=node_size,
        colorscale="Viridis",
        showscale=True,
        colorbar=dict(title="Connections")
    )
)
 
# Combine into one figure
fig_network = go.Figure(
    data=[edge_trace, node_trace],
    layout=go.Layout(
        showlegend=False,
        hovermode="closest",
        margin=dict(b=20, l=5, r=5, t=40),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=500
    )
)
 
st.plotly_chart(fig_network, use_container_width=True)

#Show the raw data 

with st.expander("View Raw Data"):
    tab1,tab2,tab3 = st.tabs(["Engagement Data", "Platform Data", "Network Data"])
    with tab1:
        st.dataframe(filtered_engagement,use_container_width=True)
    with tab2:
        st.dataframe(filtered_platforms,use_container_width=True)
    with tab3:
        st.dataframe(network_df,use_container_width=True)