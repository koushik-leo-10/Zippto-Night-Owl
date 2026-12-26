"""Consistent Plotly figures for the dashboard."""
import plotly.express as px

COLORS = {"Night":"#5B52C9","Day":"#16A085","control":"#64748B","free_delivery":"#5B52C9"}

def figure(data, kind, x, y, color=None, title=""):
    factory = px.line if kind=="line" else px.bar
    kwargs = {"data_frame":data,"x":x,"y":y,"title":title,"template":"plotly_white"}
    if color:
        kwargs["color"] = color
        kwargs["color_discrete_map"] = COLORS
    if kind=="line":
        kwargs["markers"] = True
    fig = factory(**kwargs)
    fig.update_layout(margin=dict(l=12,r=12,t=48,b=12),legend_title_text="",
                      hovermode="x unified" if kind=="line" else "closest")
    return fig
