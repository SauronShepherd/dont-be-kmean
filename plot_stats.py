import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def main():
    input_file = "get_stats.log"

    # 1. Read Data
    df = pd.read_csv(
        input_file,
        names=["timestamp", "pid", "cpu_percent", "mem_percent", "rss_kb", "vsz_kb", "process_type"]
    )
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['rss_mb'] = df['rss_kb'] / 1024
    df['pid'] = df['pid'].astype(str)

    # 2. Calculate Totals
    summary = df.groupby(['timestamp', 'process_type']).agg({
        'cpu_percent': 'sum',
        'rss_mb': 'sum'
    }).reset_index()

    # Colors: Increased opacity from 0.4 to 0.7 so PIDs are clearer
    colors = {"Java": "blue", "Python": "green"}
    light_colors = {"Java": "rgba(100, 149, 237, 0.7)", "Python": "rgba(144, 238, 144, 0.7)"}

    fig = make_subplots(rows=2, cols=1,
                        shared_xaxes=True,
                        vertical_spacing=0.1,
                        subplot_titles=("CPU Usage (%)", "Memory Usage (RSS MB)"))

    for p_type in ["Java", "Python"]:
        type_df = df[df['process_type'] == p_type]
        for pid in type_df['pid'].unique():
            pid_df = type_df[type_df['pid'] == pid]

            # --- INDIVIDUAL PIDs ---
            # Added hoverlabel=dict(namelength=-1) to prevent shortening
            common_props = dict(
                x=pid_df['timestamp'],
                mode='lines',
                line=dict(color=light_colors[p_type], dash='dash', width=1.5),
                name=f"{p_type[0]}:{pid}",  # Simplified name (J:14964) to save space
                legendgroup=p_type,
                showlegend=False,
                hoverlabel=dict(namelength=-1)
            )

            fig.add_trace(go.Scatter(y=pid_df['cpu_percent'], **common_props), row=1, col=1)
            fig.add_trace(go.Scatter(y=pid_df['rss_mb'], **common_props), row=2, col=1)

        # --- TOTALS ---
        total_df = summary[summary['process_type'] == p_type]
        total_props = dict(
            x=total_df['timestamp'],
            mode='lines',
            line=dict(color=colors[p_type], width=4),
            name=f"TOTAL {p_type}",
            legendgroup=p_type,
            hoverlabel=dict(namelength=-1)
        )

        fig.add_trace(go.Scatter(y=total_df['cpu_percent'], **total_props), row=1, col=1)
        fig.add_trace(go.Scatter(y=total_df['rss_mb'], **total_props, showlegend=False), row=2, col=1)

    # 3. Layout Adjustments
    fig.update_layout(
        height=900,
        title_text="System Resource Monitoring: Full PID View",
        hovermode="x unified",  # Shows everything at that timestamp in one box
        template="plotly_white"
    )

    # Optional: Force the tooltip to be wider if you have MANY PIDs
    fig.update_layout(hoverlabel=dict(bgcolor="white", font_size=12))

    fig.show()


if __name__ == "__main__":
    main()